/* Two-player message relay.
   Stands in for the small part of PeerJS the games use (Peer, connect, on, send, close, destroy).
   Peer-to-peer links fail between phones on different networks, so on victorakinode.org the
   messages go through the site's own server instead (/relay/), about once a second.
   Anywhere else (for example GitHub Pages) the games fall back to PeerJS. */
(function () {
  "use strict";
  var BASE = "/relay/", TICK = 800;

  function enc(s) { return encodeURIComponent(s); }
  function post(path, body) {
    return fetch(BASE + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { if (r.status >= 500) throw new Error("http " + r.status); return r.json(); });
  }
  function poll(q) {
    return fetch(BASE + "poll?" + q, { cache: "no-store" })
      .then(function (r) { if (r.status >= 500) throw new Error("http " + r.status); return r.json(); });
  }

  function Emitter() { this._h = {}; }
  Emitter.prototype.on = function (e, f) { (this._h[e] = this._h[e] || []).push(f); return this; };
  Emitter.prototype.emit = function (e, a) {
    (this._h[e] || []).slice().forEach(function (f) { try { f(a); } catch (x) { console.error(x); } });
  };

  function Conn(peer, role, sid) {
    Emitter.call(this);
    this.peer = peer; this.role = role; this.sid = sid || "";
    this.open = false; this.dead = false; this.q = Promise.resolve();
  }
  Conn.prototype = Object.create(Emitter.prototype);
  Conn.prototype.send = function (m) {
    var self = this;
    if (self.dead) return;
    // one at a time, so messages arrive in the order they were sent
    self.q = self.q.then(function () {
      return post("send", { room: self.peer.room, role: self.role, sid: self.sid, msg: m })
        .then(function (r) { if (r && r.error === "gone") self._drop(); });
    }).catch(function () { self.emit("error", new Error("send failed")); });
  };
  Conn.prototype.close = function () { this.dead = true; this.open = false; };
  Conn.prototype._drop = function () {
    if (this.dead) return;
    this.dead = true; this.open = false; this.emit("close");
  };

  function RelayPeer(id) {
    Emitter.call(this);
    this.room = id || ""; this.role = id ? "host" : "guest";
    this.after = 0; this.fails = 0; this.destroyed = false; this.conn = null;
    var self = this;
    if (this.role === "host") {
      post("host", { room: id }).then(function (r) {
        if (r.error) { self.emit("error", { type: r.error }); return; }
        self.emit("open", id); self._loop();
      }).catch(function () { self.emit("error", { type: "network" }); });
    } else {
      setTimeout(function () { self.emit("open", "guest"); }, 0);
    }
  }
  RelayPeer.prototype = Object.create(Emitter.prototype);

  RelayPeer.prototype.connect = function (room) {
    var self = this, c = new Conn(self, "guest", "");
    self.room = room; self.conn = c;
    post("join", { room: room }).then(function (r) {
      if (r.error) { self.emit("error", { type: r.error }); return; }
      if (r.full) { c.open = true; c.emit("open"); c.emit("data", { t: "full" }); return; }
      c.sid = r.sid; c.open = true; c.emit("open"); self._loop();
    }).catch(function () { self.emit("error", { type: "network" }); });
    return c;
  };

  RelayPeer.prototype._loop = function () {
    var self = this;
    if (self.destroyed) return;
    var q = "room=" + enc(self.room) + "&role=" + self.role + "&after=" + self.after +
            (self.role === "guest" && self.conn ? "&sid=" + enc(self.conn.sid) : "");
    poll(q).then(function (r) {
      self.fails = 0;
      if (r.error) {
        if (self.conn) self.conn._drop();
        if (self.role === "host") self.emit("error", { type: "gone" });
        return;
      }
      if (self.role === "host") {
        if (r.guest && (!self.conn || self.conn.sid !== r.guest)) {
          if (self.conn) self.conn._drop();
          var c = new Conn(self, "host", r.guest);
          self.conn = c; self.emit("connection", c);
          c.open = true; c.emit("open");
        } else if (self.conn && !self.conn.dead && !r.alive) { self.conn._drop(); }
      } else if (self.conn && !self.conn.dead && !r.alive) { self.conn._drop(); }
      (r.msgs || []).forEach(function (m) {
        if (m.id > self.after) self.after = m.id;
        if (self.conn && !self.conn.dead && (self.role === "guest" || m.sid === self.conn.sid)) self.conn.emit("data", m.msg);
      });
    }).catch(function () {
      self.fails++;
      if (self.fails === 10 && self.conn) self.conn.emit("error", new Error("offline"));
    }).then(function () { if (!self.destroyed) setTimeout(function () { self._loop(); }, TICK); });
  };

  RelayPeer.prototype.destroy = function () {
    this.destroyed = true;
    if (this.conn) this.conn.close();
  };

  var onSite = /(^|\.)victorakinode\.org$/.test(location.hostname) || /[?&]relay=1\b/.test(location.search);
  window.makePeer = function (id) {
    if (onSite) return new RelayPeer(id);
    return id ? new Peer(id) : new Peer();
  };
})();
