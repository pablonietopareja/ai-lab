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
    const camera = stage.querySelector("[data-camera]");
    const guides = stage.querySelector(".assembly-guides");
    const references = [...guides.querySelectorAll("[data-guide]")];
    const mountedCamera = camera.getAttribute("transform");
    let hovering = false;
    let manual = false;
    let suppressed = false;
    let open = false;
    let selected = "";
    let pointerPart = null;
    const transform = (piece, target) => target ? `translate(${piece.dataset.x} ${piece.dataset.y})` : "translate(0 0)";

    function settled() {
      assembly.dataset.state = open ? selected ? "inspecting" : "exploded" : "assembled";
      label.textContent = open ? label.dataset.exploded : label.dataset.assembled;
    }

    let timeline;
    function assemblyTimeline() {
      if (!gsap || timeline) return timeline;
      timeline = gsap.timeline({ paused:true, onComplete:settled, onReverseComplete:settled });
      timeline.to(camera, {
        attr:{transform:camera.dataset.openTransform}, duration:.74, ease:"power2.out",
      },0);
      for (const piece of parts) {
        timeline.to(piece, {
          keyframes:[
            {attr:{transform:`translate(${piece.dataset.releaseX} ${piece.dataset.releaseY})`},duration:.20,ease:"power2.in"},
            {attr:{transform:transform(piece,true)},duration:.57,ease:"power2.out"},
          ],
        },Number(piece.dataset.delay));
      }
      timeline.to(guides,{opacity:.39,duration:.28,ease:"power2.out"},1.04);
      return timeline;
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
      label.textContent = open ? label.dataset.opening : label.dataset.closing;
      const timeline = assemblyTimeline();
      if (!timeline || reduced.matches) {
        if (timeline) timeline.pause().progress(open ? 1 : 0, true);
        else {
          camera.setAttribute("transform",open ? camera.dataset.openTransform : mountedCamera);
          parts.forEach(piece => piece.setAttribute("transform", transform(piece, open)));
          guides.style.opacity = open ? ".39" : "0";
        }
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
      references.forEach(reference => reference.classList.toggle("is-reference",reference.dataset.guide === key));
      update();
    }

    function activate() {
      if (mobilePanel && mobilePanel.getAttribute("aria-selected") !== "true") mobilePanel.click();
    }

    function reset() {
      hovering = false;
      manual = false;
      suppressed = pointer.matches && stage.matches(":hover");
      assembly.removeAttribute("data-hover-part");
      parts.forEach(piece => piece.classList.remove("is-hovered"));
      markPart("");
    }

    function highlight(key) {
      if (assembly.dataset.hoverPart === key) return;
      assembly.dataset.hoverPart = key;
      parts.forEach(piece => piece.classList.toggle("is-hovered",piece.dataset.part === key));
    }

    stage.addEventListener("pointerleave", () => {
      hovering = false;
      suppressed = false;
      highlight("");
      update();
    });
    stage.addEventListener("pointermove", event => {
      if (!pointer.matches || event.pointerType !== "mouse" || suppressed) return;
      // A plate scrolling under a stationary mouse should stay assembled.
      if (!hovering) {
        activate();
        hovering = true;
        update();
      }
      highlight(event.target.closest("[data-part]")?.dataset.part || "");
    });
    stage.addEventListener("pointerdown", event => {
      pointerPart = event.target.closest("[data-part]")?.dataset.part || null;
    });
    stage.addEventListener("pointercancel", () => { pointerPart = null; });
    stage.addEventListener("click", event => {
      const part = event.target.closest("[data-part]");
      const matchesPress = part && part.dataset.part === pointerPart;
      pointerPart = null;
      if (!matchesPress) return;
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
