/* 3-line menu + "AI Edit Link": copies a ready prompt (with the repo guide link) for any AI. No keys inside. */
(() => {
const REPO = "https://github.com/" + DEFAULT_REPO;
const GUIDE = `${REPO}/blob/main/AI_EDIT.md`;
const prompt = want => `Tum meri ZEROX Sticker Studio website aur uske stickers edit karoge.
Pehle ye instructions poori padho: ${GUIDE}
Repo: ${REPO}
${want ? "Mujhe ye chahiye: " + want : "Sabse pehle mujhse poochho: naya sticker banana hai, purana edit karna hai, ya website badalni hai?"}
Koi purana feature ya sticker meri permission ke bina delete mat karna. Agar tum link nahi khol sakte ya repo mein push nahi kar sakte, to saaf batao.`;
document.body.insertAdjacentHTML("beforeend", `<div class="modal-bg" id="aiModal" style="z-index:70"><div class="modal">
<h3 style="margin:0 0 8px">AI Edit Link</h3>
<p class="note">Prompt copy karo aur kisi bhi AI ko bhejo. Link prompt ke andar hi hai.</p>
<textarea id="aiWant" rows="3" placeholder="Kya chahiye? (khali chhodo to AI khud poochhega)" style="width:100%;padding:10px;border-radius:10px;border:1px solid var(--border);background:var(--input-bg);color:var(--text);font:16px inherit"></textarea>
<div class="modal-actions" style="flex-wrap:wrap"><button class="btn" id="aiClose">Close</button><button class="btn" id="aiLink">Sirf link copy</button><button class="btn" id="aiCopy" style="background:var(--accent);color:#fff">Prompt copy karo</button></div></div></div>`);
const $ = id => document.getElementById(id);
window.openAI = (want = "") => { $("aiWant").value = want; $("aiCopy").textContent = "Prompt copy karo"; $("aiModal").classList.add("show"); };
async function copy(text, btn) {
  try { await navigator.clipboard.writeText(text); btn.textContent = "Copy ho gaya"; }
  catch { $("aiWant").value = text; $("aiWant").select(); btn.textContent = document.execCommand("copy") ? "Copy ho gaya" : "Upar se copy karo"; }
}
$("aiClose").onclick = () => $("aiModal").classList.remove("show");
$("aiCopy").onclick = () => copy(prompt($("aiWant").value.trim()), $("aiCopy"));
$("aiLink").onclick = () => copy(GUIDE, $("aiLink"));

const menu = document.createElement("button");
menu.className = "pill"; menu.type = "button"; menu.id = "menuBtn"; menu.setAttribute("aria-label", "Menu");
menu.textContent = "☰";
document.querySelector(".header-actions").append(menu);
menu.onclick = () => openAI();
const inEditor = document.createElement("button");
inEditor.className = "btn"; inEditor.type = "button"; inEditor.style.cssText = "width:100%;margin-top:8px";
inEditor.textContent = "AI Edit Link (naya design / premium UI)";
inEditor.onclick = () => openAI(`Sticker "${selected.name}" (id: ${selected.id}) mein badlav. Mujhse poochho kya badalna hai.`);
$("generateBtn").after(inEditor);
/* menu list */
const list = document.createElement("div");
list.className = "modal-bg"; list.style.zIndex = 65;
list.innerHTML = `<div class="modal" style="display:grid;gap:8px"><button class="btn" data-go="ai">AI Edit Link</button><button class="btn" data-go="gh">Connect GitHub</button><button class="btn" data-go="x">Close</button></div>`;
document.body.append(list);
menu.onclick = () => list.classList.add("show");
list.onclick = e => {
  const go = e.target.dataset.go;
  if (!go && e.target !== list) return;
  list.classList.remove("show");
  if (go === "ai") openAI(); else if (go === "gh") openTokenModal();
};
})();
