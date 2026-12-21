"""Builds the game pages from one shared base (look, room codes, lobby, relay wiring) taken from xando.html.
Run from the repo root:  python tools/gbuild.py   (xando.html is the source of the shared parts)"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
X = (ROOT / "xando.html").read_text(encoding="utf8").replace("\r\n", "\n")

def between(s, a, b):
    i = s.index(a); j = s.index(b, i + len(a)); return s[i:j]

CSS_HEAD = X[: X.index("/* game */")]
CSS_TAIL = between(X, ".foot{", "</style>")
SEC = between(X, '<section id="s-home"', '<section id="s-game"')
UTIL = between(X, "const CODE_CHARS", "/* ---------- connection")
CONN = between(X, "/* ---------- connection ---------- */", "function onMsg(m){")
LOBBY = between(X, "/* ---------- lobby ---------- */", "/* ---------- game ---------- */")
WIRING_A = between(X, "/* ---------- wiring ---------- */", '$("btn-start").onclick')
WIRING_B = X[X.index('$("join").addEventListener'): X.index("</script>")]
SHARED_CSS = """
/* shared game bits */
.board-wrap{max-width:420px;margin:0 auto}
.turn-text{text-align:center;font-family:Fraunces,serif;font-size:24px;font-weight:700;margin:6px 0 16px;min-height:30px}
.score3{display:flex;gap:10px;margin:22px 0 14px}
.pl{flex:1;border-radius:16px;padding:12px 14px;background:rgba(0,0,0,.25);border:1px solid rgba(255,246,233,.12);text-align:center}
.pl small{display:block;color:var(--mute);font-size:12px;margin-top:2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pl b{font-family:Fraunces,serif;font-size:34px;line-height:1.1;display:block}
.pl .mk{font-family:Fraunces,serif;font-weight:700;font-size:15px;letter-spacing:.08em}
.pl.turn{border-color:var(--gold);box-shadow:0 0 0 2px rgba(255,209,102,.25)}
.pl.mid{flex:.7}
.endnote{text-align:center;margin-top:10px}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

def build(slug, title, desc, h1, tagline, prefix, css, game_html, state_js, cases_js, game_js, start_js, hi_js=""):
    head = CSS_HEAD.replace("<title>X and O</title>", f"<title>{title}</title>").replace(
        'content="Noughts and crosses for two, live. Start a room, send the code, play."', f'content="{desc}"')
    sec = SEC.replace("<h1>X and O</h1>", f"<h1>{h1}</h1>").replace(
        "Noughts and crosses for two. Get three in a row before your partner does.", tagline)
    sec = re.sub(r'<p class="foot muted">Also try.*?</p>', '<p class="foot muted"><a href="./">All games</a></p>', sec, flags=re.S)
    util = UTIL.replace('"xando-"', f'"{prefix}-"')
    js = f'''"use strict";
const $ = id => document.getElementById(id);
{state_js}
{util}{CONN}function onMsg(m){{
  switch(m.t){{
    case "full":homeErr("That room already has two players.");break;
    case "hi":S.peerName=String(m.name||"Partner").slice(0,20);banner("");updateLobby();{hi_js}break;
{cases_js}
  }}
}}

{LOBBY}/* ---------- game ---------- */
{game_js}
{WIRING_A}{start_js}
{WIRING_B}'''
    page = (head + SHARED_CSS + css + CSS_TAIL + "</style>\n</head>\n<body>\n<main>\n\n" + sec + game_html +
            '\n<p class="credit">Built by <b>Victor Akinode</b></p>\n</main>\n<div class="banner" id="banner" role="status"></div>\n\n'
            '<script src="https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js"></script>\n<script src="relay.js"></script>\n'
            f"<script>\n{js}</script>\n</body>\n</html>\n")
    page = page.replace('<button id="btn-create" disabled>', '<button id="btn-create">').replace('<button id="btn-join" class="ghost" disabled>', '<button id="btn-join" class="ghost">')
    assert "\u2014" not in page, slug
    (ROOT / f"{slug}.html").write_text(page, encoding="utf8", newline="\n")
    print("built", slug, len(page))

sys.path.insert(0, str(Path(__file__).parent))
import games_def  # noqa: E402  (each game's own markup and logic)
games_def.run(build, ROOT)


def menu():
    cards = [
        ("knowmebetter", "Know Me Better", "Chill", "Answer questions about yourself, then guess how your partner answered."),
        ("words", "Word Duel", "Race", "Same nine letters, same clock. Build the most real words."),
        ("xando", "X and O", "Classic", "Three in a row. Quick rounds, swap who goes first."),
        ("four", "Four in a Row", "Classic", "Drop discs and connect four in any direction."),
        ("wordle", "Wordle Duel", "Race", "The same hidden word for both of you. Fewest guesses wins."),
        ("meld", "Mind Meld", "Together", "Type a word at the same time and keep going until you match."),
        ("draw", "Draw and Guess", "Together", "One draws, the other guesses. You swap every round."),
    ]
    css = """
/* menu */
.hero{margin:44px 0 10px}
.grid{display:grid;grid-template-columns:1fr;gap:14px;margin-top:22px}
@media (min-width:620px){main{max-width:760px}.grid{grid-template-columns:1fr 1fr}}
a.game{display:block;text-decoration:none;color:inherit;border-radius:20px;padding:20px 22px;background:rgba(255,246,233,.06);
  border:1px solid rgba(255,246,233,.14);transition:transform .15s ease,border-color .15s ease,background .15s ease}
a.game:hover{transform:translateY(-2px);border-color:var(--gold);background:rgba(255,246,233,.09)}
a.game:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
a.game .tag{display:inline-block;font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:var(--gold);font-weight:600}
a.game h2{font-size:26px;margin:6px 0 6px}
a.game p{font-size:15px}
a.game .go{display:block;margin-top:14px;color:var(--mint);font-weight:600;font-size:14px}
.how{margin-top:30px;text-align:center}
"""
    head = CSS_HEAD.replace("<title>X and O</title>", "<title>Couple Games</title>").replace(
        'content="Noughts and crosses for two, live. Start a room, send the code, play."',
        'content="Seven live games for two. Open one, start a room, send your partner the code."')
    body = ['<div class="hero"><h1>Couple Games</h1><p>Seven live games for two. Open one, start a room, send your partner the 4 letter code. Nothing to install, any network.</p></div>',
            '<div class="grid">']
    for slug, title, tag, text in cards:
        body.append(f'  <a class="game" href="{slug}.html"><span class="tag">{tag}</span><h2>{title}</h2><p>{text}</p><span class="go">Play together \u2192</span></a>')
    body.append("</div>")
    body.append('<p class="muted how">Each game gives you a room code. The other player opens the same game and joins with it.</p>')
    page = (head + css + CSS_TAIL + "</style>\n</head>\n<body>\n<main>\n" + "\n".join(body) +
            '\n<p class="credit">Built by <b>Victor Akinode</b></p>\n</main>\n</body>\n</html>\n')
    assert "\u2014" not in page
    (ROOT / "index.html").write_text(page, encoding="utf8", newline="\n"); print("built menu", len(page))


menu()
