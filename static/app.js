const log = document.getElementById("log");
const form = document.getElementById("ask");
const input = document.getElementById("message");
const csrf = document.querySelector("[name=csrfmiddlewaretoken]").value;
let context = "";

function format(text) {
  const escaped = text.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  return escaped
    .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
    .replace(/(^|[^*])\*(?!\s)(.+?)\*/g, "$1<i>$2</i>")
    .replace(/_(.+?)_/gs, '<span class="fine">$1</span>')
    .replace(/\n/g, "<br>");
}

function add(role, html, extra = "") {
  const div = document.createElement("div");
  div.className = `msg ${role} ${extra}`;
  div.innerHTML = html;
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
  return div;
}

function chips(list) {
  if (!list.length) return "";
  return `<div class="chips">${list.map((s) => `<button>${format(s)}</button>`).join("")}</div>`;
}

async function ask(question) {
  question = question.trim();
  if (!question) return;
  add("user", format(question));
  input.value = "";
  const typing = add("bot", '<span class="dots"><i></i><i></i><i></i></span>');
  try {
    const res = await fetch("/api/chat/", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
      body: JSON.stringify({ message: question, context }),
    });
    if (!res.ok) throw new Error(res.status === 429 ? "Too many questions — try again in a moment." : "Something went wrong.");
    const data = await res.json();
    if (data.medicine) context = data.medicine;
    typing.remove();
    add("bot", `<p>${format(data.reply)}</p>${chips(data.suggestions)}`, data.alert ? "alert" : "");
  } catch (err) {
    typing.remove();
    add("bot", `<p>${format(err.message)}</p>`, "error");
  }
}

form.addEventListener("submit", (e) => { e.preventDefault(); ask(input.value); });
document.addEventListener("click", (e) => {
  const chip = e.target.closest(".chips button");
  if (chip) ask(chip.textContent);
  const med = e.target.closest("#medicines button");
  if (med) ask(`Tell me about ${med.dataset.name}`);
});
document.getElementById("filter").addEventListener("input", (e) => {
  const q = e.target.value.toLowerCase();
  document.querySelectorAll("#medicines li").forEach((li) => {
    li.hidden = !li.firstElementChild.dataset.search.includes(q);
  });
});
input.focus();
