const en = document.documentElement.lang === "en";
const t = (es, english) => en ? english : es;
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const header = document.querySelector(".header");
const navigation = document.getElementById("navigation");
const menu = document.querySelector(".menu-toggle");
const mobile = matchMedia("(max-width: 880px)");

function setMenu(open, restore = false) {
  menu.setAttribute("aria-expanded", String(open));
  if (open) navigation.querySelector("a").focus();
  if (restore) menu.focus();
}
menu.hidden = false;
menu.addEventListener("click", () => setMenu(menu.getAttribute("aria-expanded") !== "true"));
header.addEventListener("keydown", event => {
  if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
    event.preventDefault();
    setMenu(false, true);
  }
});
header.addEventListener("focusout", event => {
  if (event.relatedTarget && !header.contains(event.relatedTarget)) setMenu(false);
});
mobile.addEventListener("change", () => setMenu(false));

const language = document.getElementById("language");
const languageBase = language.href;
let readingSection;
function updateLanguage() {
  const hash = readingSection && readingSection !== "home" ? "#" + readingSection
    : readingSection === "home" ? "" : location.hash;
  language.href = languageBase + (hash && document.getElementById(hash.slice(1)) ? hash : "");
}
updateLanguage();
window.addEventListener("hashchange", updateLanguage);

const theme = document.getElementById("theme");
if (window.aiLabTheme) {
  theme.hidden = false;
  window.aiLabTheme.apply();
  theme.addEventListener("click", window.aiLabTheme.toggle);
}

const navLinks = [...navigation.querySelectorAll('a[href^="#"]')];
const sectionLinks = new Map(navLinks.map(link => [link.hash.slice(1),link]));
const sectionIds = [...document.querySelectorAll("main > section")];
function activate(id) {
  readingSection = id;
  updateLanguage();
  navLinks.forEach(link => link.removeAttribute("aria-current"));
  if (id === "academic") id = "projects";
  if (id === "research") id = "lab";
  sectionLinks.get(id)?.setAttribute("aria-current", "location");
}
navLinks.forEach(link => link.addEventListener("click", () => {
  const destination = document.getElementById(link.hash.slice(1));
  if (!destination) return;
  activate(destination.id);
  if (mobile.matches) {
    setMenu(false);
    destination.setAttribute("tabindex", "-1");
    destination.focus({ preventScroll: true });
  }
}));
if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver(() => {
    const readingLine = innerHeight * .24;
    const current = sectionIds.findLast(section => section.getBoundingClientRect().top <= readingLine);
    if (current) activate(current.id);
  }, { rootMargin: "-24% 0px -75% 0px" });
  sectionIds.forEach(section => observer.observe(section));
}

const filterForm = document.getElementById("inventory-controls");
const count = document.getElementById("inventory-count");
const empty = document.getElementById("inventory-empty");
const rows = [...document.querySelectorAll("tbody tr[data-priority]")];
const normalize = value => value.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().trim();
const searchIndex = rows.map(row => normalize(row.querySelector(".item-name").textContent));
const filters = [
  ["category", document.getElementById("category-filter")],
  ["priority", document.getElementById("filter")],
  ["state", document.getElementById("state-filter")],
];
const search = document.getElementById("inventory-search");
function renderInventory() {
  const query = normalize(search.value);
  const total = rows.reduce((visible, row, index) => {
    row.hidden = !searchIndex[index].includes(query) ||
      filters.some(([key,select]) => select.value !== "all" && select.value !== row.dataset[key]);
    return visible + Number(!row.hidden);
  },0);
  count.textContent = t(total + " de " + rows.length + " resultados", total + " of " + rows.length + " results");
  empty.hidden = total !== 0;
}
filterForm.hidden = false;
count.hidden = false;
filterForm.addEventListener("input", renderInventory);
filterForm.addEventListener("submit", event => event.preventDefault());
filterForm.addEventListener("reset", event => {
  event.preventDefault();
  search.value = "";
  filters.forEach(([, select]) => { select.value = "all"; });
  renderInventory();
});
renderInventory();

const tablist = document.getElementById("system-tabs");
const tabs = [...tablist.querySelectorAll("button")];
const panels = tabs.map(tab => document.getElementById(tab.getAttribute("aria-controls")));
function selectSystem(index, focus = false) {
  tabs.forEach((tab, n) => {
    tab.setAttribute("aria-selected", String(index === n));
    tab.tabIndex = index === n ? 0 : -1;
    panels[n].hidden = index !== n;
  });
  const architecture = tablist.closest(".architecture");
  const system = tabs[index].id.replace("-tab", "");
  architecture.dataset.selected = system;
  architecture.dispatchEvent(new CustomEvent("ai-lab:system-change", {detail:system}));
  if (focus) tabs[index].focus();
}
tablist.setAttribute("role", "tablist");
tabs.forEach((tab, index) => {
  tab.setAttribute("role", "tab");
  panels[index].setAttribute("role", "tabpanel");
  panels[index].setAttribute("aria-labelledby", tab.id);
  panels[index].tabIndex = 0;
  tab.addEventListener("click", () => selectSystem(index));
  tab.addEventListener("keydown", event => {
    const destinations = { ArrowRight:(index + 1) % tabs.length, ArrowLeft:(index + tabs.length - 1) % tabs.length, Home:0, End:tabs.length - 1 };
    if (destinations[event.key] === undefined) return;
    event.preventDefault();
    selectSystem(destinations[event.key], true);
  });
});
selectSystem(0);
tablist.hidden = false;

const form = document.getElementById("offer-form");
const material = form.elements.namedItem("item");
const preview = document.getElementById("preview");
const status = document.getElementById("status");
function refresh() {
  const fields = [...form.querySelectorAll("[name]")].flatMap(field => {
    const label = field.closest("label").firstChild.textContent.trim();
    const value = field.tagName === "SELECT" ? field.selectedOptions[0].textContent : field.value.trim();
    return value ? [label + ": " + value] : [];
  });
  preview.value = t("Hola Pablo, me gustaría ofrecer material para AI LAB.", "Hello Pablo, I would like to offer hardware for AI LAB.") + "\n\n" + fields.join("\n");
}
form.hidden = false;
form.addEventListener("input", () => {
  status.textContent = "";
  refresh();
});
document.querySelectorAll(".offer-link").forEach(link => link.addEventListener("click", event => {
  event.preventDefault();
  material.value = link.dataset.item;
  refresh();
  if (location.hash !== "#offer") history.pushState(null, "", "#offer");
  activate("offer");
  form.scrollIntoView({ behavior: reduced.matches ? "instant" : "smooth", block: "start" });
  material.focus({ preventScroll: true });
}));
form.addEventListener("submit", event => {
  event.preventDefault();
  refresh();
  const url = "mailto:" + form.dataset.email + "?subject=" + encodeURIComponent(form.dataset.subject) + "&body=" + encodeURIComponent(preview.value);
  status.textContent = t("Revisa y envía el correo desde tu aplicación.", "Review and send the email using your mail application.");
  location.href = url;
});
document.getElementById("copy").addEventListener("click", async () => {
  refresh();
  try {
    await navigator.clipboard.writeText(form.dataset.email + "\n" + form.dataset.subject + "\n\n" + preview.value);
    status.textContent = t("Dirección y mensaje copiados.", "Address and message copied.");
  } catch {
    preview.closest("details").open = true;
    preview.focus();
    preview.select();
    status.textContent = t("Copia el mensaje seleccionado y la dirección que aparece junto al formulario.", "Copy the selected message and the address beside the form.");
  }
});
refresh();
