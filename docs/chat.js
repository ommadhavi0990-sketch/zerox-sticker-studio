/* Sticker chat studio: snowfall page, AI edits, account switching */
(() => {
const MODEL = "claude-sonnet-5-6";
const $ = id => document.getElementById(id);
document.head.insertAdjacentHTML("beforeend", `<style>
#cs{position:fixed;inset:0;z-index:40;display:none;flex-direction:column;background:radial-gradient(120% 80% at 50% 0,#172647,#060a16 70%);color:#eef3ff;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
.modal-bg{z-index:60!important}#csSnow{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
#cs>*:not(canvas){position:relative;width:min(680px,100%);margin:0 auto;box-sizing:border-box;padding:8px 12px}
#cs button,#cs select{background:#ffffff14;color:inherit;border:1px solid #ffffff2b;border-radius:12px;min-height:42px;padding:0 12px}
#cs option{color:#000}.csRow{display:flex;gap:8px;align-items:center}#csAcc{flex:1;min-width:0}
#csTop video{height:110px;display:block;margin:auto}#csLog{flex:1;overflow-y:auto}
.csMsg{margin:6px 0;padding:10px 12px;border-radius:14px;background:#ffffff14;white-space:pre-wrap;width:fit-content;max-width:88%}
.csMsg.me{margin-left:auto;background:#3b6ef5}.csMsg video,.csMsg img{max-width:240px;width:100%;display:block}
#csName,#csKey{display:block;width:100%;margin:4px 0;padding:9px;font-size:16px}
#csText{flex:1;min-width:0;border-radius:12px;border:1px solid #ffffff2b;background:#0009;color:#fff;padding:11px;font-size:16px}
</style>`);
document.body.insertAdjacentHTML("beforeend", `<div id="cs"><canvas id="csSnow"></canvas>
<div class="csRow"><button id="csBack">Back</button><select id="csAcc" aria-label="Account"></select><button id="csAdd">Add account</button><button id="csManual">Manual edit</button></div>
<div id="csTop"></div><div id="csLog"></div><div id="csPics"></div>
<div class="csRow"><button id="csPlus" aria-label="Upload image">+</button><input id="csFile" type="file" accept="image/*" multiple hidden>
<input id="csText" placeholder="Kya change karna hai?"><button id="csMic">Voice</button><button id="csSend">Send</button></div></div>`);

let history = [], pics = [], busy = false, snow = 0;
const accounts = () => { try { return JSON.parse(localStorage.getItem("zss_ai") || "[]"); } catch { return []; } };
const current = () => +localStorage.getItem("zss_ai_i") || 0;
function drawAccounts() {
  const s = $("csAcc"), a = accounts();
  s.innerHTML = a.length ? "" : "<option>No account yet</option>";
  a.forEach((x, i) => s.add(new Option(x.name, i)));
  if (a.length) s.value = Math.min(current(), a.length - 1);
}
function addAccount() {
  if ($("csNew")) return $("csNew").remove();
  $("csLog").insertAdjacentHTML("beforeend", `<div id="csNew" class="csMsg"><input id="csName" placeholder="Account ka naam"> <input id="csKey" type="password" placeholder="API key (sk-ant-...)"> <button id="csSave">Save account</button></div>`);
  $("csSave").onclick = () => {
    const name = $("csName").value.trim(), key = $("csKey").value.trim();
    if (!name || !key) return;
    const a = accounts(); a.push({ name, key });
    localStorage.setItem("zss_ai", JSON.stringify(a)); localStorage.setItem("zss_ai_i", a.length - 1);
    drawAccounts(); $("csNew").remove(); say(name + " add ho gaya.");
  };
  $("csLog").scrollTop = 1e9;
}
function say(text, me) {
  const d = document.createElement("div"); d.className = "csMsg" + (me ? " me" : ""); d.textContent = text;
  $("csLog").append(d); $("csLog").scrollTop = 1e9; return d;
}
function startSnow() {
  cancelAnimationFrame(snow);
  const c = $("csSnow"), x = c.getContext("2d");
  c.width = innerWidth; c.height = innerHeight;
  const f = Array.from({ length: 110 }, () => ({ x: Math.random() * c.width, y: Math.random() * c.height, r: Math.random() * 2.4 + .6 }));
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  (function draw() {
    x.clearRect(0, 0, c.width, c.height);
    for (const p of f) {
      p.y = (p.y + p.r * .35) % c.height; p.x += Math.sin(p.y / 45) * .3;
      x.globalAlpha = p.r / 3.2; x.fillStyle = "#fff"; x.beginPath(); x.arc(p.x, p.y, p.r, 0, 7); x.fill();
    }
    if (!still) snow = requestAnimationFrame(draw);
  })();
}
window.openChat = id => {
  selectSticker(id, false); clearLogo(); history = []; pics = [];
  $("csLog").innerHTML = ""; $("csPics").textContent = "";
  $("csTop").innerHTML = `<video src="${selected.preview}" autoplay loop muted playsinline></video><div style="text-align:center">${escapeHtml(selected.name)}</div>`;
  $("cs").style.display = "flex"; drawAccounts(); startSnow();
  say("Batao kya change karna hai: name, username, ya + se logo bhejo.");
};
const close = () => { $("cs").style.display = "none"; cancelAnimationFrame(snow); };

function shrink(file) {
  return createImageBitmap(file).then(img => {
    const k = Math.min(1, 768 / Math.max(img.width, img.height)), c = document.createElement("canvas");
    c.width = img.width * k; c.height = img.height * k; c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
    return c.toDataURL("image/jpeg", .85).split(",")[1];
  });
}
async function logoColor(file) {
  const img = await createImageBitmap(file), c = document.createElement("canvas"); c.width = c.height = 48;
  const x = c.getContext("2d"); x.drawImage(img, 0, 0, 48, 48);
  const d = x.getImageData(0, 0, 48, 48).data, bins = {};
  for (let i = 0; i < d.length; i += 4) {
    const [r, g, b, a] = d.slice(i, i + 4), max = Math.max(r, g, b), sat = max - Math.min(r, g, b);
    if (a < 200 || sat < 60) continue;
    const key = [r, g, b].map(v => v >> 5).join();
    const o = bins[key] ||= { w: 0, r: 0, g: 0, b: 0, n: 0 };
    o.w += sat; o.n++; o.r += r; o.g += g; o.b += b;
  }
  const top = Object.values(bins).sort((p, q) => q.w - p.w)[0];
  return top ? "#" + [top.r, top.g, top.b].map(v => Math.round(v / top.n).toString(16).padStart(2, "0")).join("") : "";
}
async function ask(messages) {
  const a = accounts(); if (!a.length) throw new Error("Pehle 'Add account' se API key jodo.");
  const fields = [...document.querySelectorAll("#fieldsContainer input")].map(i => ({ key: i.dataset.key, value: i.value }));
  const system = `You edit an animated Telegram sticker template. Current fields: ${JSON.stringify(fields)}.
Reply with JSON only: {"reply":"short Hinglish answer","params":{field key: new value},"use_logo":true if the latest attached image should become the logo,"color":"#rrggbb" only if the user asks for a colour,"generate":true if a new sticker should be rendered}.
You can change only these fields, the logo and the theme colour. Say so if asked for anything else.`;
  let error;
  for (let n = 0; n < a.length; n++) {
    const i = (current() + n) % a.length;
    const res = await fetch("https://api.anthropic.com/v1/messages", { method: "POST",
      headers: { "content-type": "application/json", "x-api-key": a[i].key, "anthropic-version": "2023-06-01", "anthropic-dangerous-direct-browser-access": "true" },
      body: JSON.stringify({ model: MODEL, max_tokens: 2000, system, messages }) });
    const data = await res.json();
    if (res.ok) {
      localStorage.setItem("zss_ai_i", i); drawAccounts();
      return data.content.map(b => b.text || "").join("");
    }
    error = data.error?.message || res.status;
    if (![401, 402, 429, 529].includes(res.status) && !/credit|limit/i.test(error)) break;
    say(`${a[i].name} nahi chala (${error}).`);
  }
  throw new Error(error);
}
async function send() {
  const text = $("csText").value.trim();
  if (busy || (!text && !pics.length)) return;
  busy = true; $("csSend").disabled = true;
  const files = pics; pics = []; $("csText").value = ""; $("csPics").textContent = "";
  say(text || `${files.length} image`, true);
  try {
    const content = [];
    for (const f of files) content.push({ type: "image", source: { type: "base64", media_type: "image/jpeg", data: await shrink(f) } });
    content.push({ type: "text", text: text || "Is logo ko lagao." });
    const messages = [...history, { role: "user", content }];
    const raw = await ask(messages);
    const out = JSON.parse(raw.slice(raw.indexOf("{"), raw.lastIndexOf("}") + 1));
    history = [...messages, { role: "assistant", content: raw }];
    say(out.reply || "Theek hai.");
    document.querySelectorAll("#fieldsContainer input").forEach(i => { if (out.params?.[i.dataset.key] != null) i.value = out.params[i.dataset.key]; });
    if (out.use_logo && files.length) {
      rawImageFile = files.at(-1); await processLogoClient();
      window.themeColor = await logoColor(rawImageFile);
    }
    if (/^#[0-9a-f]{6}$/i.test(out.color || "")) window.themeColor = out.color;
    if (out.generate) {
      const wait = say("Sticker ban raha hai...");
      await startGenerate();
      if ($("resultBox").style.display === "none") wait.textContent = "Nahi bana. GitHub connect karke dobara bhejo, ya Manual edit mein logs dekho.";
      else {
        wait.textContent = "Sticker ready";
        const v = document.createElement("video"); Object.assign(v, { src: $("resultVideo").src, autoplay: true, loop: true, muted: true, playsInline: true });
        const b = document.createElement("button"); b.textContent = "Download .webm"; b.onclick = () => $("downloadBtn").click();
        wait.append(v, b); $("csLog").scrollTop = 1e9;
      }
    }
  } catch (e) { say("Error: " + e.message); }
  busy = false; $("csSend").disabled = false;
}
$("csBack").onclick = close;
$("csManual").onclick = () => { close(); $("editorSection").scrollIntoView(); };
$("csAdd").onclick = addAccount;
$("csAcc").onchange = e => localStorage.setItem("zss_ai_i", e.target.value);
$("csPlus").onclick = () => $("csFile").click();
$("csFile").onchange = e => { pics = [...e.target.files].slice(0, 4); $("csPics").textContent = pics.map(f => f.name).join(", "); e.target.value = ""; };
$("csSend").onclick = send;
$("csText").onkeydown = e => { if (e.key === "Enter") send(); };
$("csMic").onclick = () => {
  const R = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!R) return say("Is browser mein voice nahi chalti. Chrome mein kholo.");
  const r = new R(); r.lang = "hi-IN";
  r.onstart = () => $("csMic").textContent = "Sun raha hoon";
  r.onend = () => $("csMic").textContent = "Voice";
  r.onresult = e => $("csText").value += e.results[0][0].transcript;
  r.onerror = e => say("Mic error: " + e.error);
  r.start();
};
})();
