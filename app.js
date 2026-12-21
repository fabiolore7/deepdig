/* DEEPDIG player — web app. YouTube is the audio source; the app must stay open. */
{
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt = s => { s = Math.max(0, Math.floor(s || 0)); return Math.floor(s/60) + ":" + String(s%60).padStart(2,"0"); };
const enc = encodeURIComponent;
const LS = "deepdig.app.v2";
const LABEL = {3:"❤️ Da comprare", 2:"👍 Mi piace", 1:"😐 Indifferente", 0:"👎 Scarta"};
const PAL = ["#7a2f24","#24464a","#3d3a5c","#5a4a22","#2c4a2a","#4a2840","#20364f","#55301c","#3b3b36","#4c1f2a"];
const hash = s => [...s].reduce((a,c)=>(a*31+c.charCodeAt(0))>>>0, 7);
const col = t => PAL[hash(t.label || t.id) % PAL.length];

/* ---------- state ---------- */
// Pool of candidates (queue.json) is re-ranked on the phone after every rating.
let st = {pool:[], cur:null, hist:[], played:{}, ratings:{}, intro:true, introSec:45, auto:true, drop:false, broken:{}};
try {
  const old = JSON.parse(localStorage.getItem("deepdig.app.v1") || "null");
  Object.assign(st, JSON.parse(localStorage.getItem(LS) || "null") || (old ? {ratings:old.ratings || {}, intro:old.intro, introSec:old.introSec, auto:old.auto, drop:old.drop} : {}));
} catch(e) {}
const save = () => { try { localStorage.setItem(LS, JSON.stringify(st)); } catch(e) {} };
const byId = id => st.pool.find(t => t.id === id);
const cur = () => byId(st.cur) || st.pool[0];
const rating = id => st.ratings[id]?.v;

function toast(m){ const t=$("toast"); t.textContent=m; t.style.display="block"; clearTimeout(toast.h); toast.h=setTimeout(()=>t.style.display="none",2600); }

/* similarity between two pool tracks, from cosine.club neighbour lists (either direction) */
let NB = new Map();
function buildNB(){
  NB = new Map();
  const put = (a,b,s) => { if (!NB.has(a)) NB.set(a,new Map()); const m = NB.get(a); m.set(b, Math.max(m.get(b) || 0, s)); };
  st.pool.forEach(t => (t.nb || []).forEach(([o,s]) => { put(t.id,o,s); put(o,t.id,s); }));
}
const EFFECT = {3:0.7, 2:0.45, 1:-0.12, 0:-0.55};
function dyn(t){
  let s = t.score || 1;
  const m = NB.get(t.id);
  if (m) for (const [o,sim] of m) { const r = rating(o); if (r !== undefined) s += EFFECT[r] * Math.max(0, (sim - 0.85) * 10); }
  if (t.vinyl) s += 0.05;
  return s;
}
function upcoming(){
  return st.pool.filter(t => t.id !== cur()?.id && rating(t.id) === undefined && !st.played[t.id] && !st.broken[t.id])
    .map(t => ({t, s:dyn(t)})).sort((a,b) => b.s - a.s).map(x => x.t);
}
function why(t){
  const ps = (t.pos || []).slice().sort((a,b) => b[1]*b[2] - a[1]*a[2]);
  const boost = [...(NB.get(t.id) || [])].filter(([o]) => rating(o) >= 2).sort((a,b) => b[1]-a[1])[0];
  if (boost) { const o = byId(boost[0]); return `Simile a ${o.title} che ti è piaciuto (${Math.round(boost[1]*100)}%)`; }
  if (ps.length) return `Simile a ${ps[0][0].split(" – ")[1]} (${Math.round(ps[0][2]*100)}%)${ps.length > 1 ? ` e ad altri ${ps.length-1}` : ""}`;
  return t.reason || "";
}
function norm(t){
  if (!t.price) t.price = t.forSale ? `${t.forSale} copie su Discogs, da $${Number(t.lowest).toFixed(2)}` : (t.discogs ? "Copie in vendita: da verificare" : "Edizione fisica non trovata");
  if (!t.stock) t.stock = t.forSale ? "usato" : "";
  if (!t.discogs) t.discogs = "https://www.discogs.com/search/?q=" + enc(t.artist + " " + t.title);
  t.label = t.label || ""; t.cat = t.cat || ""; t.format = t.format || ""; t.version = t.version || "";
  return t;
}
async function loadQueue(manual){
  try {
    const r = await fetch("queue.json?ts=" + Date.now(), {cache:"no-store"});
    const q = await r.json();
    const have = new Set(st.pool.map(t => t.id));
    const fresh = q.tracks.map(norm);
    const add = fresh.filter(t => !have.has(t.id)).length;
    st.pool = fresh.concat(st.pool.filter(t => !fresh.some(x => x.id === t.id) && rating(t.id) !== undefined));
    st.source = q.source; buildNB(); save();
    if (manual) toast(add ? `${add} brani nuovi nel flusso` : "Nessun brano nuovo per ora");
  } catch(e) { buildNB(); if (manual) toast("Coda non aggiornata: sei offline?"); }
}

/* ---------- YouTube player ---------- */
let yt = null, ready = false, playing = false, dropEnd = 0, dropDone = false, pendingPlay = false;
window.onYouTubeIframeAPIReady = () => {
  yt = new YT.Player("yt", {
    width:"100%", height:"100%",
    playerVars:{playsinline:1, rel:0, modestbranding:1, iv_load_policy:3},
    events:{
      onReady: () => { ready = true; if (cur()) cue(false); },
      onStateChange: e => {
        playing = e.data === YT.PlayerState.PLAYING;
        if (playing) {
          $("ph").style.display = "none";
          if (st.drop && !dropDone) { const d = yt.getDuration(); if (d > 90) { const s = Math.round(d*0.4); yt.seekTo(s, true); dropEnd = s + 60; } dropDone = true; }
        }
        if (e.data === YT.PlayerState.ENDED) { if (st.auto) next(true); }
        setPlayIcons();
        if ("mediaSession" in navigator) navigator.mediaSession.playbackState = playing ? "playing" : "paused";
      },
      onError: e => {
        const t = cur(); if (!t) return;
        st.broken[t.id] = e.data; save(); renderPlayer();
        const msg = (e.data === 101 || e.data === 150) ? "Il caricatore non permette la riproduzione fuori da YouTube" : "Video non disponibile";
        toast(msg + (st.auto ? ": passo al prossimo" : ""));
        if (st.auto) setTimeout(() => next(true), 1500);
      }
    }
  });
};
(() => { const s = document.createElement("script"); s.src = "https://www.youtube.com/iframe_api"; s.onerror = () => toast("YouTube non raggiungibile"); document.head.appendChild(s); })();

function startAt(){ return st.intro && !st.drop ? st.introSec : 0; }
function cue(autoplay){
  const t = cur(); if (!t) return;
  dropDone = false; dropEnd = 0;
  $("ph").style.display = "";
  renderPlayer();
  if (!ready) { pendingPlay = autoplay; return; }
  const o = {videoId:t.yt, startSeconds:startAt()};
  autoplay ? yt.loadVideoById(o) : yt.cueVideoById(o);
  setMeta();
}
function play(){ if (!ready) return; yt.playVideo(); }
function pause(){ if (!ready) return; yt.pauseVideo(); }
function toggle(){ playing ? pause() : play(); }
function seek(s){ if (!ready) return; const d = yt.getDuration() || 0; yt.seekTo(Math.max(0, Math.min(s, d - 1)), true); }
function rel(delta){ if (ready) seek(yt.getCurrentTime() + delta); }
function goId(id, autoplay){ const c = cur(); if (c && c.id !== id) { st.hist.push(c.id); st.hist = st.hist.slice(-100); } st.cur = id; save(); cue(autoplay); renderLists(); }
function next(autoplay = playing){
  const c = cur(); if (c) st.played[c.id] = 1;
  const n = upcoming()[0];
  if (!n) { toast("Flusso finito: premi Aggiorna nella Coda"); return; }
  goId(n.id, autoplay);
}
function prev(){
  if (ready && yt.getCurrentTime() - startAt() > 5) return seek(startAt());
  const p = st.hist.pop(); if (!p) return seek(startAt());
  st.cur = p; save(); cue(playing); renderLists();
}

/* ---------- headphones / lock screen (Media Session) ---------- */
function setMeta(){
  const t = cur(); if (!t || !("mediaSession" in navigator) || typeof MediaMetadata === "undefined") return;
  try { navigator.mediaSession.metadata = new MediaMetadata({title:t.title, artist:t.artist, album:`${t.label} · ${t.cat}`, artwork:[{src:`https://i.ytimg.com/vi/${t.yt}/hqdefault.jpg`, sizes:"480x360", type:"image/jpeg"}]}); } catch(e) {}
}
if ("mediaSession" in navigator) {
  const h = (a, f) => { try { navigator.mediaSession.setActionHandler(a, f); } catch(e) {} };
  h("play", play); h("pause", pause); h("nexttrack", () => next(true)); h("previoustrack", prev);
  h("seekforward", () => rel(15)); h("seekbackward", () => rel(-15));
  h("seekto", d => seek(d.seekTime));
}

/* ---------- progress ---------- */
setInterval(() => {
  if (!ready || !cur()) return;
  const c = yt.getCurrentTime() || 0, d = yt.getDuration() || 0;
  $("tc").textContent = fmt(c); $("td").textContent = fmt(d);
  const p = d ? c / d * 100 : 0;
  $("pFg").style.width = p + "%"; $("pK").style.left = p + "%";
  $("pIn").style.width = (st.intro && d ? Math.min(100, st.introSec / d * 100) : 0) + "%";
  if (st.drop && dropEnd && c >= dropEnd) { dropEnd = 0; st.auto ? next(true) : pause(); }
}, 250);
const pr = $("prog");
const seekEv = e => { if (!ready) return; const r = pr.getBoundingClientRect(); seek((e.clientX - r.left) / r.width * (yt.getDuration() || 0)); };
pr.addEventListener("pointerdown", e => { pr.setPointerCapture(e.pointerId); seekEv(e); });
pr.addEventListener("pointermove", e => { if (e.buttons) seekEv(e); });
pr.addEventListener("keydown", e => { if (e.key === "ArrowRight") { e.preventDefault(); rel(15); } if (e.key === "ArrowLeft") { e.preventDefault(); rel(-15); } });

/* ---------- rendering ---------- */
function setPlayIcons(){
  const icon = playing ? '<path d="M6 5h4v14H6zM14 5h4v14h-4z"/>' : '<path d="M8 5v14l11-7z"/>';
  $("ppIcon").innerHTML = icon; $("mIcon").innerHTML = icon;
  $("pp").setAttribute("aria-label", playing ? "Pausa" : "Play");
}
function buyLinks(t){
  const s = `${t.artist} ${t.title}`;
  return [
    {h:t.discogs.replace("/release/","/sell/release/"), l:"Vinile · Discogs", s:"Mercato usato", pri:true},
    t.shop ? {h:t.shop, l:"Vinile · " + t.shopName.replace(" (USA)",""), s:t.stock==="esaurito" ? "Esaurito, backorder" : "Disponibile", pri:true}
           : {h:"https://www.deejay.de/" + enc(t.cat.replace(/[\s-]/g,"")), l:"Vinile · deejay.de", s:"Cerca per catalogo", pri:true},
    {h:"https://bandcamp.com/search?q=" + enc(s), l:"Digitale · Bandcamp", s:"Cerca"},
    {h:"https://www.beatport.com/search?q=" + enc(s), l:"Digitale · Beatport", s:"Cerca"},
    {h:t.discogs, l:"Scheda Discogs", s:t.cat},
    {h:"https://www.google.com/search?q=" + enc(`"${t.artist}" "${t.title}" ${t.cat} vinyl`), l:"Cerca su Google", s:"Se mancano risultati"}
  ];
}
function renderPlayer(){
  const t = cur(); if (!t) return;
  $("video").style.setProperty("--c1", col(t));
  $("phLabel").textContent = t.label; $("phCat").textContent = `${t.cat} · ${t.year} · premi play`;
  $("title").textContent = t.title; $("artist").textContent = t.artist;
  $("ver").innerHTML = `${esc(why(t))}${(t.styles || t.style) ? " · " + esc(t.styles || t.style) : ""}${st.broken[t.id] ? '<span class="flag">non riproducibile qui</span>' : ""}`;
  $("introLbl").textContent = st.drop ? "anteprima drop: 60 s" : (st.intro ? `parte da ${fmt(st.introSec)}` : "");
  document.querySelectorAll("#rate button").forEach(b => b.setAttribute("aria-pressed", rating(t.id) === +b.dataset.v));
  $("tIntro").setAttribute("aria-pressed", st.intro); $("introSec").textContent = fmt(st.introSec);
  $("tAuto").setAttribute("aria-pressed", st.auto); $("tDrop").setAttribute("aria-pressed", st.drop);
  $("rel").innerHTML = `<h2>${esc(t.artist)} – ${esc(t.rel || t.title)}</h2>${t.label ? "" : `<div class="meta">Label e catalogo: apri la scheda Discogs</div>`}
   ${t.label ? `<div class="meta">${esc(t.label)} · ${esc(t.cat)} · ${t.year || ""} · ${esc(t.format)}</div>` : ""}
   <ul class="tl">${(t.tracklist || []).map(([p,name,isCur]) => [p,name,isCur || name.toLowerCase().replace(/[^a-z0-9]/g,"") === t.title.toLowerCase().replace(/[^a-z0-9]/g,"")]).map(([p,name,isCur]) => `<li class="${isCur ? "cur" : ""}"><span class="pos">${esc(p)}</span><span>${esc(name)}</span>${isCur ? `<span class="pos">${playing ? "in riproduzione" : "questo brano"}</span>` : `<a class="pos" href="https://www.youtube.com/results?search_query=${enc(t.artist + " " + name)}" target="_blank" rel="noopener">cerca ↗</a>`}</li>`).join("")}</ul>
   <div class="stock"><b>${({usato:"Usato", esaurito:"Esaurito nei negozi", disponibile:"Disponibile"})[t.stock] || "Da verificare"}</b> · ${esc(t.price || "")}</div>
   <div class="buy">${buyLinks(t).map(b => `<a class="${b.pri ? "pri" : ""}" href="${esc(b.h)}" target="_blank" rel="noopener">${esc(b.l)}<small>${esc(b.s)}</small></a>`).join("")}
   <a href="https://www.youtube.com/watch?v=${esc(t.yt)}" target="_blank" rel="noopener">Apri su YouTube<small>Video originale</small></a>
   ${t.cosine ? `<a href="${esc(t.cosine)}" target="_blank" rel="noopener">cosine.club<small>Brani simili</small></a>` : ""}</div>`;
  renderMini();
}
function renderMini(){
  const t = cur(); if (!t) return;
  $("mini").classList.toggle("on", !$("vPlayer").classList.contains("on"));
  $("mT").textContent = t.title; $("mA").textContent = t.artist;
  $("mTh").style.background = `${col(t)} center/cover url("https://i.ytimg.com/vi/${t.yt}/default.jpg")`;
}
const thumb = t => `<div class="th" style="background:${col(t)} center/cover url('https://i.ytimg.com/vi/${esc(t.yt)}/default.jpg')"></div>`;
function rowRate(t){ return `<div class="qr">${[3,2,1,0].map(v => `<button data-qr="${esc(t.id)}" data-v="${v}" aria-pressed="${rating(t.id) === v}" aria-label="${LABEL[v]}">${LABEL[v].split(" ")[0]}</button>`).join("")}</div>`; }
function renderLists(){
  const c = cur(), up = upcoming();
  const heard = st.pool.filter(t => st.played[t.id] && rating(t.id) === undefined && t.id !== c?.id);
  $("qInfo").textContent = `${up.length} nel flusso · si riordina a ogni voto`;
  const row = (t, tag) => `<div class="row ${t.id === c?.id ? "now" : ""}">${thumb(t)}<div><b>${esc(t.title)}</b><small>${esc(t.artist)}${t.label ? " · " + esc(t.label) : ""}${t.year ? " · " + t.year : ""}</small><br><span class="why">${esc(tag)}</span>${rowRate(t)}</div><div class="act"><button data-go="${esc(t.id)}" aria-label="Riproduci">▶</button></div></div>`;
  $("queue").innerHTML = (c ? row(c, "In riproduzione · " + why(c)) : "")
    + (heard.length ? `<h3 class="sub">Ascoltati, da votare</h3>` + heard.slice(-10).reverse().map(t => row(t, why(t))).join("") : "")
    + `<h3 class="sub">Prossimi</h3>` + (up.slice(0, 40).map(t => row(t, why(t))).join("") || `<p class="empty">Flusso finito: premi Aggiorna.</p>`);
  const ids = [c, ...up].filter(Boolean).map(t => t.yt).slice(0, 50);
  $("ytList").href = "https://www.youtube.com/watch_videos?video_ids=" + ids.join(",");
  $("ytList").querySelector("small").textContent = `prossimi ${ids.length} brani · senza pubblicità con il Premium, cuffie e schermo bloccato`;
  const liked = st.pool.filter(t => rating(t.id) >= 2);
  $("liked").innerHTML = liked.map(t => `<div class="row">${thumb(t)}<div><b>${esc(t.title)}</b><small>${esc(t.artist)}${t.cat ? " · " + esc(t.cat) : ""}</small><br><span class="why">${LABEL[rating(t.id)]}</span></div><div class="act"><button data-go="${esc(t.id)}">▶</button></div></div>`).join("") || `<p class="empty">Ancora vuoto: i brani votati 👍 o ❤️ arrivano qui.</p>`;
  const cart = st.pool.filter(t => rating(t.id) === 3);
  $("cart").innerHTML = cart.length ? cart.map(t => `<div class="row">${thumb(t)}<div><b>${esc(t.artist)} – ${esc(t.title)}</b><small>${esc(t.label)} · ${esc(t.cat)} · ${esc(t.format)}</small><br><span class="why">${esc(t.price)}</span></div><div class="act"><a href="${esc(t.shop || t.discogs.replace("/release/","/sell/release/"))}" target="_blank" rel="noopener">Compra</a><button data-un="${esc(t.id)}" aria-label="Togli dal carrello">✕</button></div></div>`).join("") : `<p class="empty">Vuoto: premi ❤️ Da comprare mentre ascolti.</p>`;
  $("bL").hidden = !liked.length; $("bL").textContent = liked.length;
  $("bC").hidden = !cart.length; $("bC").textContent = cart.length;
}

/* ---------- rating ---------- */
function rate(v){
  const t = cur(); if (!t) return;
  if (rating(t.id) === v) delete st.ratings[t.id]; else st.ratings[t.id] = {v, at:new Date().toISOString()};
  st.played[t.id] = 1; save(); renderPlayer(); renderLists();
  const r = rating(t.id);
  if (r === 3) toast("Nel Carrello: il flusso porta avanti brani simili");
  else if (r === 2) toast("Tra i Piaciuti: il flusso porta avanti brani simili");
  else if (r === 0) { toast("Scartato: passo al prossimo"); next(true); }
}

/* ---------- data out / in ---------- */
function exportData(){
  return {app:"DEEPDIG", exported:new Date().toISOString(), source:st.source,
    ratings: st.pool.filter(t => rating(t.id) !== undefined).map(t => ({id:t.id, track:`${t.artist} – ${t.title}`, version:t.version, cat:t.cat, rating:rating(t.id), at:st.ratings[t.id].at})),
    notPlayable: Object.keys(st.broken)};
}
function showText(msg, txt){ $("dlgMsg").textContent = msg; $("dlgTxt").value = txt; $("dlg").showModal(); }
function download(name, text, type){
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], {type})); a.download = name;
  document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}
$("copyVotes").addEventListener("click", () => {
  const d = exportData();
  const lines = d.ratings.map(r => `${r.track} [${r.cat}]: ${r.rating} ${LABEL[r.rating]}`);
  showText("Incolla questo testo nel thread con Claude:", `DEEPDIG voti (${d.ratings.length})\n${lines.join("\n")}\n\n${JSON.stringify(d)}`);
});
$("exportJson").addEventListener("click", () => download("deepdig-voti.json", JSON.stringify(exportData(), null, 1), "application/json"));
$("exportCsv").addEventListener("click", () => {
  const q = v => `"${String(v ?? "").replace(/"/g,'""')}"`;
  const rows = [["Artista","Titolo","Versione","Label","Catalogo","Formato","Prezzo","Negozio","Link"]]
    .concat(st.pool.filter(t => rating(t.id) === 3).map(t => [t.artist,t.title,t.version,t.label,t.cat,t.format,t.price,t.shopName || "Discogs Marketplace",t.shop || t.discogs.replace("/release/","/sell/release/")]));
  download("deepdig-carrello.csv", rows.map(r => r.map(q).join(",")).join("\n"), "text/csv");
});
$("imp").addEventListener("change", async e => {
  const f = e.target.files[0]; if (!f) return;
  try { const d = JSON.parse(await f.text()); (d.ratings || []).forEach(r => { if (r.id && r.rating !== null && r.rating !== undefined) st.ratings[r.id] = {v:r.rating, at:r.at || new Date().toISOString()}; }); save(); renderPlayer(); renderLists(); toast("Voti importati"); }
  catch(err) { toast("File non valido"); }
  e.target.value = "";
});
$("dlgClose").addEventListener("click", () => $("dlg").close());
$("dlgCopy").addEventListener("click", async () => { try { await navigator.clipboard.writeText($("dlgTxt").value); toast("Copiato"); } catch(e) { $("dlgTxt").select(); toast("Seleziona e copia a mano"); } });

/* ---------- events ---------- */
$("pp").addEventListener("click", () => { if (!ready) return toast("Player in caricamento…"); toggle(); });
$("mPP").addEventListener("click", toggle);
$("next").addEventListener("click", () => next(true)); $("mNext").addEventListener("click", () => next(true));
$("prev").addEventListener("click", prev);
$("back").addEventListener("click", () => rel(-15)); $("fwd").addEventListener("click", () => rel(15));
$("rate").addEventListener("click", e => { const b = e.target.closest("button"); if (b) rate(+b.dataset.v); });
$("tIntro").addEventListener("click", () => { st.intro = !st.intro; save(); renderPlayer(); toast(st.intro ? `Salta intro: i brani partono da ${fmt(st.introSec)}` : "Salta intro disattivato"); });
$("introSec").addEventListener("click", e => { e.stopPropagation(); const o = [30,45,60,90]; st.introSec = o[(o.indexOf(st.introSec) + 1) % o.length]; st.intro = true; save(); renderPlayer(); toast(`Intro: salto a ${fmt(st.introSec)}`); });
$("tAuto").addEventListener("click", () => { st.auto = !st.auto; save(); renderPlayer(); });
$("tDrop").addEventListener("click", () => { st.drop = !st.drop; save(); renderPlayer(); toast(st.drop ? "Anteprima drop: 60 s dal cuore del brano, poi il successivo" : "Ascolto completo"); });
$("reload").addEventListener("click", async () => { await loadQueue(true); renderLists(); });
document.querySelector(".tabs").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  document.querySelectorAll(".tabs button").forEach(x => x.removeAttribute("aria-current")); b.setAttribute("aria-current","page");
  document.querySelectorAll(".view").forEach(v => v.classList.toggle("on", v.id === b.dataset.v));
  renderMini(); renderLists(); window.scrollTo(0,0);
});
document.addEventListener("click", e => {
  const g = e.target.closest("[data-go]"); if (g) { goId(g.dataset.go, true); document.querySelector('.tabs button[data-v="vPlayer"]').click(); }
  const qb = e.target.closest("[data-qr]");
  if (qb) { const id = qb.dataset.qr, v = +qb.dataset.v; if (rating(id) === v) delete st.ratings[id]; else st.ratings[id] = {v, at:new Date().toISOString()}; st.played[id] = 1; save(); renderLists(); renderPlayer(); return; }
  const u = e.target.closest("[data-un]"); if (u) { st.ratings[u.dataset.un] = {v:2, at:new Date().toISOString()}; save(); renderLists(); renderPlayer(); toast("Tolto dal carrello, resta tra i Piaciuti"); }
});
document.addEventListener("keydown", e => {
  if (e.target.closest("input,textarea,dialog")) return;
  if (e.key === " ") { e.preventDefault(); toggle(); }
  else if (e.key === "ArrowRight" && e.shiftKey) next(true);
  else if (e.key === "ArrowLeft" && e.shiftKey) prev();
  else if (e.key === "ArrowRight") rel(15);
  else if (e.key === "ArrowLeft") rel(-15);
  else if (e.key.toLowerCase() === "i") $("tIntro").click();
  else if (["1","2","3","4"].includes(e.key)) rate([3,2,1,0][+e.key - 1]);
});

/* ---------- start ---------- */
(async () => {
  if (!st.pool.length) await loadQueue(false); else { buildNB(); loadQueue(false).then(renderLists); }
  if (!byId(st.cur)) st.cur = upcoming()[0]?.id || st.pool[0]?.id;
  renderPlayer(); renderLists(); setPlayIcons();
  if (ready) cue(false);
})();
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
}
