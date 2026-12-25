(() => {
  const { gsap, ScrollTrigger, SplitText } = window;
  if (!gsap || !ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);
  if (SplitText) gsap.registerPlugin(SplitText);
  const motion = gsap.matchMedia();
  const visited = new Set();

  motion.add("(prefers-reduced-motion: no-preference)", context => {
    const entrance = { y:15, opacity:.9, duration:.56, ease:"power2.out", overwrite:"auto", clearProps:"transform,opacity" };
    if (!location.hash || location.hash === "#home") {
      gsap.from(".hero [data-enter]:not(h1)", { ...entrance, stagger:.07 });
    }
    const sections = {
      about:".about", projects:null, academic:".research-note,.comparison", research:".research li",
      lab:".architecture-figure,.system-tabs", hardware:".inventory-controls,.table-wrap",
      progress:".progress-layout", journal:".journal", offer:".contact-aside,#offer-form",
      faq:".faq-list",
    };
    const active = new Map();

    function finish(id) {
      const current = active.get(id);
      if (!current) return;
      active.delete(id);
      current.expiry.kill();
      current.timeline.progress(1).kill();
      current.split?.revert();
    }

    context.add("revealSection", (id, section, head, bodySelector, trigger) => {
      if (visited.has(id)) return;
      visited.add(id);
      const top = head.getBoundingClientRect().top;
      if (top < innerHeight*.18 || Math.abs(trigger.getVelocity()) > 2700 || location.hash === "#" + id) return;
      const title = head.querySelector("h2");
      const index = head.querySelector(".section-index");
      const intro = head.querySelector(".section-intro");
      const targets = bodySelector ? [...section.querySelectorAll(bodySelector)] : [];
      const reveal = gsap.timeline();
      const current = {timeline:reveal,split:null,expiry:gsap.delayedCall(1.06,() => finish(id))};
      active.set(id,current);
      if (index) reveal.from(index,{...entrance,y:9,duration:.38},0);
      if (SplitText) {
        current.split = SplitText.create(title,{
          type:"lines,words",mask:"lines",linesClass:"section-line",autoSplit:true,aria:"auto",
          onSplit(self) {
            self.masks.forEach(mask => mask.classList.add("section-line-mask"));
            return gsap.from(self.lines,{
              yPercent:27,opacity:.22,duration:.67,delay:.065,stagger:.08,ease:"power3.out",
            });
          },
        });
      } else {
        reveal.from(title,{...entrance,y:14},.065);
      }
      if (intro) reveal.from(intro,{...entrance,y:10,duration:.50},.16);
      if (targets.length) reveal.from(targets,{...entrance,y:16,stagger:.075},.24);
    });

    for (const [id,bodySelector] of Object.entries(sections)) {
      const section = document.getElementById(id);
      const head = section?.querySelector(".section-head");
      if (!head?.querySelector("h2")) continue;
      ScrollTrigger.create({
        trigger:head,start:"top 87%",once:true,
        onEnter:trigger => context.revealSection(id,section,head,bodySelector,trigger),
      });
    }
    const showDestination = () => {
      const id = location.hash.slice(1);
      if (id) {
        visited.add(id);
        finish(id);
      }
    };
    window.addEventListener("hashchange",showDestination);
    context.add("revealProjects", sectionItems => {
      gsap.from(sectionItems, {
        ...entrance,y:16,opacity:.88,stagger:.09,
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
      for (const id of active.keys()) finish(id);
      window.removeEventListener("hashchange",showDestination);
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
