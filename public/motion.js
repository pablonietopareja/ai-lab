(() => {
  const { gsap, ScrollTrigger } = window;
  if (!gsap || !ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);
  const motion = gsap.matchMedia();

  motion.add("(prefers-reduced-motion: no-preference)", context => {
    const entrance = { y:15, opacity:.9, duration:.56, ease:"power2.out", overwrite:"auto", clearProps:"transform,opacity" };
    if (!location.hash || location.hash === "#home") {
      gsap.from(".hero [data-enter]", { ...entrance, stagger:.07 });
    }
    const sections = {
      about:".about", projects:null, academic:".research-note,.comparison", research:".research li",
      lab:".architecture-figure,.system-tabs", hardware:".inventory-controls", progress:".progress-layout",
      journal:".journal", offer:".contact-aside", faq:"details:first-of-type",
    };
    for (const [id,bodySelector] of Object.entries(sections)) {
      const section = document.getElementById(id);
      if (!section) continue;
      const title = section.querySelector(".section-head");
      const targets = bodySelector ? [...section.querySelectorAll(bodySelector)].slice(0,4) : [];
      const reveal = gsap.timeline({scrollTrigger:{trigger:title,start:"top 88%",once:true}});
      reveal.from(title,entrance);
      if (targets.length) reveal.from(targets,{...entrance,y:12,stagger:.07},.13);
    }
    context.add("revealProjects", sectionItems => {
      gsap.from(sectionItems.map(item => item.querySelector(".project-visual img")), {
        ...entrance,y:16,opacity:.65,stagger:.09,
      });
    });
    ScrollTrigger.batch(".project[data-reveal]",{once:true,start:"top 87%",onEnter:context.revealProjects});

    gsap.utils.toArray(".chart-fill").forEach(bar => {
      gsap.fromTo(bar,{scaleX:0},{scaleX:Number(bar.style.getPropertyValue("--ratio")),
        duration:.69,ease:"power2.out",clearProps:"transform",
        scrollTrigger:{trigger:".comparison",start:"top 84%",once:true}});
    });

    const line = document.createElement("span");
    line.className = "timeline-trace";
    line.setAttribute("aria-hidden", "true");
    document.querySelector(".milestones").prepend(line);
    gsap.from(line,{scaleY:0,duration:.85,ease:"power2.out",
      scrollTrigger:{trigger:".milestones",start:"top 82%",once:true}});
    context.add("animateFAQ", event => {
      if (event.target.open) gsap.from(event.target.querySelector("p"),
        { y:-5,duration:.22,overwrite:"auto",clearProps:"transform" });
    });
    const details = document.querySelectorAll("#faq details");
    details.forEach(detail => detail.addEventListener("toggle", context.animateFAQ));
    const architecture = document.querySelector(".architecture");
    context.add("animateEthernet", () => {
      gsap.fromTo(".ethernet-link",{opacity:.76},{
        opacity:1,duration:.44,ease:"power2.out",overwrite:true,clearProps:"opacity",
      });
    });
    architecture.addEventListener("ai-lab:system-change",context.animateEthernet);
    return () => {
      line.remove();
      details.forEach(detail => detail.removeEventListener("toggle",context.animateFAQ));
      architecture.removeEventListener("ai-lab:system-change",context.animateEthernet);
    };
  });

  motion.add("(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)", () => {
    const cleanup = [];
    for (const target of document.querySelectorAll(".hero .magnetic")) {
      const inner = target.querySelector(".magnetic-inner");
      const x = gsap.quickTo(inner,"x",{duration:.27,ease:"power3.out"});
      const y = gsap.quickTo(inner,"y",{duration:.27,ease:"power3.out"});
      let bounds;
      const enter = event => {
        if (event.pointerType === "mouse" && !target.matches(":focus-visible")) bounds = target.getBoundingClientRect();
      };
      const move = event => {
        if (!bounds) return;
        const clamp = gsap.utils.clamp(-5,5);
        x(clamp((event.clientX - bounds.left - bounds.width/2) * .10));
        y(clamp((event.clientY - bounds.top - bounds.height/2) * .15));
      };
      const reset = () => { bounds = null; x(0); y(0); };
      target.addEventListener("pointerenter",enter);
      target.addEventListener("pointermove",move);
      target.addEventListener("pointerleave",reset);
      target.addEventListener("focus",reset);
      cleanup.push(() => {
        target.removeEventListener("pointerenter",enter);
        target.removeEventListener("pointermove",move);
        target.removeEventListener("pointerleave",reset);
        target.removeEventListener("focus",reset);
        x.tween.kill();
        y.tween.kill();
        inner.style.removeProperty("transform");
      });
    }
    return () => cleanup.forEach(dispose => dispose());
  });
})();
