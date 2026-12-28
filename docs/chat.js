/* Chat builder: send logo + name + username, get the sticker back. No AI, no API key. */
(() => {
const $ = id => document.getElementById(id);
const ico = d => `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
localStorage.removeItem("zss_ai"); localStorage.removeItem("zss_ai_i");
document.head.insertAdjacentHTML("beforeend", `<style>
#cs{position:fixed;inset:0;height:100dvh;z-index:40;display:none;flex-direction:column;color:#f2f5ff;background:radial-gradient(90% 55% at 15% 0,#2b3f8f,transparent),radial-gradient(80% 50% at 100% 100%,#5a2a86,transparent),#070a18;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
.modal-bg{z-index:60!important}#csSnow{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
#cs>*:not(canvas){position:relative;width:min(640px,100% - 20px);margin:5px auto;box-sizing:border-box}
.glass{background:#ffffff12;border:1px solid #ffffff26;box-shadow:inset 0 1px #ffffff26,0 10px 34px #0006;backdrop-filter:blur(20px) saturate(160%);-webkit-backdrop-filter:blur(20px) saturate(160%)}
#cs button{display:grid;place-items:center;flex:none;min-width:44px;height:44px;border:0;border-radius:50%;background:none;color:inherit;cursor:pointer}
#cs button:focus-visible{outline:2px solid #9db4ff}#cs button:disabled{opacity:.4}
#csHead{display:flex;align-items:center;gap:8px;padding:6px;border-radius:30px}#csName{flex:1;min-width:0;font-weight:600}
#cs #csManual{font-size:13px;border-radius:22px;padding:0 14px;background:#ffffff14}
#csLog{flex:1;overflow-y:auto}
.csMsg{margin:8px 0;padding:11px 14px;border-radius:20px 20px 20px 6px;width:fit-content;max-width:86%;white-space:pre-wrap;line-height:1.45}
.csMsg.me{margin-left:auto;border-radius:20px 20px 6px 20px;background:linear-gradient(135deg,#4f7cff,#8a5cf6)}
.csMsg img,.csMsg video{display:block;width:240px;max-width:100%;border-radius:12px;margin:4px 0}
#csBox{border-radius:28px;padding:6px}
#csPic{display:none;align-items:center;gap:10px;padding:4px 4px 8px}#csPic img{width:64px;height:64px;object-fit:cover;border-radius:14px}
.csRow{display:flex;align-items:flex-end;gap:2px}
#csText{flex:1;min-width:0;resize:none;border:0;outline:0;background:none;color:inherit;font:16px/1.4 inherit;font-family:inherit;padding:11px 4px;max-height:110px}
#csText::placeholder{color:#c3cbe8a0}#cs #csSend{background:linear-gradient(135deg,#4f7cff,#8a5cf6)}
</style>`);
document.body.insertAdjacentHTML("beforeend", `<div id="cs"><canvas id="csSnow"></canvas>
<div id="csHead" class="glass"><button id="csBack" aria-label="Back">${ico('<path d="M15 5l-7 7 7 7"/>')}</button><div id="csName"></div><button id="csManual">Manual edit</button></div>
<div id="csLog"></div>
<div id="csBox" class="glass"><div id="csPic"><img alt="Selected logo"><span>Logo ready</span><button id="csDrop" aria-label="Remove image">${ico('<path d="M6 6l12 12M18 6L6 18"/>')}</button></div>
<div class="csRow"><button id="csPlus" aria-label="Upload logo">${ico('<path d="M12 5v14M5 12h14"/>')}</button><input id="csFile" type="file" accept="image/*" hidden>
<textarea id="csText" rows="1" placeholder="Naam aur @username likho"></textarea>
<button id="csMic" aria-label="Voice typing">${ico('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0014 0M12 18v3"/>')}</button>
<button id="csSend" aria-label="Send">${ico('<path d="M12 19V5M6 11l6-6 6 6"/>')}</button></div></div></div>`);

/* Main colour of the logo; startGenerate() in index.html uses this */
window.logoColor = async file => {
  const img = await createImageBitmap(file), c = document.createElement("canvas"); c.width = c.height = 48;
  const x = c.getContext("2d"); x.drawImage(img, 0, 0, 48, 48);
  const d = x.getImageData(0, 0, 48, 48).data, bins = {};
  for (let i = 0; i < d.length; i += 4) {
    const [r, g, b, al] = d.slice(i, i + 4), sat = Math.max(r, g, b) - Math.min(r, g, b);
    if (al < 200 || sat < 60) continue;
    const o = bins[[r, g, b].map(v => v >> 5).join()] ||= { w: 0, r: 0, g: 0, b: 0, n: 0 };
    o.w += sat; o.n++; o.r += r; o.g += g; o.b += b;
  }
  const top = Object.values(bins).sort((p, q) => q.w - p.w)[0];
  return top ? "#" + [top.r, top.g, top.b].map(v => Math.round(v / top.n).toString(16).padStart(2, "0")).join("") : "";
};
let pic = null, busy = false, live = null;
function say(text, me, img) {
  const d = document.createElement("div"); d.className = "csMsg" + (me ? " me" : " glass");
  if (img) d.append(Object.assign(document.createElement("img"), { src: img }));
  d.append(document.createTextNode(text)); $("csLog").append(d); $("csLog").scrollTop = 1e9; return d;
}
function startSnow(c) {
  cancelAnimationFrame(c.frame);
  const x = c.getContext("2d");
  c.width = innerWidth; c.height = innerHeight;
  const f = Array.from({ length: 100 }, () => ({ x: Math.random() * c.width, y: Math.random() * c.height, r: Math.random() * 2.2 + .6 }));
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let last = 0;
  (function draw(now = 0) {
    if (!still) c.frame = requestAnimationFrame(draw);
    const open = document.getElementById("cs").style.display === "flex";
    if (document.hidden || (open && c.id !== "csSnow") || (now && now - last < 32)) return;
    const step = last ? Math.min((now - last) / 16.7, 3) : 1; last = now;
    x.clearRect(0, 0, c.width, c.height); x.fillStyle = "#fff";
    for (const p of f) {
      p.y = (p.y + p.r * .35 * step) % c.height; p.x += Math.sin(p.y / 45) * .3;
      x.globalAlpha = p.r / 3.2; x.beginPath(); x.arc(p.x, p.y, p.r, 0, 7); x.fill();
    }
  })();
}

/* Read "name / @username" from free text or "name: X" lines into this sticker's fields */
function fill(text) {
  const inputs = Object.fromEntries([...document.querySelectorAll("#fieldsContainer input")].map(i => [i.dataset.key, i]));
  const got = {};
  const rest = [];
  for (const line of text.split(/[\n,]+/)) {
    const m = line.match(/^\s*(name|naam|username|user ?name|user|dm|heading|title)\s*[:=\-]\s*(.+)$/i);
    if (m) got[/^(name|naam)$/i.test(m[1]) ? "name" : /^(heading|title)$/i.test(m[1]) ? "head" : "user"] = m[2].trim();
    else rest.push(line);
  }
  let free = rest.join(" ");
  const at = free.match(/@\w+/);
  if (at) { got.user ||= at[0]; free = free.replace(at[0], " "); }
  free = free.replace(/\b(username|user name|dm|name|naam)\b\s*[:=\-]?/gi, " ").replace(/\s+/g, " ").trim();
  if (free) got.name ||= free;
  if (got.user && !got.user.startsWith("@") && !got.user.includes(" ")) got.user = "@" + got.user;

  const done = [], miss = [];
  const set = (k, v) => { inputs[k].value = v; };
  if (got.name) {
    const w = got.name.split(" ");
    if (inputs.name) set("name", got.name);
    else if (inputs.name1) { set("name1", w[0]); if (inputs.name2) set("name2", w.slice(1).join(" ")); }
    else if (inputs.first) { set("first", w[0]); if (inputs.middle) set("middle", w.length > 2 ? w.slice(1, -1).join(" ") : ""); if (inputs.last) set("last", w.length > 1 ? w.at(-1) : ""); }
    else if (inputs.title) set("title", got.name);
    else if (inputs.pay_line2) set("pay_line2", "THANK YOU  •  " + got.name);
    else miss.push("naam");
    if (!miss.includes("naam")) done.push("Naam: " + got.name);
  }
  if (got.user) {
    const fields = selected.fields || [];
    const f = fields.find(f => /^dm/.test(f.key)) || fields.find(f => String(f.default).includes("@") || /handle|user|\bdm\b/i.test(f.label));
    if (f) { set(f.key, f.key === "line2" ? "DM  " + got.user : got.user); done.push("Username: " + got.user); }
    else if (inputs.pay_line2) { set("pay_line2", "THANK YOU  •  " + (got.name ? got.name + "  " : "") + got.user); done.push("Username: " + got.user); }
    else miss.push("username");
  }
  const head = inputs.pay_title ? "pay_title" : "title";
  if (got.head) inputs[head] ? (set(head, got.head), done.push("Heading: " + got.head)) : miss.push("heading");
  return { done, miss };
}

function setPic(file) {
  pic = file;
  $("csPic").style.display = file ? "flex" : "none";
  if (file) $("csPic").querySelector("img").src = URL.createObjectURL(file);
}
async function send() {
  const text = $("csText").value.trim(), file = pic;
  if (busy || (!text && !file)) return;
  if (!file && /bana(o| ?do| ?kar| ?de)|naya|new sticker|animation|add kar/i.test(text)) {
    say(text, true); $("csText").value = "";
    const d = say("Ye kaam form se nahi hoga, iske liye AI chahiye. Neeche button dabao, prompt copy karke kisi bhi AI ko bhej do.\n"), b = document.createElement("button");
    b.textContent = "AI Edit Link kholo"; b.style.cssText = "width:auto;padding:0 14px;background:#ffffff22;border-radius:22px";
    b.onclick = () => openAI(text); d.append(b); return;
  }
  if (!file && tryTheme(text)) { $("csText").value = ""; return; }
  if (!selected.fields.length) return say("Is sticker ka design fixed hai, naam ya logo nahi badal sakta. Koi doosra sticker chuno.");
  busy = true; $("csSend").disabled = true;
  $("csText").value = ""; setPic(null);
  say(text, true, file && URL.createObjectURL(file));
  try {
    const { done, miss } = fill(text);
    if (file) { rawImageFile = file; await processLogoClient(); done.push("Logo aur uska colour"); }
    if (miss.length) say(`Is sticker mein ${miss.join(", ")} ki jagah nahi hai.`);
    if (!done.length) return;
    const wait = say(done.join("\n") + "\n\nSticker ban raha hai...");
    window.userColor = "";
    live = wait;
    await startGenerate();
    live = null;
    if ($("resultBox").style.display === "none") wait.textContent = "Abhi sticker nahi mila. " + ($("systemLogsPre")?.textContent.match(/ERROR: [^\n]*(?=\n?$)/)?.[0] || "Manual edit mein status aur logs dekho.");
    else {
      wait.textContent = "Ye lo, sticker ready hai.";
      wait.append(Object.assign(document.createElement("video"), { src: $("resultVideo").src, autoplay: true, loop: true, muted: true, playsInline: true }));
      const b = document.createElement("button"); b.textContent = "Download .webm"; b.onclick = () => $("downloadBtn").click(); wait.append(b);
    }
    $("csLog").scrollTop = 1e9;
  } catch (e) { say("Error: " + e.message); }
  finally { live = null; busy = false; $("csSend").disabled = false; }
}

const close = () => { $("cs").style.display = "none"; cancelAnimationFrame($("csSnow").frame); if (rec) rec.abort(); setupVideoObserver(); };
window.openChat = id => {
  $("cs").style.display = "flex"; startSnow($("csSnow"));
  videoObserver?.disconnect(); document.querySelectorAll("#gallery video, #selectedVideo").forEach(v => v.pause());
  if (busy) return;
  selectSticker(id, false); clearLogo(); setPic(null); window.userColor = "";
  $("csLog").innerHTML = ""; $("csText").value = ""; $("csName").textContent = selected.name;
  const d = say(""); d.append(Object.assign(document.createElement("video"), { src: selected.preview, autoplay: true, loop: true, muted: true, playsInline: true }),
    document.createTextNode(selected.fields.length ? "Logo + se lagao, phir naam aur @username likh ke bhejo.\nJaise: ZEROX STORE @zerox\nLook badalne ke liye: gold theme, ice ui" : "Is sticker ka design fixed hai, isme naam ya logo nahi badalta. Manual edit se ise ban sakte ho."));
};
$("csBack").onclick = close;
$("csManual").onclick = () => { close(); $("editorSection").scrollIntoView(); };
$("csPlus").onclick = () => $("csFile").click();
$("csFile").onchange = e => { setPic(e.target.files[0] || null); e.target.value = ""; };
$("csDrop").onclick = () => setPic(null);
$("csSend").onclick = send;
$("csText").onkeydown = e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } };
let rec = null;
$("csMic").onclick = () => {
  if (rec) return rec.stop();
  const R = window.SpeechRecognition || window.webkitSpeechRecognition;
  const help = "Keyboard wala mic daba ke bolo, wo har jagah chalta hai.";
  const tg = window.Telegram?.WebApp;
  const fail = msg => {
    const d = say(msg + " " + help);
    if (!tg?.initData) return;
    const b = document.createElement("button"); b.textContent = "Chrome mein kholo";
    b.style.cssText = "width:auto;padding:0 14px;background:#ffffff22;border-radius:22px";
    b.onclick = () => tg.openLink(location.origin + location.pathname, { try_browser: "chrome" }); d.append(b);
  };
  if (!R) return fail("Yahan voice button nahi chalta.");
  const mic = $("csMic"), box = $("csText"), before = box.value.trim();
  const r = rec = new R(); r.lang = "en-IN"; r.continuous = true; r.interimResults = true;
  r.onresult = e => {
    const said = Array.from(e.results, x => x[0].transcript.trim()).join(" ")
      .replace(/\b(at the rate( of)?|at rate)\s*/gi, "@");
    box.value = (before + " " + said).trim();
  };
  r.onerror = e => {
    if (e.error === "aborted") return;
    if (e.error === "no-speech") say("Awaaz sunai nahi di, dobara try karo.");
    else fail(e.error === "not-allowed" ? "Mic ki permission band hai." : e.error === "network" ? "Voice ko internet chahiye, net check karo." : "Voice yahan nahi chal payi.");
  };
  r.onend = () => { rec = null; mic.style.background = ""; };
  try { r.start(); mic.style.background = "#e5484d"; } catch { rec = null; fail("Mic chalu nahi hua."); }
};

/* UI themes: picked from words in the message, saved on this device */
const THEMES = {
  ice:    ["#061222", "#0c2038", "#38bdf8", "#bae6fd", /ice|baraf|barf|icy|snow|frost|glass|premium|classy|tagda/i],
  gold:   ["#0f0c05", "#201a0b", "#c79a2b", "#fde68a", /gold|royal|luxury|sona/i],
  neon:   ["#0a0614", "#190f2e", "#d946ef", "#f5d0fe", /neon|purple|gaming|pink/i],
  red:    ["#130608", "#260d11", "#e5484d", "#fecaca", /red|laal|fire/i],
  black:  ["#000000", "#101012", "#52525b", "#e4e4e7", /black|kala|simple|minimal/i],
};
const style = document.head.appendChild(document.createElement("style"));
function theme(name) {
  const [bg, surface, accent, soft] = THEMES[name] || THEMES.ice;
  style.textContent = `body:not(.theme-light){--bg:${bg};--bg-grad:radial-gradient(120% 60% at 50% 0,${accent}40,${bg} 65%);--surface:${surface}cc;--surface-2:${surface};--border:${soft}30;--accent:${accent};--accent-hover:${accent};--accent-soft:${accent}26;--accent-text:${soft};--input-bg:${bg};--stage-a:${surface};--stage-b:${bg}}
body:not(.theme-light) :is(.card,.editor,header){backdrop-filter:blur(6px);border-radius:20px;box-shadow:inset 0 1px #ffffff1f,0 10px 28px #0006}
#cs{background:radial-gradient(90% 55% at 15% 0,${accent}66,transparent),${bg}}
.csMsg.me,#cs #csSend{background:${accent};color:#fff;text-shadow:0 1px 2px #0008}`;
  localStorage.setItem("zss_look", name);
}
theme(localStorage.getItem("zss_look") || "ice");
window.tryTheme = text => {
  if (!/\b(ui|theme|look|design)\b/i.test(text)) return false;
  const name = Object.keys(THEMES).find(k => THEMES[k][4].test(text));
  if (name) { theme(name); say(`Look badal diya: ${name}. Ye sirf tumhare is phone par hai.`); }
  else say("Ye looks hain: ice, gold, neon, red, black. Jaise likho: gold theme");
  return true;
};

/* show live render status inside the chat bubble */
const siteStatus = window.setStatus;
window.setStatus = (icon, title, sub, pct, url) => {
  siteStatus(icon, title, sub, pct, url);
  if (live) live.textContent = `${title} ${pct}%`;
};

const air = document.body.appendChild(document.createElement("canvas"));
air.style.cssText = "position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:30;opacity:.45";
startSnow(air);
})();
