const root = document.documentElement;
const language = document.getElementById("language");
language.addEventListener("click", () => { language.hash = location.hash; });
const theme = document.getElementById("theme");
try { const stored = localStorage.getItem("ai-lab-theme"); if (stored) root.dataset.theme = stored; } catch {}
theme.addEventListener("click", () => {
  const dark = root.dataset.theme === "dark" || (!root.dataset.theme && matchMedia("(prefers-color-scheme: dark)").matches);
  root.dataset.theme = dark ? "light" : "dark";
  try { localStorage.setItem("ai-lab-theme", root.dataset.theme); } catch {}
});
const filter = document.getElementById("filter");
filter.addEventListener("change", () => {
  document.querySelectorAll("tr[data-priority]").forEach(row => row.hidden = filter.value !== "all" && filter.value !== row.dataset.priority);
});
const form = document.getElementById("offer-form");
const preview = document.getElementById("preview");
const status = document.getElementById("status");
const en = document.body.dataset.lang === "en";
function message() {
  const values = [...form.querySelectorAll("input,select,textarea[name]")].map(field => {
    const label = field.closest("label").firstChild.textContent.trim();
    const value = field.tagName === "SELECT" ? field.selectedOptions[0].textContent : field.value.trim();
    return value ? label + ": " + value : "";
  }).filter(Boolean);
  return (en ? "Hello Pablo, I would like to offer hardware for AI LAB.\n\n" : "Hola Pablo, me gustaría ofrecer material para AI LAB.\n\n") + values.join("\n");
}
function refresh() { preview.value = message(); }
form.addEventListener("input", refresh);
document.querySelectorAll(".offer-link").forEach(link => link.addEventListener("click", () => {
  form.elements.namedItem("item").value = link.dataset.item;
  refresh();
}));
form.addEventListener("submit", event => {
  event.preventDefault();
  refresh();
  const url = "mailto:" + form.dataset.email + "?subject=" + encodeURIComponent(form.dataset.subject) + "&body=" + encodeURIComponent(preview.value);
  location.href = url;
  status.textContent = en ? "Review and send the email using your mail application." : "Revisa y envía el correo desde tu aplicación.";
});
document.getElementById("copy").addEventListener("click", async () => {
  refresh();
  try {
    await navigator.clipboard.writeText(form.dataset.email + "\n" + form.dataset.subject + "\n\n" + preview.value);
    status.textContent = en ? "Address and message copied." : "Dirección y mensaje copiados.";
  } catch {
    preview.focus(); preview.select();
    status.textContent = en ? "Select and copy the message and email address manually." : "Selecciona y copia el mensaje y la dirección manualmente.";
  }
});
refresh();

