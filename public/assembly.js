(() => {
  const pointer = matchMedia("(hover: hover) and (pointer: fine)");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const gsap = window.gsap;

  for (const assembly of document.querySelectorAll("[data-assembly]")) {
    const stage = assembly.querySelector(".assembly-stage");
    const select = assembly.querySelector("[data-inspect]");
    const description = assembly.querySelector("[data-part-description]");
    const initial = description.textContent;
    const partName = assembly.querySelector("[data-part-name]");
    const label = assembly.querySelector("[data-view]");
    const explode = assembly.querySelector("[data-explode]");
    const mount = assembly.querySelector("[data-mount]");
    const architecture = assembly.closest(".architecture");
    const mobilePanel = architecture?.querySelector("#" + assembly.dataset.assembly + "-tab");
    const parts = [...stage.querySelectorAll("[data-part]")];
    const moving = parts.filter(piece => +piece.dataset.x || +piece.dataset.y);
    let hovering = false;
    let manual = false;
    let suppressed = false;
    let open = false;
    let selected = "";
    const transform = (piece, target) => target ? `translate(${piece.dataset.x} ${piece.dataset.y})` : "translate(0 0)";

    function settled() {
      assembly.dataset.state = open ? selected ? "inspecting" : "exploded" : "assembled";
    }

    const timeline = gsap?.timeline({ paused:true, onComplete:settled, onReverseComplete:settled });
    for (const piece of moving) {
      timeline?.to(piece, {
        attr:{transform:transform(piece,true)},duration:.72,ease:"power2.inOut",
      },Number(piece.dataset.delay));
    }

    function update(force = false) {
      const target = Boolean(selected || manual || (hovering && !suppressed));
      if (!force && open === target) {
        if (assembly.dataset.state === "exploded" || assembly.dataset.state === "inspecting") settled();
        return;
      }
      open = target;
      assembly.dataset.open = String(open);
      explode.setAttribute("aria-pressed", String(open));
      label.textContent = open ? label.dataset.exploded : label.dataset.assembled;
      if (!timeline || reduced.matches) {
        if (timeline) timeline.pause().progress(open ? 1 : 0, true);
        else moving.forEach(piece => piece.setAttribute("transform", transform(piece, open)));
        settled();
        return;
      }
      assembly.dataset.state = open ? "exploding" : "assembling";
      if (open) timeline.timeScale(1).play();
      else timeline.timeScale(1.22).reverse();
      if (open ? timeline.progress() === 1 : timeline.progress() === 0) settled();
    }

    function markPart(key) {
      selected = key;
      select.value = key;
      const option = select.selectedOptions[0];
      assembly.dataset.selectedPart = key;
      partName.hidden = !key;
      partName.textContent = key ? option.textContent : "";
      description.textContent = key ? option.dataset.description : initial;
      parts.forEach(piece => piece.classList.toggle("is-selected",piece.dataset.part === key));
      update();
    }

    function activate() {
      if (mobilePanel && mobilePanel.getAttribute("aria-selected") !== "true") mobilePanel.click();
    }

    function reset() {
      hovering = false;
      manual = false;
      suppressed = true;
      assembly.removeAttribute("data-hover-part");
      parts.forEach(piece => piece.classList.remove("is-hovered"));
      markPart("");
    }

    function highlight(key) {
      if (assembly.dataset.hoverPart === key) return;
      assembly.dataset.hoverPart = key;
      parts.forEach(piece => piece.classList.toggle("is-hovered",piece.dataset.part === key));
    }

    stage.addEventListener("pointerenter", event => {
      if (!pointer.matches || event.pointerType !== "mouse") return;
      activate();
      hovering = true;
      suppressed = false;
      update();
    });
    stage.addEventListener("pointerleave", () => {
      hovering = false;
      suppressed = false;
      highlight("");
      update();
    });
    stage.addEventListener("pointermove", event => {
      if (!hovering) return;
      highlight(event.target.closest("[data-part]")?.dataset.part || "");
    });
    stage.addEventListener("click", event => {
      const part = event.target.closest("[data-part]");
      if (!part) return;
      activate();
      markPart(part.dataset.part);
    });
    explode.addEventListener("click", () => { activate(); manual = true; update(); });
    mount.addEventListener("click", reset);
    select.addEventListener("change", () => { activate(); markPart(select.value); });
    assembly.addEventListener("keydown", event => {
      if (event.key === "Escape" && open) {
        // Keep the user's focus on their current control.
        event.preventDefault();
        reset();
      }
    });
    architecture?.addEventListener("ai-lab:system-change", event => {
      if (event.detail !== assembly.dataset.assembly && !selected) reset();
    });
    reduced.addEventListener("change", () => update(true));
    pointer.addEventListener("change", () => { hovering = false; highlight(""); update(); });

    assembly.dataset.ready = "true";
    settled();
  }
})();
