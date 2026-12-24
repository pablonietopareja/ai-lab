(() => {
  const root = document.documentElement;
  root.classList.add("js");
  const system = matchMedia("(prefers-color-scheme: dark)");
  const favicon = document.getElementById("favicon");
  const lightIcon = favicon.href;
  let choice;
  try { choice = localStorage.getItem("ai-lab-theme"); } catch {}
  if (choice !== "light" && choice !== "dark") choice = null;

  function apply() {
    const theme = choice || (system.matches ? "dark" : "light");
    root.dataset.theme = theme;
    favicon.href = theme === "dark" ? favicon.dataset.dark : lightIcon;
    document.getElementById("theme")?.setAttribute("aria-pressed", String(theme === "dark"));
  }
  window.aiLabTheme = {
    apply,
    toggle() {
      choice = root.dataset.theme === "dark" ? "light" : "dark";
      try { localStorage.setItem("ai-lab-theme", choice); } catch {}
      apply();
    },
  };
  system.addEventListener("change", apply);
  apply();
})();
