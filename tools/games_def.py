"""Markup and logic for each game. Shared look, room codes and relay wiring come from gbuild.py."""
import re

POP = "@keyframes pop{from{transform:scale(.6);opacity:.2}to{transform:none;opacity:1}}\n"


def four(build):
    css = POP + """
.c4{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;background:#12474f;padding:10px;border-radius:20px;border:1px solid rgba(255,246,233,.16)}
.col{display:flex;flex-direction:column;gap:6px;background:transparent;border:0;padding:0;border-radius:12px;color:inherit}
.col:hover{background:rgba(255,246,233,.08);filter:none}
.col:disabled{cursor:default;opacity:1}
.disc{display:block;aspect-ratio:1;border-radius:50%;background:rgba(0,0,0,.35)}
.disc.p1{background:var(--coral)} .disc.p2{background:var(--gold)}
.disc.new{animation:pop .22s ease}
.disc.win{box-shadow:0 0 0 3px var(--mint)}
"""
    html = """<section id="s-game" class="screen">
  <div class="score3">
    <div class="pl" id="pl-me"><span class="mk" id="mk-me">RED</span><b id="sc-me">0</b><small id="nm-me"></small></div>
    <div class="pl mid"><span class="mk">DRAWS</span><b id="sc-draw">0</b><small>&nbsp;</small></div>
    <div class="pl" id="pl-peer"><span class="mk" id="mk-peer">GOLD</span><b id="sc-peer">0</b><small id="nm-peer"></small></div>
  </div>
  <div class="turn-text" id="turn-text" role="status"></div>
  <div class="board-wrap"><div class="c4" id="board"></div></div>
  <div class="row" id="end-row" style="display:none;max-width:420px;margin:18px auto 0"><button id="btn-again">Play again</button></div>
  <p class="muted endnote" id="end-note"></p>
  <p class="foot muted" style="text-align:center"><a href="./">All games</a></p>
</section>
"""
    state = """const COLS=7,ROWS=6;
const S={role:null,name:"",peerName:"",code:"",peer:null,conn:null,phase:"home",me:1,grid:Array(42).fill(0),turn:1,round:0,wins:0,losses:0,draws:0,last:-1,result:null};"""
    cases = """    case "start":startGame(true);break;
    case "move":theirMove(m.c);break;
    case "again":if(S.phase==="over")nextRound();break;"""
    game = """function startGame(fromPeer){
  if(!fromPeer)send({t:"start"});
  S.me=S.role==="host"?1:2;S.round=0;S.wins=S.losses=S.draws=0;
  nextRound(true);
}
function nextRound(first){
  if(!first)S.round++;
  S.grid=Array(42).fill(0);S.turn=S.round%2===0?1:2;S.phase="game";S.last=-1;S.result=null;
  $("end-row").style.display="none";$("end-note").textContent="";
  buildBoard();renderBar();show("s-game");
}
function buildBoard(){
  const b=$("board");b.innerHTML="";
  for(let c=0;c<COLS;c++){
    const col=document.createElement("button");col.type="button";col.className="col";col.dataset.c=c;
    col.setAttribute("aria-label","Column "+(c+1));col.onclick=()=>myMove(c);
    for(let r=0;r<ROWS;r++){const d=document.createElement("span");d.className="disc";col.appendChild(d);}
    b.appendChild(col);
  }
}
function lowest(c){for(let r=ROWS-1;r>=0;r--)if(!S.grid[r*COLS+c])return r;return -1;}
function findWin(i){
  const v=S.grid[i],r0=Math.floor(i/COLS),c0=i%COLS;
  for(const [dr,dc] of [[0,1],[1,0],[1,1],[1,-1]]){
    const line=[i];
    for(const s of [1,-1]){let r=r0+dr*s,c=c0+dc*s;while(r>=0&&r<ROWS&&c>=0&&c<COLS&&S.grid[r*COLS+c]===v){line.push(r*COLS+c);r+=dr*s;c+=dc*s;}}
    if(line.length>=4)return line;
  }
  return null;
}
function drop(c,p){
  const r=lowest(c);if(r<0)return false;
  const i=r*COLS+c;S.grid[i]=p;S.last=i;S.turn=p===1?2:1;
  const line=findWin(i);
  if(line){S.phase="over";S.result={p,line};if(p===S.me)S.wins++;else S.losses++;}
  else if(S.grid.every(Boolean)){S.phase="over";S.result={p:0,line:[]};S.draws++;}
  renderBar();return true;
}
function myMove(c){if(S.phase!=="game"||S.turn!==S.me)return;if(drop(c,S.me))send({t:"move",c});}
function theirMove(c){const p=S.me===1?2:1;if(S.phase!=="game"||S.turn!==p||!(c>=0&&c<COLS))return;drop(c,p);}
function renderBar(){
  const mine=S.me,theirs=mine===1?2:1,peer=S.peerName||"Partner",over=S.phase==="over";
  $("mk-me").textContent=mine===1?"RED":"GOLD";$("mk-peer").textContent=theirs===1?"RED":"GOLD";
  $("nm-me").textContent=S.name+" (you)";$("nm-peer").textContent=peer;
  $("sc-me").textContent=S.wins;$("sc-peer").textContent=S.losses;$("sc-draw").textContent=S.draws;
  $("pl-me").classList.toggle("turn",!over&&S.turn===mine);$("pl-peer").classList.toggle("turn",!over&&S.turn===theirs);
  document.querySelectorAll(".col").forEach(col=>{
    const c=+col.dataset.c;
    col.disabled=over||S.turn!==mine||lowest(c)<0;
    col.querySelectorAll(".disc").forEach((d,r)=>{
      const i=r*COLS+c,v=S.grid[i],had=d.classList.contains("p1")||d.classList.contains("p2");
      d.className="disc"+(v?" p"+v:"")+(v&&!had&&i===S.last?" new":"")+(over&&S.result.line.includes(i)?" win":"");
    });
  });
  const t=$("turn-text");
  if(over){
    const p=S.result.p;
    t.textContent=p===0?"It is a draw":(p===mine?"You win!":peer+" wins");
    $("end-row").style.display="";$("end-note").textContent="Tap Play again and the other of you goes first.";
  }else t.textContent=S.turn===mine?"Your turn":peer+"'s turn";
}"""
    start = """$("btn-start").onclick=()=>startGame(false);
$("btn-again").onclick=()=>{if(S.phase!=="over")return;send({t:"again"});nextRound();};"""
    build("four", "Four in a Row", "Drop discs and connect four before your partner does. Live for two.", "Four in a Row",
          "Drop discs, connect four in a line. Row, column or diagonal.", "fourrow", css, html, state, cases, game, start,
          'if(S.phase==="game"||S.phase==="over")renderBar();')


def meld(build):
    css = """
.hud2{display:flex;justify-content:space-between;margin:22px 0 6px;color:var(--mute);font-size:14px}
.m-prompt{font-size:26px;text-align:center;margin:8px 0 18px;min-height:64px}
.m-pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.m-card{border-radius:18px;padding:16px 12px;background:rgba(0,0,0,.25);border:1px solid rgba(255,246,233,.14);text-align:center;min-height:104px}
.m-card small{display:block;color:var(--mute);font-size:12px;margin-bottom:6px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.m-card b{font-family:Fraunces,serif;font-size:30px;word-break:break-word;line-height:1.15;display:block}
.m-card.locked{border-color:var(--mint)}
.m-card.show b{animation:pop .3s ease}
.m-card.match{border-color:var(--gold);background:rgba(255,209,102,.16)}
.entry{display:flex;gap:10px;margin-top:18px}
.entry input{flex:1}
.entry button{flex:0 0 auto;padding:12px 22px}
.msg{min-height:22px;margin:12px 0 4px;font-size:15px;text-align:center;color:var(--mint);font-weight:600}
.history{margin-top:10px;display:flex;flex-direction:column;gap:6px}
.history div{font-size:14px;color:var(--mute);text-align:center}
.history b{color:var(--cream);font-weight:600}
""" + POP
    html = """<section id="s-game" class="screen">
  <div class="hud2"><span id="m-round">Round 1</span><span id="m-best"></span></div>
  <h2 class="m-prompt" id="m-prompt"></h2>
  <div class="m-pair">
    <div class="m-card" id="m-me"><small id="m-me-n"></small><b id="m-me-w">?</b></div>
    <div class="m-card" id="m-peer"><small id="m-peer-n"></small><b id="m-peer-w">?</b></div>
  </div>
  <form class="entry" id="m-form" autocomplete="off">
    <input id="m-word" maxlength="24" placeholder="Type a word" autocapitalize="none" autocorrect="off" spellcheck="false" aria-label="Your word">
    <button id="m-lock" type="submit">Lock in</button>
  </form>
  <div class="msg" id="m-status" role="status"></div>
  <div class="row" id="end-row" style="display:none"><button id="btn-again">Play again</button></div>
  <div class="history" id="m-hist"></div>
  <p class="foot muted" style="text-align:center"><a href="./">All games</a></p>
</section>
"""
    state = """const S={role:null,name:"",peerName:"",code:"",peer:null,conn:null,phase:"home",round:0,mine:[],theirs:[],history:[],best:0};"""
    cases = """    case "start":startGame(true);break;
    case "word":
      if(Number.isInteger(m.r)&&m.r>=S.round&&m.r<=S.round+2){S.theirs[m.r]=norm(String(m.w||""));check();}
      break;
    case "again":if(S.phase==="won")resetGame();break;"""
    game = """function norm(w){return String(w).toLowerCase().replace(/[^a-z0-9]/g,"").slice(0,24);}
function startGame(fromPeer){if(!fromPeer)send({t:"start"});resetGame();show("s-game");}
function resetGame(){
  S.round=0;S.mine=[];S.theirs=[];S.history=[];S.phase="input";
  $("end-row").style.display="none";renderRound();
}
function renderRound(){
  const h=S.history,last=h[h.length-1];
  $("m-round").textContent="Round "+(S.round+1);
  $("m-best").textContent=S.best?"Best: "+S.best+(S.best===1?" round":" rounds"):"";
  $("m-prompt").textContent=last?"You said \\u201C"+last.me+"\\u201D and \\u201C"+last.peer+"\\u201D. Now both say one word that connects them.":"Both of you, type any word. Try to land on the same one.";
  $("m-me-n").textContent=S.name+" (you)";$("m-peer-n").textContent=S.peerName||"Partner";
  for(const id of ["m-me","m-peer"]){$(id).className="m-card";$(id+"-w").textContent="?";}
  const inp=$("m-word");inp.value="";inp.disabled=false;$("m-lock").disabled=false;
  $("m-status").textContent="";
  $("m-hist").innerHTML=h.slice().reverse().map((x,i)=>"<div>Round "+(h.length-i)+": <b>"+esc(x.me)+"</b> and <b>"+esc(x.peer)+"</b></div>").join("");
  if(S.theirs[S.round]!==undefined)$("m-peer").classList.add("locked");
}
function esc(s){return String(s).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));}
function lockIn(e){
  e.preventDefault();
  const w=norm($("m-word").value);
  if(!w||S.phase!=="input"||S.mine[S.round]!==undefined)return;
  S.mine[S.round]=w;send({t:"word",r:S.round,w});
  $("m-word").disabled=true;$("m-lock").disabled=true;$("m-me").classList.add("locked");
  $("m-me-w").textContent="Locked";
  $("m-status").textContent=S.theirs[S.round]!==undefined?"":"Locked in. Waiting for "+(S.peerName||"your partner")+"...";
  check();
}
function check(){
  const r=S.round;
  if(S.phase!=="input")return;
  if(S.theirs[r]!==undefined&&S.mine[r]===undefined)$("m-peer").classList.add("locked");
  if(S.mine[r]===undefined||S.theirs[r]===undefined)return;
  S.phase="reveal";
  const a=S.mine[r],b=S.theirs[r];
  $("m-me-w").textContent=a;$("m-peer-w").textContent=b;
  $("m-me").className="m-card show";$("m-peer").className="m-card show";
  $("m-status").textContent="";
  if(a===b){
    S.phase="won";$("m-me").classList.add("match");$("m-peer").classList.add("match");
    const n=r+1;if(!S.best||n<S.best)S.best=n;
    $("m-best").textContent="Best: "+S.best+(S.best===1?" round":" rounds");
    $("m-prompt").textContent="Mind meld!";
    $("m-status").textContent="You both said \\u201C"+a+"\\u201D after "+n+(n===1?" round.":" rounds.");
    $("end-row").style.display="";
  }else{
    S.history.push({me:a,peer:b});
    $("m-status").textContent="Not the same. Next round starts in a moment.";
    setTimeout(()=>{if(S.phase==="reveal"&&S.round===r){S.round++;S.phase="input";renderRound();check();}},3600);
  }
}"""
    start = """$("btn-start").onclick=()=>startGame(false);
$("m-form").addEventListener("submit",lockIn);
$("btn-again").onclick=()=>{if(S.phase!=="won")return;send({t:"again"});resetGame();};"""
    build("meld", "Mind Meld", "Both type a word, then try to land on the same one. A cooperative game for two.", "Mind Meld",
          "Both type a word at the same moment. Keep going until you say the same one.", "mindmeld", css, html, state, cases, game, start,
          'if(S.phase!=="home"&&S.phase!=="lobby"){$("m-peer-n").textContent=S.peerName;}')



COMMON = """about above actor adult after again agent agree ahead alarm album alert alien alive allow alone along amber anger angle angry apart apple apply arena argue arise armor aroma array arrow aside asset avoid awake award aware badge baker basic beach beard begin being below bench berry birth black blade blame blank blast blaze bleed blend bless blind block blood bloom board boast boost booth bound brain brake brand brave bread break brick bride brief bring broad brown brush build bunch burst cabin cable camel candy carry carve catch cause chain chair chalk charm chart chase cheap check cheek cheer chess chest chief child chill choir chord civil claim class clean clear clerk click cliff climb clock close cloth cloud clown coach coast color couch could count court cover crack craft crane crash crazy cream creek crisp cross crowd crown crush curve cycle daily dance dealt death debut delay dense depth diary dirty dizzy dodge doubt dozen draft drain drama drank drawn dream dress dried drift drill drink drive drown eager early earth eight elbow elder elite email empty enemy enjoy enter equal error essay event every exact exist extra faith false fancy fault feast fence fever fiber field fifth fifty fight final first flame flash fleet flesh float flood floor flour fluid focus force forth forty found frame fresh front frost fruit funny ghost giant given glass globe glory glove going grace grade grain grand grant grape grass great green greet grief grill group grown guard guess guest guide habit happy harsh heart heavy hello hobby honey honor horse hotel house human humor ideal image imply index inner input issue ivory jelly jewel joint judge juice karma kitty knife knock label labor large laser later laugh layer learn lemon level light limit linen liver lobby local logic loose lover lucky lunch magic major maker maple march match maybe mayor meant medal media melon mercy merge merit metal meter might minor minus mixed model money month moral motor mount mouse mouth movie music naive nerve never newly night noble noise north novel nurse ocean offer often olive onion opera orbit order other otter ought outer owner paint panel panic paper party pasta patch pause peace pearl phase phone photo piano pilot pitch pizza place plain plane plant plate plaza point polar porch pound power press price pride prime print prize proof proud pulse punch pupil queen quick quiet quite quote radio raise rally ranch range rapid ratio reach react ready realm rebel refer relax reply rider ridge right rigid rival river robot rocky roman rough round route royal rural salad sauce scale scare scene scent scope score scout sense serve seven shade shake shape share sharp sheep sheet shelf shell shift shine shirt shock shoot shore short shown shrug sight silly since sixth skill skirt sleep slice slide small smart smell smile smoke snack snake solar solid solve sorry sound south space spare spark speak speed spell spend spice spike spill spine spoon sport spray squad stack staff stage stair stake stamp stand stare start state steak steam steel steep stick still stock stone stood store storm story stove strap straw strip stuck study stuff style sugar suite sunny super sweet swept swift swing sword table taste teach tease tempo thank theme thick thing think third thorn those three throw thumb tiger tight timer tired title toast today token tooth topic torch total touch tough towel tower toxic trace track trade trail train trait treat trend trial tribe trick tried troop truck truly trust truth twice twist ultra uncle under union unite unity until upper upset urban usage usual valid value video virus visit vital vivid vocal voice waist waste watch water weary weave wedge weigh whale wheat wheel where which while white whole whose width witch woman world worry worse worth would wound wrist write wrong yacht young youth zebra"""

WORDLE_WORDS_FILE = "words.txt"


def wordle(build, root):
    dic = set(w.strip() for w in open(root / "words.txt", encoding="utf8") if len(w.strip()) == 5)
    common = sorted(set(w for w in COMMON.split() if len(w) == 5 and w in dic))
    css = POP + """
.wlayout{display:flex;gap:14px;justify-content:center;align-items:flex-start;margin-top:6px}
.wgrid{display:grid;gap:6px;width:min(100%,290px)}
.wrow{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
.wt{aspect-ratio:1;border-radius:10px;border:2px solid rgba(255,246,233,.2);font-family:Fraunces,serif;font-weight:700;font-size:min(8vw,32px);
  display:flex;align-items:center;justify-content:center;text-transform:uppercase;background:rgba(0,0,0,.2)}
.wt.f{border-color:rgba(255,246,233,.6)}
.wt.g{background:#2f9d6e;border-color:#2f9d6e} .wt.y{background:#c99a2e;border-color:#c99a2e} .wt.b{background:#2c4a50;border-color:#2c4a50}
.pmini{display:flex;flex-direction:column;gap:4px;align-items:center}
.pmini h4{font-size:11px;color:var(--mute);font-weight:600;margin-bottom:2px;max-width:70px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:center}
.pm{display:grid;grid-template-columns:repeat(5,12px);gap:2px}
.pm i{display:block;height:12px;border-radius:3px;background:rgba(0,0,0,.25)}
.pm i.g{background:#2f9d6e} .pm i.y{background:#c99a2e} .pm i.b{background:#2c4a50}
.kb{margin:16px auto 0;max-width:460px;display:flex;flex-direction:column;gap:6px}
.kr{display:flex;gap:5px;justify-content:center}
.key{flex:1;min-width:0;height:48px;padding:0;border-radius:8px;font-size:15px;font-weight:600;background:rgba(255,246,233,.16);color:var(--cream);text-transform:uppercase}
.key.wide{flex:1.6;font-size:12px}
.key.g{background:#2f9d6e} .key.y{background:#c99a2e} .key.b{background:#2c4a50;color:var(--mute)}
.msg{min-height:22px;margin:10px 0 0;font-size:15px;text-align:center;font-weight:600;color:var(--gold)}
"""
    html = """<section id="s-game" class="screen">
  <div class="score3">
    <div class="pl" id="pl-me"><span class="mk">YOU</span><b id="sc-me">0</b><small id="nm-me"></small></div>
    <div class="pl mid"><span class="mk">DRAWS</span><b id="sc-draw">0</b><small>&nbsp;</small></div>
    <div class="pl" id="pl-peer"><span class="mk">THEM</span><b id="sc-peer">0</b><small id="nm-peer"></small></div>
  </div>
  <div class="turn-text" id="turn-text" role="status">Guess the five letter word</div>
  <div class="wlayout">
    <div class="wgrid" id="wgrid"></div>
    <div class="pmini"><h4 id="pm-name">Partner</h4><div id="pmini"></div></div>
  </div>
  <div class="msg" id="w-msg" role="status"></div>
  <div class="row" id="end-row" style="display:none;max-width:420px;margin:12px auto 0"><button id="btn-next">Next word</button></div>
  <p class="muted endnote" id="end-note"></p>
  <div class="kb" id="kb"></div>
  <p class="foot muted" style="text-align:center"><a href="./">All games</a></p>
</section>
"""
    state = 'const COMMON = ' + repr(common).replace("'", '"') + ';\nconst MAXG=6;\n' + """const S={role:null,name:"",peerName:"",code:"",peer:null,conn:null,phase:"home",dict:null,secret:"",rows:[],marks:[],cur:"",peerRows:[],done:false,ok:false,peerDone:null,over:false,wins:0,losses:0,draws:0};
fetch("words.txt").then(r=>r.text()).then(t=>{S.dict=new Set(t.split(/\\r?\\n/).filter(w=>w.length===5));}).catch(()=>{});"""
    cases = """    case "start":if(/^[a-z]{5}$/.test(m.secret||""))startRound(m.secret);break;
    case "g":if(typeof m.m==="string"&&/^[gyb]{5}$/.test(m.m)&&S.peerRows.length<MAXG){S.peerRows.push(m.m);renderAll();}break;
    case "done":
      S.peerDone={ok:!!m.ok,n:Math.min(MAXG,Math.max(1,m.n|0))};
      if(S.peerDone.ok&&!S.done&&S.rows.length>=S.peerDone.n){S.done=true;S.ok=false;send({t:"done",ok:false});}
      renderAll();evaluate();break;"""
    game = """function mark(g,s){
  const r=Array(5).fill("b"),c={};
  for(let i=0;i<5;i++){if(g[i]===s[i])r[i]="g";else c[s[i]]=(c[s[i]]||0)+1;}
  for(let i=0;i<5;i++){if(r[i]==="g")continue;if(c[g[i]]>0){r[i]="y";c[g[i]]--;}}
  return r.join("");
}
function limit(){return S.peerDone&&S.peerDone.ok?S.peerDone.n:MAXG;}
function hostStart(){
  if(!S.dict){banner("The word list is still loading. Try again in a moment.");setTimeout(()=>banner(""),2500);return;}
  const secret=COMMON[Math.floor(Math.random()*COMMON.length)];
  send({t:"start",secret});startRound(secret);
}
function startRound(secret){
  S.secret=secret;S.rows=[];S.marks=[];S.cur="";S.peerRows=[];S.done=false;S.ok=false;S.peerDone=null;S.over=false;S.phase="game";
  $("end-row").style.display="none";$("end-note").textContent="";$("w-msg").textContent="";
  buildGrid();renderAll();show("s-game");
}
function buildGrid(){
  const g=$("wgrid");g.innerHTML="";
  for(let r=0;r<MAXG;r++){const row=document.createElement("div");row.className="wrow";for(let c=0;c<5;c++){const t=document.createElement("div");t.className="wt";row.appendChild(t);}g.appendChild(row);}
  const kb=$("kb");kb.innerHTML="";
  ["qwertyuiop","asdfghjkl","*zxcvbnm<"].forEach(line=>{
    const kr=document.createElement("div");kr.className="kr";
    for(const ch of line){
      const b=document.createElement("button");b.type="button";b.className="key"+(ch==="*"||ch==="<"?" wide":"");b.dataset.k=ch;
      b.textContent=ch==="*"?"enter":ch==="<"?"\\u232B":ch;b.setAttribute("aria-label",ch==="*"?"Enter":ch==="<"?"Delete":ch);
      b.onclick=()=>press(ch);kr.appendChild(b);
    }
    kb.appendChild(kr);
  });
}
function press(k){
  if(S.phase!=="game"||S.done)return;
  if(k==="*")return submit();
  if(k==="<"){S.cur=S.cur.slice(0,-1);return renderAll();}
  if(/^[a-z]$/.test(k)&&S.cur.length<5){S.cur+=k;renderAll();}
}
function flash(t){$("w-msg").textContent=t;clearTimeout(flash.t);flash.t=setTimeout(()=>{$("w-msg").textContent="";},2200);}
function submit(){
  if(S.cur.length<5)return flash("Five letters, please");
  if(!S.dict)return flash("The word list is still loading");
  if(!S.dict.has(S.cur))return flash(S.cur.toUpperCase()+" is not in the word list");
  const g=S.cur,mk=mark(g,S.secret);
  S.rows.push(g);S.marks.push(mk);S.cur="";send({t:"g",m:mk});
  if(mk==="ggggg"){S.done=true;S.ok=true;send({t:"done",ok:true,n:S.rows.length});}
  else if(S.rows.length>=limit()){S.done=true;S.ok=false;send({t:"done",ok:false});}
  renderAll();evaluate();
}
function evaluate(){
  if(S.over||!S.done||!S.peerDone)return;
  S.over=true;S.phase="over";
  const a=S.ok?S.rows.length:99,b=S.peerDone.ok?S.peerDone.n:99;
  if(a<b)S.wins++;else if(a>b)S.losses++;else S.draws++;
  S.verdict=a<b?"You win!":a>b?(S.peerName||"Partner")+" wins":(a===99?"Nobody got it":"A draw");
  renderAll();
}
function renderAll(){
  const peer=S.peerName||"Partner";
  $("nm-me").textContent=S.name+" (you)";$("nm-peer").textContent=peer;$("pm-name").textContent=peer;
  $("sc-me").textContent=S.wins;$("sc-peer").textContent=S.losses;$("sc-draw").textContent=S.draws;
  const rows=$("wgrid").children;
  for(let r=0;r<MAXG;r++){
    const tiles=rows[r].children;
    for(let c=0;c<5;c++){
      const t=tiles[c];let letter="",cls="wt";
      if(r<S.rows.length){letter=S.rows[r][c];cls+=" "+S.marks[r][c];}
      else if(r===S.rows.length&&!S.done){letter=S.cur[c]||"";if(letter)cls+=" f";}
      t.textContent=letter;t.className=cls;
    }
  }
  const pm=$("pmini");pm.innerHTML="";
  for(let r=0;r<MAXG;r++){const row=document.createElement("div");row.className="pm";for(let c=0;c<5;c++){const i=document.createElement("i");if(S.peerRows[r])i.className=S.peerRows[r][c];row.appendChild(i);}pm.appendChild(row);}
  const best={};
  S.rows.forEach((g,r)=>{for(let c=0;c<5;c++){const k=g[c],m=S.marks[r][c],rank={g:3,y:2,b:1};if(!best[k]||rank[m]>rank[best[k]])best[k]=m;}});
  document.querySelectorAll(".key").forEach(k=>{const ch=k.dataset.k;k.className="key"+(ch==="*"||ch==="<"?" wide":"")+(best[ch]?" "+best[ch]:"");});
  const t=$("turn-text");
  if(S.over){
    t.textContent=S.verdict;
    $("end-note").textContent="The word was "+S.secret.toUpperCase()+". "+(S.role==="host"?"":"Waiting for the host to pick the next word.");
    $("end-row").style.display=S.role==="host"?"":"none";
  }else if(S.done){
    t.textContent=S.ok?"Solved in "+S.rows.length+"!":"Out of guesses";
    $("end-note").textContent="Waiting for "+peer+" to finish...";
  }else t.textContent="Guess the five letter word";
}
document.addEventListener("keydown",e=>{
  if(S.phase!=="game"||e.ctrlKey||e.metaKey||e.altKey)return;
  if(e.key==="Enter")press("*");else if(e.key==="Backspace")press("<");else if(/^[a-zA-Z]$/.test(e.key))press(e.key.toLowerCase());
});"""
    start = """$("btn-start").onclick=hostStart;
$("btn-next").onclick=()=>{if(S.phase==="over"&&S.role==="host")hostStart();};"""
    build("wordle", "Wordle Duel", "Both of you guess the same hidden word. Fewest guesses wins. Live for two.", "Wordle Duel",
          "Same hidden word, six guesses each. Fewest guesses wins.", "wordleduel", css, html, state, cases, game, start,
          'if(S.phase==="game"||S.phase==="over")renderAll();')



PROMPTS = """cat|dog|fish|bird|horse|elephant|giraffe|penguin|butterfly|snail|turtle|rabbit|monkey|snake|spider|bee|owl|whale|shark|octopus|crab|duck|pig|cow|lion|frog|pizza|banana|apple|burger|ice cream|cake|cookie|coffee|egg|bread|popcorn|carrot|watermelon|cheese|spaghetti|house|car|bicycle|airplane|boat|train|rocket|bus|tent|bridge|castle|lighthouse|umbrella|glasses|key|clock|candle|balloon|guitar|piano|camera|phone|laptop|book|pencil|scissors|lamp|chair|bed|door|window|ladder|sun|moon|star|rainbow|cloud|tree|flower|mountain|volcano|beach|waterfall|snowman|heart|wedding ring|kiss|gift|fireworks|crown|ghost|robot|dragon|pirate|mermaid|angel|sleeping|dancing|swimming|running|cooking|fishing|painting|hug|jellyfish|bicycle race|birthday cake|love letter|sunset|campfire|treasure map|tooth brush|football|basketball|headphones|toothbrush"""


def draw(build):
    words = sorted(set(PROMPTS.split("|")))
    css = POP + """
.hud2{display:flex;justify-content:space-between;margin:22px 0 6px;color:var(--mute);font-size:14px}
.d-role{text-align:center;font-family:Fraunces,serif;font-size:22px;font-weight:700;min-height:56px;line-height:1.2}
.d-role small{display:block;font-family:Archivo,system-ui,sans-serif;font-weight:500;font-size:14px;color:var(--mute);letter-spacing:.2em;margin-top:6px}
.d-time{height:6px;border-radius:99px;background:rgba(255,246,233,.12);overflow:hidden;margin:6px 0 10px}
.d-time i{display:block;height:100%;width:100%;background:linear-gradient(90deg,var(--coral),var(--gold))}
.canvas-wrap{max-width:420px;margin:0 auto;border-radius:18px;overflow:hidden;border:1px solid rgba(255,246,233,.2);background:#FFF6E9;line-height:0}
canvas{width:100%;height:auto;display:block;touch-action:none;cursor:crosshair}
.tools{max-width:420px;margin:12px auto 0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center}
.sw{width:34px;height:34px;padding:0;border-radius:50%;border:3px solid rgba(255,246,233,.25)}
.sw.on{border-color:var(--cream);transform:scale(1.12)}
.tools .ghost{padding:9px 14px;font-size:14px}
.sz{width:36px;height:36px;padding:0;border-radius:50%;background:rgba(255,246,233,.12);display:flex;align-items:center;justify-content:center}
.sz i{display:block;border-radius:50%;background:var(--cream)}
.sz.on{outline:2px solid var(--gold)}
.entry{display:flex;gap:10px;margin:14px auto 0;max-width:420px}
.entry input{flex:1}
.entry button{flex:0 0 auto;padding:12px 22px}
.feed{max-width:420px;margin:12px auto 0;display:flex;flex-direction:column;gap:6px}
.feed div{font-size:15px;padding:8px 12px;border-radius:12px;background:rgba(0,0,0,.2)}
.feed div b{color:var(--gold);font-weight:600}
.feed div.ok{background:rgba(111,227,184,.2);border:1px solid var(--mint)}
.reveal{max-width:420px;margin:14px auto 0;text-align:center;padding:18px;border-radius:18px;background:rgba(255,209,102,.14);border:1px solid var(--gold);display:none}
.reveal h3{font-family:Fraunces,serif;font-size:26px;margin-bottom:4px}
"""
    html = """<section id="s-game" class="screen">
  <div class="hud2"><span id="d-round"></span><span id="d-solved"></span></div>
  <div class="d-role" id="d-role" role="status"></div>
  <div class="d-time"><i id="d-bar"></i></div>
  <div class="canvas-wrap"><canvas id="cv" width="600" height="600" aria-label="Drawing board"></canvas></div>
  <div class="tools" id="tools" style="display:none"></div>
  <form class="entry" id="g-form" autocomplete="off" style="display:none">
    <input id="g-input" placeholder="Type your guess" autocapitalize="none" autocorrect="off" spellcheck="false" aria-label="Your guess">
    <button type="submit">Guess</button>
  </form>
  <div class="feed" id="feed"></div>
  <div class="reveal" id="d-reveal"><h3 id="r-title"></h3><p id="r-text"></p><div class="row" id="r-row" style="display:none"><button id="btn-again">Play again</button></div></div>
  <p class="foot muted" style="text-align:center"><a href="./">All games</a></p>
</section>
"""
    state = "const WORDS = " + repr(words).replace("'", '"') + ";\n" + """const ROUNDS=6,ROUND_SEC=90,BG="#FFF6E9";
const COLORS=["#1b1b1b","#E5484D","#F5A524","#2FA37A","#3B82F6","#8E4EC6"];
const S={role:null,name:"",peerName:"",code:"",peer:null,conn:null,phase:"home",round:0,solved:0,word:"",pat:null,order:[],wi:0,
  store:{},pending:{},cur:null,sent:0,sid:1,color:COLORS[0],size:5,erase:false,t0:0,timer:null,flush:null};"""
    cases = """    case "start":startGame(true);break;
    case "round":S.pending[m.r]=m;if(m.r===S.round&&S.phase==="play"&&!amDrawer())applyRound(m);break;
    case "seg":{
      const st=(S.store[m.r]=S.store[m.r]||[]);let s=st.find(x=>x.id===m.id);
      if(!s){s={id:m.id,c:String(m.c||"#000"),w:Math.min(40,Math.max(1,+m.w||5)),pts:[]};st.push(s);}
      for(const p of (m.pts||[]).slice(0,400))if(Array.isArray(p)&&p.length===2)s.pts.push([+p[0],+p[1]]);
      if(m.r===S.round)render();break;}
    case "undo":if(S.store[m.r])S.store[m.r].pop();if(m.r===S.round)render();break;
    case "clear":S.store[m.r]=[];if(m.r===S.round)render();break;
    case "guess":if(S.phase==="play"&&amDrawer()&&typeof m.g==="string")gotGuess(m.g.slice(0,40));break;
    case "reveal":if(m.r===S.round&&S.phase==="play"&&!amDrawer())doReveal(String(m.word||""),!!m.solved,String(m.g||""));break;
    case "again":if(S.phase==="final")startGame(true);break;"""
    game = """const cv=$("cv"),ctx=cv.getContext("2d");
const amDrawer=()=>((S.round%2===0?"host":"guest")===S.role);
const strokes=()=>(S.store[S.round]=S.store[S.round]||[]);
const norm=s=>String(s).toLowerCase().replace(/[^a-z]/g,"");
const same=(a,b)=>a===b||a+"s"===b||a===b+"s";
function shuffle(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
function esc(s){return String(s).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));}
function pattern(w){return w.split(" ").map(x=>x.replace(/./g,"_ ").trim()).join("   ");}

function startGame(fromPeer){
  if(!fromPeer)send({t:"start"});
  S.solved=0;S.round=0;S.store={};S.pending={};S.order=shuffle(WORDS);S.wi=0;
  $("d-reveal").style.display="none";$("r-row").style.display="none";
  show("s-game");buildTools();beginRound();
}
function beginRound(){
  S.phase="play";S.cur=null;S.word="";S.pat=null;clearInterval(S.timer);clearInterval(S.flush);
  $("d-reveal").style.display="none";$("feed").innerHTML="";$("g-input").value="";
  $("d-round").textContent="Drawing "+(S.round+1)+" of "+ROUNDS;$("d-solved").textContent="Solved together: "+S.solved;
  $("d-bar").style.width="100%";render();
  if(amDrawer()){
    $("tools").style.display="";$("g-form").style.display="none";
    pickWord();
    send({t:"round",r:S.round,pat:pattern(S.word)});
    startTimer(true);
    S.flush=setInterval(flushStroke,300);
  }else{
    $("tools").style.display="none";$("g-form").style.display="";$("g-input").disabled=true;
    $("d-role").innerHTML=esc(S.peerName||"Your partner")+" is picking something to draw...";
    if(S.pending[S.round])applyRound(S.pending[S.round]);
  }
}
function pickWord(){
  S.word=S.order[S.wi++%S.order.length];
  $("d-role").innerHTML="Draw this: "+esc(S.word.toUpperCase())+"<small>"+esc(pattern(S.word))+"</small>";
}
function applyRound(m){
  S.pat=String(m.pat||"");
  $("d-role").innerHTML="Guess what "+esc(S.peerName||"your partner")+" is drawing<small>"+esc(S.pat)+"</small>";
  $("g-input").disabled=false;startTimer(false);
}
function startTimer(authority){
  clearInterval(S.timer);S.t0=Date.now();
  S.timer=setInterval(()=>{
    const left=Math.max(0,ROUND_SEC-(Date.now()-S.t0)/1000);
    $("d-bar").style.width=(left/ROUND_SEC*100)+"%";
    if(left<=0){clearInterval(S.timer);if(authority&&S.phase==="play"){send({t:"reveal",r:S.round,word:S.word,solved:false,g:""});doReveal(S.word,false,"");}}
  },250);
}
/* guessing */
function gotGuess(g){
  const f=$("feed"),d=document.createElement("div");
  const ok=same(norm(g),norm(S.word));
  d.className=ok?"ok":"";d.innerHTML="<b>"+esc(S.peerName||"Partner")+":</b> "+esc(g);f.prepend(d);
  if(ok){S.solved++;send({t:"reveal",r:S.round,word:S.word,solved:true,g});doReveal(S.word,true,g);}
}
function submitGuess(e){
  e.preventDefault();
  const g=$("g-input").value.trim();
  if(!g||S.phase!=="play"||amDrawer()||$("g-input").disabled)return;
  send({t:"guess",g});
  const d=document.createElement("div");d.innerHTML="<b>You:</b> "+esc(g);$("feed").prepend(d);
  $("g-input").value="";
}
function doReveal(word,solved,g){
  S.phase="reveal";clearInterval(S.timer);clearInterval(S.flush);flushStroke();
  if(solved&&!amDrawer())S.solved++;
  $("d-solved").textContent="Solved together: "+S.solved;
  $("g-input").disabled=true;
  const last=S.round>=ROUNDS-1;
  $("r-title").textContent=solved?"Got it!":"Time is up";
  $("r-text").textContent=(solved?"It was ":"It was ")+word.toUpperCase()+(solved&&g&&!same(norm(g),norm(word))?"":"")+(last?"":". Next drawing in a moment.");
  $("d-reveal").style.display="block";
  if(last){setTimeout(finalScreen,2500);}
  else setTimeout(()=>{if(S.phase==="reveal"){S.round++;beginRound();}},5000);
}
function finalScreen(){
  if(S.phase!=="reveal")return;
  S.phase="final";
  $("r-title").textContent="You solved "+S.solved+" of "+ROUNDS;
  $("r-text").textContent=S.solved>=5?"What a team.":S.solved>=3?"Good teamwork.":"Your drawings are a mystery. Try again.";
  $("r-row").style.display="";$("tools").style.display="none";$("g-form").style.display="none";
}
/* drawing */
function render(){
  ctx.fillStyle=BG;ctx.fillRect(0,0,600,600);ctx.lineCap="round";ctx.lineJoin="round";
  for(const s of strokes()){
    ctx.strokeStyle=ctx.fillStyle=s.c;ctx.lineWidth=s.w*2;
    if(s.pts.length===1){ctx.beginPath();ctx.arc(s.pts[0][0]*600,s.pts[0][1]*600,s.w,0,7);ctx.fill();continue;}
    ctx.beginPath();s.pts.forEach((p,i)=>i?ctx.lineTo(p[0]*600,p[1]*600):ctx.moveTo(p[0]*600,p[1]*600));ctx.stroke();
  }
}
function pt(e){const r=cv.getBoundingClientRect();return[Math.min(1,Math.max(0,(e.clientX-r.left)/r.width)),Math.min(1,Math.max(0,(e.clientY-r.top)/r.height))];}
function canDraw(){return S.phase==="play"&&amDrawer();}
cv.addEventListener("pointerdown",e=>{
  if(!canDraw())return;e.preventDefault();cv.setPointerCapture(e.pointerId);
  S.cur={id:S.sid++,c:S.erase?BG:S.color,w:S.size,pts:[pt(e)]};S.sent=0;strokes().push(S.cur);render();
});
cv.addEventListener("pointermove",e=>{if(!S.cur)return;e.preventDefault();S.cur.pts.push(pt(e));render();});
function endStroke(){if(!S.cur)return;flushStroke();S.cur=null;}
cv.addEventListener("pointerup",endStroke);cv.addEventListener("pointercancel",endStroke);
function flushStroke(){
  const s=S.cur;if(!s||S.sent>=s.pts.length)return;
  send({t:"seg",r:S.round,id:s.id,c:s.c,w:s.w,pts:s.pts.slice(S.sent).map(p=>[+p[0].toFixed(4),+p[1].toFixed(4)])});
  S.sent=s.pts.length;
}
function buildTools(){
  const t=$("tools");t.innerHTML="";
  COLORS.forEach((c,i)=>{const b=document.createElement("button");b.type="button";b.className="sw"+(i===0?" on":"");b.style.background=c;b.setAttribute("aria-label","Colour "+(i+1));
    b.onclick=()=>{S.color=c;S.erase=false;sync();};t.appendChild(b);});
  [[4,"Thin"],[11,"Thick"]].forEach(([w,n],i)=>{const b=document.createElement("button");b.type="button";b.className="sz"+(i===0?" on":"");b.dataset.w=w;
    b.setAttribute("aria-label",n+" brush");b.innerHTML='<i style="width:'+(w+4)+'px;height:'+(w+4)+'px"></i>';b.onclick=()=>{S.size=w;sync();};t.appendChild(b);});
  const mk=(txt,fn)=>{const b=document.createElement("button");b.type="button";b.className="ghost";b.textContent=txt;b.onclick=fn;t.appendChild(b);};
  mk("Eraser",()=>{S.erase=!S.erase;sync();});
  mk("Undo",()=>{if(!canDraw())return;endStroke();strokes().pop();send({t:"undo",r:S.round});render();});
  mk("Clear",()=>{if(!canDraw())return;endStroke();S.store[S.round]=[];send({t:"clear",r:S.round});render();});
  mk("New word",()=>{if(!canDraw())return;pickWord();send({t:"round",r:S.round,pat:pattern(S.word)});});
  function sync(){
    [...t.querySelectorAll(".sw")].forEach((b,i)=>b.classList.toggle("on",!S.erase&&COLORS[i]===S.color));
    [...t.querySelectorAll(".sz")].forEach(b=>b.classList.toggle("on",+b.dataset.w===S.size));
  }
}"""
    start = """$("btn-start").onclick=()=>startGame(false);
$("g-form").addEventListener("submit",submitGuess);
$("btn-again").onclick=()=>{if(S.phase!=="final")return;send({t:"again"});startGame(true);};"""
    build("draw", "Draw and Guess", "One of you draws, the other guesses. Swap each round. Live for two.", "Draw and Guess",
          "One draws a secret word, the other guesses it. You swap every round.", "drawguess", css, html, state, cases, game, start, "")


def run(build, root):
    four(build)
    meld(build)
    wordle(build, root)
    draw(build)
