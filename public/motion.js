(() => {
  const { gsap, ScrollTrigger } = window;
  if (!gsap || !ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);
  const motion = gsap.matchMedia();
  const trace = (timeline, targets, position) => timeline.fromTo(targets,
    { strokeDasharray:"1 1", strokeDashoffset:1 },
    { strokeDashoffset:0, duration:.62, clearProps:"strokeDasharray,strokeDashoffset", ease:"power2.out" }, position);

  motion.add("(prefers-reduced-motion: no-preference)", () => {
    if (!location.hash || location.hash === "#home") {
      const entrance = gsap.timeline({ defaults:{ ease:"power2.out", duration:.54 } });
      entrance.from(".hero [data-enter]", { opacity:.28, y:14, stagger:.075, clearProps:"opacity,transform" },0)
        .from("[data-hero-orbits]", {opacity:0,duration:.65,clearProps:"opacity"},.15)
        .from("[data-hero-piece]", {opacity:0,y:-16,stagger:.10,clearProps:"opacity,transform"},.26);
      trace(entrance, ".leader-lines [data-trace]", .62);
    }
    gsap.utils.toArray(".project[data-reveal]").forEach(project => {
      gsap.from(project.querySelector(".project-visual img"), {
        y:14, opacity:.55, duration:.62, ease:"power2.out", clearProps:"transform,opacity",
        scrollTrigger:{trigger:project,start:"top 86%",once:true},
      });
    });
    gsap.utils.toArray(".chart-fill").forEach(bar => {
      gsap.fromTo(bar,{scaleX:0},{scaleX:Number(bar.style.getPropertyValue("--ratio")),
        duration:.72,ease:"power2.out",clearProps:"transform",
        scrollTrigger:{trigger:".comparison",start:"top 84%",once:true}});
    });
    const traceLine = document.createElement("span");
    traceLine.className = "timeline-trace";
    traceLine.setAttribute("aria-hidden", "true");
    document.querySelector(".milestones").prepend(traceLine);
    gsap.from(traceLine,{scaleY:0,duration:.86,ease:"power2.out",
      scrollTrigger:{trigger:".milestones",start:"top 82%",once:true}});
    const animateFAQ = event => {
      if (event.target.open) gsap.from(event.target.querySelector("p"),
        {opacity:.25,y:-4,duration:.22,clearProps:"opacity,transform"});
    };
    document.querySelectorAll("#faq details").forEach(detail => detail.addEventListener("toggle", animateFAQ));
    return () => {
      traceLine.remove();
      document.querySelectorAll("#faq details").forEach(detail => detail.removeEventListener("toggle", animateFAQ));
    };
  });

  motion.add("(min-width: 691px) and (prefers-reduced-motion: no-preference)", () => {
    const reveal = gsap.timeline({
      defaults:{duration:.48,ease:"power2.out",clearProps:"opacity,transform"},
      scrollTrigger:{trigger:".architecture-figure",start:"top 80%",once:true},
    });
    reveal.from('[data-system-drawing="server"]',{opacity:0,y:12},0)
      .from('[data-system-drawing="station"]',{opacity:0,y:12},.22)
      .from(".system-tabs",{opacity:.45,y:8},.66)
      .from(".system-panel:not([hidden])",{opacity:.55,y:8},.76);
    trace(reveal,".connection-line [data-trace]",.46);
  });

  motion.add("(min-width: 881px) and (pointer: fine) and (hover: hover) and (prefers-reduced-motion: no-preference)", () => {
    const stage = document.querySelector(".orbital-stage");
    const drawing = stage.querySelector("[data-hero-parallax]");
    const x = gsap.quickTo(drawing,"x",{duration:.38,ease:"power3.out"});
    const y = gsap.quickTo(drawing,"y",{duration:.38,ease:"power3.out"});
    let bounds;
    const enter = () => { bounds = stage.getBoundingClientRect(); };
    const clamp = gsap.utils.clamp(-9,9);
    const move = event => {
      if (!bounds) return;
      x(clamp(((event.clientX - bounds.left) / bounds.width - .5) * 18));
      y(clamp(((event.clientY - bounds.top) / bounds.height - .5) * 18));
    };
    const leave = () => { x(0); y(0); bounds = null; };
    stage.addEventListener("pointerenter",enter);
    stage.addEventListener("pointermove",move);
    stage.addEventListener("pointerleave",leave);
    return () => {
      stage.removeEventListener("pointerenter",enter);
      stage.removeEventListener("pointermove",move);
      stage.removeEventListener("pointerleave",leave);
      x.tween.kill();
      y.tween.kill();
      drawing.removeAttribute("style");
    };
  });
})();
