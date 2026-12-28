/* 3-line menu + "AI Edit Link": copies a ready prompt (with the repo guide link) for any AI. No keys inside. */
(() => {
const REPO = "https://github.com/" + DEFAULT_REPO;
const GUIDE = `${REPO}/blob/main/AI_EDIT.md`;
const prompt = want => `Tum meri ZEROX Sticker Studio ke sticker designer aur developer ho. Mujhse Hinglish mein baat karo.
Repo: ${REPO}
Pehle ye poori padho: ${GUIDE}
${want ? "Meri request: " + want + "\n" : ""}
Is order mein kaam karo:
1. Sabse pehle sirf ye poochho: "Naya sticker banana hai, ya purana modify karna hai?"
   NAYA: size hamesha flat rectangle 512x148 (flat_ wale stickers jaisa, sources/flat_pack dekho). Size mat poochho aur square ya lamba mat banao. Sirf style, logo, naam, username, text aur colour poochho. Nayi unique id do, purane sticker ko mat chhedo.
   MODIFY: poochho "Kaunsa sticker?" Main naam ya ID bataunga (website par har card ke neeche "Source: ID" likha hai). Neeche ki list se match karo. Ek se zyada match ho ya pakka na ho, to matching naam, ID aur preview dikha kar mujhse confirm karo. Andaza mat lagao. Phir poochho kya badalna hai. Sirf wahi sticker aur wahi cheez badlo, size wahi rakho. Shared engine (flat_pack, pro_engine) mein badlav se doosre stickers na badlein.
STICKER LIST (naam | ID | size):
${catalog.map(x => `- ${x.name} | ${x.id} | ${x.dimensions}`).join("\n")}
2. Jab tak main logo aur details na bhejun, banana shuru mat karo.
3. Sticker banao, mujhe preview (.webm) aur uska source code bhejo. Jo badlav bolun wo karo.
4. Phir poochho: "Maine ye sticker bana diya hai, website mein add karun?"
5. Sirf meri "haan" ke baad source code, catalog entry aur preview repo mein daalo, main par push karo, aur check karo ki website par dikh raha hai. Uske baad mujhe batao kya add hua.
Koi purana sticker ya feature delete mat karna. Token ya password kisi file mein mat likhna. Agar link nahi khol sakte, sticker render nahi kar sakte ya push access nahi hai, to shuru mein hi saaf batao aur mujhe puri files do.`;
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
/* section on the main page */
const box = document.createElement("div");
box.className = "card"; box.style.cssText = "padding:14px;gap:8px;margin-bottom:16px;cursor:default;transform:none";
box.innerHTML = `<div class="card-title">AI se naya sticker banwao</div><div class="card-tag">Prompt copy karo, AI ko bhejo. Wo style poochhega, sticker banayega aur aapki haan ke baad website mein add karega.</div><button class="btn btn-primary" type="button">Full AI prompt lo</button>`;
box.querySelector("button").onclick = () => openAI();
document.querySelector(".controls").before(box);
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
