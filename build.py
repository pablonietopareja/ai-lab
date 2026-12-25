"""Build the bilingual static site with the Python standard library."""
import json
import shutil
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlparse

from src.presentation import icon, inventory, logo
from src.assemblies import assembly

ROOT = Path(__file__).parent
DATA = ROOT / "src/data"
OUT = ROOT / "dist"
def load(name):
    return json.loads((DATA / (name + ".json")).read_text(encoding="utf-8"))

config = load("configuration")
projects = load("projects")
hardware = load("hardware")
milestones = load("milestones")
updates = load("updates")
base = config["base"]
site = config["site"]
for key in ("site", "github", "linkedin", "repository"):
    link = urlparse(config[key])
    assert link.scheme == "https" and link.netloc, f"Invalid {key} URL"
for item in hardware:
    assert item["priority"] in ("high", "medium", "secondary")
    assert item["status"] in ("searching", "available", "planned", "building", "operational", "complete")
    assert isinstance(item["available"], int) and item["available"] >= 0
    assert item["target"] is None or isinstance(item["target"], int) and item["target"] >= 0
for item in projects:
    assert item["repo"] and (ROOT / "public/images" / (item["id"]+".webp")).is_file()
    assert "/" not in item["repo"] and ".." not in item["repo"]
for item in milestones:
    assert item["status"] in ("searching", "available", "planned", "building", "operational", "complete")
for collection in (projects, hardware, milestones, updates):
    for item in collection:
        for value in item.values():
            if isinstance(value, list):
                assert len(value) == 2 and all(value), "Missing translation"
assert not config["funding"]["enabled"] or config["funding"]["links"]

def build(lang):
    i = int(lang == "en")
    other = "es" if i else "en"
    def t(es,en): return en if i else es
    def tr(item,key): return escape(item[key][i])
    section_number = 0

    def section(id, label, title, intro, content):
        nonlocal section_number
        section_number += 1
        intro_html = f'<p class="section-intro">{intro}</p>' if intro else ""
        return f'''<section id="{id}" class="section" aria-labelledby="{id}-title">
          <div class="section-head">
            <div class="section-index"><span>{section_number:02}</span>{label.capitalize()}</div>
            <div><h2 id="{id}-title">{title.rstrip(".")}</h2>{intro_html}</div>
          </div>{content}
        </section>'''
    def link(url,label,cls=""):
        download = " download" if url.endswith(".pdf") else ""
        return f'<a class="{cls}" href="{escape(url,quote=True)}"{download}>{label}</a>'
    nav = [("about",t("Sobre mí","About")),("projects",t("Proyectos","Projects")),("lab",t("Laboratorio","Lab")),("hardware",t("Material","Hardware")),("progress",t("Progreso","Progress"))]
    priorities = {"high":t("Alta","High"),"medium":t("Media","Medium"),"secondary":t("Secundaria","Secondary")}
    categories = {"compute":t("Equipos","Computers"),"parts":t("Componentes","Components"),"network":t("Infraestructura","Infrastructure"),"accessories":t("Accesorios","Accessories")}
    states = {"searching":t("En búsqueda","Seeking"),"available":t("Disponible","Available"),"planned":t("Planificado","Planned"),"complete":t("Completado","Complete"),"building":t("En construcción","Building"),"operational":t("Operativo","Operational")}
    title = t("Robótica e IA. Hardware con segunda vida.", "Robotics and AI. Hardware with a second life.")
    title_first, title_second = title.split(". ", 1)
    description = t(
        "Un laboratorio personal de robótica e IA que aprovecha equipos informáticos en desuso para investigar, aprender y compartir.",
        "A personal robotics and AI lab giving retired computers a second life in research, learning and open documentation.",
    )
    dossier = base + "documents/ai-lab-" + lang + ".pdf"
    offer = t("Ofrecer material", "Offer hardware")
    download = t("Descargar dosier", "Download dossier")
    nav.append(("journal",t("Cuaderno","Notebook")))
    nav_links = "".join(link("#" + key, label) for key, label in nav)
    nav_links += link("#offer", offer + icon("arrow"), "mobile-offer")
    body = f'''
    <header class="header">
      <div class="header-inner">
        <a class="brand" href="#home">{logo(base)}<span>AI LAB</span></a>
        <button type="button" class="menu-toggle square" aria-expanded="false" aria-controls="navigation">
          {icon("menu")}<span class="sr-only">{t("Menú","Menu")}</span>
        </button>
        <nav id="navigation" aria-label="{t("Navegación principal","Main navigation")}">{nav_links}</nav>
        <div class="controls">
          <a class="square language" id="language" href="{base}{other}/" hreflang="{other}"
             lang="{other}" aria-label="{t("EN, Read in English","ES, Leer en español")}">{other.upper()}</a>
          <button type="button" id="theme" class="square" aria-label="{t("Modo oscuro","Dark mode")}"
                  aria-pressed="false">{icon("theme")}</button>
          {link("#offer", offer + icon("arrow"), "primary header-cta")}
        </div>
      </div>
    </header>
    <main id="main">
      <section class="hero" id="home" aria-labelledby="hero-title">
        <div class="hero-copy">
          <div class="hero-label technical" data-enter><span></span>{t("Iniciativa independiente", "Independent initiative")}<span class="hero-place">{t("Albacete, España", "Albacete, Spain")}</span></div>
          <h1 id="hero-title" data-enter>{title_first}.<br><span>{title_second}</span></h1>
          <p class="lead" data-enter>{description}</p>
          <div class="actions" data-enter>
            {link("#offer", '<span class="magnetic-inner">' + offer + icon("arrow") + '</span>', "primary magnetic")}
            {link("#lab", '<span class="magnetic-inner">' + t("Explorar el proyecto","Explore the project") + icon("arrow") + '</span>', "outline magnetic")}
          </div>
          <div class="hero-byline" data-enter>
            <p><strong>Pablo Nieto Pareja</strong><span>{t("Ingeniero de robótica e industrial","Robotics and industrial engineer")}</span></p>
            <div class="minor">{link(config["github"],"GitHub" + icon("external"))}{link(dossier,download + icon("download"))}</div>
          </div>
        </div>
        <figure class="orbital-figure">
          <header><span>AI LAB / Orbital Engineering</span><span>{t("Plano 01","Drawing 01")}</span></header>
          {assembly("server", "hero-server", t)}
          <figcaption><strong>{t("Rack modular propuesto","Proposed modular rack")}</strong><span>{t("Representación conceptual","Concept drawing")}</span></figcaption>
        </figure>
      </section>'''
    body += section("about",t("PERSONA","PERSON"),t("Ingeniería, curiosidad y conocimiento abierto.","Engineering, curiosity and open knowledge."),"",f'<div class="about"><div class="profile-marker"><span class="technical">Pablo Nieto Pareja</span><strong>{t("Robótica e ingeniería industrial","Robotics and industrial engineering")}</strong>{link("#academic",t("Ver investigaciones","View research") + icon("arrow"),"editorial-link")}</div><div class="profile-copy"><p>{t("Soy ingeniero de robótica e industrial, con formación de máster en Virtual Product Realization e Industry & Robotics. Trabajo en conectividad y automatización industrial. He investigado con ABB Robotics y RISE sobre fabricación aditiva y he estudiado planificación inteligente para la colaboración humano-robot.","I am a robotics and industrial engineer with master’s-level studies in Virtual Product Realization and Industry & Robotics. I work in industrial connectivity and automation. My research has included additive manufacturing with ABB Robotics and RISE, and intelligent planning for human–robot collaboration.")}</p><p>{t("Quiero seguir aprendiendo de forma autónoma y compartir experimentos reproducibles. Tengo reconocida una discapacidad superior al 33 % y actualmente no puedo asumir la inversión del laboratorio. El equipamiento retirado puede ayudarme a empezar.","I want to keep learning independently and share reproducible experiments. I have a recognized disability rating above 33% and currently cannot afford the investment in the lab. Retired computing equipment can help me get started.")}</p></div></div>')
    cards = []
    for index, project in enumerate(projects, 1):
        repo = config["github"] + "/" + project["repo"]
        image = f'{base}images/{project["id"]}.webp'
        title = tr(project, "title")
        cards.append(f'''
        <article class="project" data-reveal>
          <figure class="project-visual">
            {link(repo, f'<img loading="lazy" decoding="async" src="{image}" alt="{title}" width="700" height="420">')}
            <figcaption><span>{t("Figura", "Figure")} {index:02}</span><span>{title}</span></figcaption>
          </figure>
          <div class="project-copy">
            <p class="technical project-stack">{escape(project["tech"]).replace(" · ", " / ")}</p>
            <h3>{title}</h3>
            <p>{tr(project, "description")}</p>
            <p class="result"><strong>{t("Resultado documentado", "Documented result")}</strong>{tr(project, "result")}</p>
            {link(repo,t("Ver código y demostración","View code and demonstration") + icon("external"),"editorial-link")}
          </div>
        </article>''')
    body += section("projects", t("Trabajo realizado","Completed work"), t("Proyectos y experimentos","Projects and experiments"),
                    t("Simulación industrial, autonomía y aprendizaje por refuerzo.","Industrial simulation, autonomy and reinforcement learning."),
                    f'<div class="projects">{"".join(cards)}</div>')
    chart_rows = "".join(
        f'<div class="chart-row"><span>{method}</span><span class="chart-track" aria-hidden="true">'
        f'<span class="chart-fill" style="--ratio:{value / 250:.4f}"></span></span><strong>{value}</strong></div>'
        for method, value in (("FIFO", 203), ("MCTS", 231))
    )
    academic = f'''
    <div class="academic-grid">
      <article class="research-note">
        <p class="technical">{t("Trabajo de fin de máster","Master’s thesis")}</p>
        <h3>{t("Planificación humano-robot mediante MCTS","Human–robot planning with MCTS")}</h3>
        <p>{t("Integré ABB RobotStudio con un planificador Python basado en Monte Carlo Tree Search (MCTS) y lo comparé con FIFO en un par de simulaciones de seis horas.","I integrated ABB RobotStudio with a Python Monte Carlo Tree Search (MCTS) planner and compared it with FIFO in a pair of six-hour simulations.")}</p>
        {link("https://urn.kb.se/resolve?urn=urn:nbn:se:his:diva-26785",t("Publicación de la tesis","Thesis publication") + icon("external"),"editorial-link")}
      </article>
      <figure class="comparison">
        <figcaption><span class="technical">{t("Figura 05","Figure 05")}</span><strong>{t("Ensamblajes sin defectos","Defect-free assemblies")}</strong></figcaption>
        {chart_rows}
        <div class="chart-scale" aria-hidden="true"><span>0</span><span>50</span><span>100</span><span>150</span><span>200</span><span>250</span></div>
        <p>{t("Un par de simulaciones de seis horas documentado en la tesis.","One pair of six-hour simulations documented in the thesis.")}</p>
      </figure>
      <article class="research-note additive">
        <p class="technical">{t("Trabajo de fin de grado","Bachelor’s thesis")}</p>
        <div><h3>{t("Fabricación aditiva robotizada","Robotic additive manufacturing")}</h3>
        <p>{t("Durante mis prácticas de investigación con ABB Robotics y RISE desarrollé flujos de fabricación aditiva mediante extrusión de pellets con ABB IRB 6700, RobotStudio y 3D Printing PowerPac. La metodología y los resultados se documentaron en mi trabajo de fin de grado publicado.","During my research internship with ABB Robotics and RISE, I developed pellet-extrusion additive manufacturing workflows using an ABB IRB 6700, RobotStudio and 3D Printing PowerPac. The methodology and findings were documented in my published bachelor’s thesis.")}</p>
        {link("https://urn.kb.se/resolve?urn=urn:nbn:se:his:diva-24035",t("Publicación de la tesis","Thesis publication") + icon("external"),"editorial-link")}</div>
      </article>
    </div>'''
    body += section("academic", t("Investigación académica","Academic research"),
                    t("Investigaciones publicadas","Published research"), "", academic)
    directions = [
        ("Deep Reinforcement Learning", t("Entrenamiento y evaluación de agentes en simulación.", "Train and evaluate agents in simulation.")),
        (t("Robótica humanoide y políticas de control","Humanoid robotics and control policies"), t("Explorar estrategias de control en entornos simulados.", "Explore control strategies in simulated environments.")),
        (t("Simulación industrial y colaboración humano-robot","Industrial simulation and human–robot collaboration"), t("Experimentar con la planificación de tareas compartidas.", "Experiment with planning for shared tasks.")),
        (t("Modelos de IA abiertos ejecutados localmente","Open AI models running locally"), t("Probar inferencia en el hardware disponible.", "Test inference on available hardware.")),
        (t("Sistemas multiagente y automatización","Multi-agent systems and automation"), t("Investigar la coordinación de agentes y servicios locales.", "Investigate coordination between agents and local services.")),
        (t("Computación eficiente y reutilización","Efficient computing and reuse"), t("Explorar el equilibrio entre consumo y capacidad de cómputo.", "Explore the balance between energy use and compute capacity.")),
    ]
    research = "".join(f'<li><h3>{name}</h3><p>{summary}</p></li>' for name, summary in directions)
    body += section("research",t("Próximos pasos","Next steps"),t("Qué quiero investigar","What I want to explore"),
                    t("Líneas futuras de experimentación abierta.","Future directions for open experimentation."),
                    f'<ol class="research">{research}</ol><p class="technical tools-line">ROS 2 / Gazebo / MuJoCo / PyTorch / Docker / Linux / llama.cpp</p>')
    nodes = [t("Coordinación","Coordination"),t("Automatización","Automation"),t("Inferencia local","Local inference"),t("Documentos","Documents"),t("Pruebas","Testing")]
    stations = [
        ("server","AI Server",t("Servidor modular","Modular server"),
         t("Un primer mini PC, ampliable según el material disponible y la carga real.","One initial mini PC, expandable as hardware and workload permit."),
         nodes, f'Linux / Docker / Ethernet / {t("Monitorización energética","Energy monitoring")}'),
        ("station","Robotics Workstation",t("Estación de trabajo","Workstation"),
         t("GPU dedicada, memoria ampliable y SSD para simulación, visión, diseño 3D y entrenamiento de agentes.","Dedicated GPU, expandable RAM and SSD for simulation, vision, 3D design and agent training."),
         [t("Simulación","Simulation"),t("Visión artificial","Computer vision"),t("Diseño 3D","3D design"),t("Entrenamiento","Training")], "ROS 2 / RobotStudio / PyTorch"),
    ]
    panels = []
    tabs = []
    for index, (key, name, title, summary, roles, tools) in enumerate(stations, 1):
        tabs.append(f'<button type="button" class="system-tab" id="{key}-tab" aria-controls="{key}-panel"><span class="technical">0{index}</span>{name}</button>')
        chips = "".join(f"<li>{role}</li>" for role in roles)
        panels.append(f'<div class="system-panel" id="{key}-panel"><p class="technical">0{index} / {name}</p><h3>{title}</h3><p>{summary}</p><ul>{chips}</ul><p class="technical">{tools}</p></div>')
    architecture = f'''
    <div class="architecture">
      <figure class="architecture-figure">
        <header><span>{t("Arquitectura propuesta","Proposed architecture")}</span><span>{t("Plano 02","Drawing 02")}</span></header>
        <div class="architecture-stage">
          {assembly("server","lab-server",t)}
          <div class="ethernet-link" aria-label="{t("Conexión Ethernet propuesta","Proposed Ethernet connection")}"><span class="technical">Ethernet</span></div>
          {assembly("station","lab-station",t)}
        </div>
        <figcaption class="sr-only">{t("El servidor modular y la estación de trabajo se conectarán por Ethernet. Ambos podrán ampliarse según el equipo disponible.","The modular server and workstation will connect via Ethernet. Both can expand as equipment becomes available.")}</figcaption>
      </figure>
      <div class="system-tabs" id="system-tabs" aria-label="{t("Sistemas propuestos","Proposed systems")}" hidden>{"".join(tabs)}</div>
      <div class="system-panels">{"".join(panels)}</div>
    </div>'''
    body += section("lab",t("Arquitectura propuesta","Proposed architecture"),t("Dos sistemas, un laboratorio","Two systems, one laboratory"),
                    t("Infraestructura en construcción. Cada función puede compartir equipo hasta que exista una necesidad real de ampliación.","Infrastructure in development. Roles can share hardware until there is a measured need to expand."),architecture)
    table = inventory(hardware, t, tr, categories, priorities, states)
    body += section("hardware",t("INVENTARIO PÚBLICO","PUBLIC INVENTORY"),t("Material que busco","Hardware I’m looking for"),t("Preferiblemente equipos de 2022 en adelante. También acepto equipos anteriores útiles, incompletos, sin almacenamiento o sin sistema operativo.","Preferably equipment from 2022 onwards. Older useful, incomplete or diskless systems and equipment without an operating system are welcome."),table)
    counts = ''.join(f'<div><strong>{sum(h["available"] for h in hardware if h["category"] == key)}</strong><span>{label}</span></div>' for key,label in categories.items())
    next_phase = next((idx for idx, item in enumerate(milestones, 1)
                       if item["status"] in {"searching", "building", "planned"}), None)
    progress = "".join(
        f'<li class="phase {m["status"]}"><span class="technical">{index:02}</span>'
        f'<span>{tr(m,"title")}</span><b>{states[m["status"]]}</b>'
        + (f'<span class="next-step">{t("Siguiente paso", "Next step")}</span>' if index == next_phase else "")
        + '</li>' for index, m in enumerate(milestones, 1)
    )
    body += section("progress",t("Estado del laboratorio","Lab status"),t("Progreso documentado","Documented progress"),"",
        f'''<div class="progress-layout">
        <div class="progress-aside">
          <h3>{t("Material cedido confirmado","Confirmed hardware donations")}</h3>
          <div class="category-progress">{counts}</div>
          <details class="own-equipment"><summary>{t("Equipo propio","Personal equipment")}</summary><p>{t("Dispongo de un portátil ASUS Zenbook, un monitor curvo y un móvil como posible interfaz. Son equipos propios.","I have an ASUS Zenbook laptop, a curved monitor and a phone as a potential interface. These are my own devices.")}</p></details>
        </div><ol class="milestones">{progress}</ol></div>''')
    body += section("journal",t("DIARIO","JOURNAL"),t("El cuaderno de AI LAB","The AI LAB notebook"),"",''.join(f'<article class="journal"><time datetime="{u["date"]}">{u["date"]}</time><h3>{tr(u,"title")}</h3><p>{tr(u,"body")}</p></article>' for u in updates))
    fields=[("name",t("Nombre (opcional)","Name (optional)")),("organization",t("Empresa o entidad (opcional)","Organization (optional)")),("model",t("Marca y modelo","Make and model")),("quantity",t("Cantidad","Quantity")),("condition",t("Estado del equipo","Condition")),("location",t("Localidad","Location"))]
    inputs = "".join(
        f'<label>{label}<input name="{key}" {"type=number min=1 value=1 required" if key=="quantity" else "type=text maxlength=160"}></label>'
        for key,label in fields
    )
    options = "".join(f'<option value="{h["id"]}">{tr(h,"name")}</option>' for h in hardware)
    subject = t("Oferta de material para AI LAB","Hardware offer for AI LAB")
    form = f'''
    <form id="offer-form" aria-describedby="offer-explainer" data-email="{config["email"]}" data-subject="{subject}" hidden>
      <label>{t("Tipo de material","Hardware type")}
        <select name="item">{options}<option value="other">{t("Otro","Other")}</option></select>
      </label>{inputs}
      <label class="wide">{t("Información adicional","Additional information")}<textarea name="details" maxlength="1600" rows="3"></textarea></label>
      <details class="message-details wide" open>
        <summary>{t("Vista previa del correo","Email preview")}</summary>
        <label><span class="sr-only">{t("Mensaje para revisar","Message to review")}</span><textarea id="preview" rows="6" readonly></textarea></label>
      </details>
      <div class="wide actions">
        <button class="primary" type="submit">{t("Preparar correo","Prepare email")}{icon("arrow")}</button>
        <button class="outline" type="button" id="copy">{t("Copiar mensaje","Copy message")}</button>
      </div>
      <p class="wide form-status" role="status" id="status"></p>
    </form>'''
    steps = [t("Oferta de material","Hardware offer"), t("Coordinación","Coordination"),
             t("Cesión","Transfer"), t("Reutilización y documentación","Reuse and documentation")]
    steps_markup = "".join(f'<li><span class="technical">{n:02}</span>{step}</li>' for n, step in enumerate(steps, 1))
    body += section("offer",t("Colaborar","Contribute"),offer,
        t("Busco cesiones gratuitas y definitivas de material físico. Puedo coordinar la entrega en Albacete, firmar un recibo, seguir procedimientos administrativos y compartir avances.","I seek free, permanent transfers of physical equipment. I can coordinate delivery in Albacete, sign a receipt, follow administrative procedures and share progress."),
        f'''<div class="contact-grid"><div class="contact-aside">
         <ol class="offer-steps">{steps_markup}</ol>
         <p id="offer-explainer">{t("El formulario prepara un correo para que lo revises y envíes desde tu aplicación habitual. También puedes copiar el mensaje y la dirección.","The form prepares an email for you to review and send in your usual application. You can also copy the message and address.")}</p>
         <noscript><p>{t("Puedes escribir directamente a esta dirección.", "You can email this address directly.")}</p></noscript>
         {link("mailto:"+config["email"],config["email"],"editorial-link")}
         </div>{form}</div>''')
    faq=[(t("¿Qué es AI LAB?","What is AI LAB?"),description),(t("¿Quién está detrás?","Who is behind it?"),t("Pablo Nieto Pareja, ingeniero de robótica e industrial.","Pablo Nieto Pareja, robotics and industrial engineer.")),(t("¿Qué material puedo ofrecer?","What can I offer?"),t("Equipos informáticos y componentes útiles, incluso una sola pieza.","Useful computers and components, even a single part.")),(t("¿Aceptas equipos incompletos o sin disco?","Do you accept incomplete or diskless equipment?"),t("Sí, especialmente si pueden reutilizarse o repararse.","Yes, especially if they can be reused or repaired.")),(t("¿Dónde está el laboratorio?","Where is the lab?"),"Albacete, España." if not i else "Albacete, Spain."),(t("¿Se puede formalizar la cesión?","Can the transfer be formalized?"),t("Sí, puedo firmar un recibo y seguir el procedimiento de la entidad.","Yes, I can sign a receipt and follow the organization's procedures.")),(t("¿Qué ocurre con los datos anteriores?","What about previous owners' data?"),t("Entrega los equipos sin datos personales o empresariales. Puedes retirar las unidades de almacenamiento previamente.","Please supply hardware free of personal or business data. Storage drives can be removed beforehand.")),(t("¿Dónde se publicarán los resultados?","Where will results be published?"),t("En GitHub y en el diario de esta web.","On GitHub and in this website’s journal."))]
    faq_items = "".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faq)
    body += section("faq","FAQ",t("Preguntas frecuentes","Frequently asked questions"),"",
                    f'<div class="faq-list">{faq_items}</div>')
    if config["funding"]["enabled"]:
        body += section("funding","",t("Aportaciones","Contributions"),"",''.join(link(x["url"],x["label"][i]) for x in config["funding"]["links"]))
    body += f'</main><footer><div class="footer-inner"><div class="footer-brand">{logo(base)}<div><b>AI LAB / Pablo Nieto Pareja</b><p>Albacete, {t("España","Spain")}</p></div></div><div class="footer-links">{link(config["github"],"GitHub")} {link(config["linkedin"],"LinkedIn")} {link("mailto:"+config["email"],t("Correo","Email"))} {link(dossier,t("Dosier","Dossier"))} {link(config["repository"],t("Repositorio web","Website repository"))}</div><p>{t("Privacidad: web estática sin seguimiento ni cookies. El modo de color se guarda en tu navegador. El formulario prepara el correo localmente y no transmite datos a un servidor.","Privacy: static site without tracking or cookies. Your color preference is stored in your browser. The form prepares email locally and does not transmit data to a server.")}</p></div></footer>'
    meta=escape(description,quote=True)
    canonical=site+lang+"/"
    structured=json.dumps({"@context":"https://schema.org","@type":"WebSite","name":"AI LAB","url":canonical,"inLanguage":lang,"description":description,"creator":{"@type":"Person","name":"Pablo Nieto Pareja","sameAs":[config["github"],config["linkedin"]]}},ensure_ascii=False).replace("<","\\u003c")
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>AI LAB | {t("Robótica e inteligencia artificial","Open Robotics & Artificial Intelligence")}</title><meta name="description" content="{meta}"><link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="es" href="{site}es/"><link rel="alternate" hreflang="en" href="{site}en/"><link rel="alternate" hreflang="x-default" href="{site}es/"><meta property="og:title" content="AI LAB / Pablo Nieto Pareja"><meta property="og:description" content="{meta}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{site}images/social-{lang}.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="AI LAB / Orbital Engineering"><meta property="og:type" content="website"><meta property="og:locale" content="{t('es_ES','en_GB')}"><meta name="twitter:card" content="summary_large_image"><script type="application/ld+json">{structured}</script><link id="favicon" rel="icon" href="{base}brand/ai-lab-logo-red-black.svg" type="image/svg+xml" data-dark="{base}brand/ai-lab-logo-purple-white.svg"><link rel="preload" href="{base}fonts/space-grotesk.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{base}fonts/inter.woff2" as="font" type="font/woff2" crossorigin><script src="{base}theme.js"></script><link rel="stylesheet" href="{base}style.css"><script defer src="{base}app.js"></script><script defer src="{base}vendor/gsap.min.js"></script><script defer src="{base}vendor/ScrollTrigger.min.js"></script><script defer src="{base}vendor/SplitText.min.js"></script><script defer src="{base}assembly.js"></script><script defer src="{base}motion.js"></script></head><body data-lang="{lang}"><a class="skip" href="#main">{t("Ir al contenido","Skip to content")}</a>{body}</body></html>'

OUT.mkdir(exist_ok=True)
assets = {
    "style.css", "app.js", "theme.js", "motion.js", "assembly.js",
    "images/social-es.png", "images/social-en.png",
    *(f"brand/ai-lab-logo-{v}.svg" for v in ("purple-white", "red-black", "monochrome-black", "monochrome-white")),
    *(f"fonts/{name}{ext}" for name in ("inter", "space-grotesk", "ibm-plex-mono") for ext in (".woff2", "-OFL.txt")),
    "vendor/gsap.min.js", "vendor/ScrollTrigger.min.js", "vendor/SplitText.min.js", "vendor/GSAP-LICENSE.txt",
    "documents/ai-lab-es.pdf", "documents/ai-lab-en.pdf",
    *(f"images/{p['id']}.webp" for p in projects),
}
actual = {str(f.relative_to(ROOT / "public")).replace("\\", "/")
          for f in (ROOT / "public").rglob("*") if f.is_file()}
assert actual == assets, f"Public asset inventory mismatch: {actual ^ assets}"
for asset in assets:
    target = OUT / asset
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "public" / asset, target)
# Keep the original public URLs for existing links and cached social previews.
shutil.copyfile(OUT / "brand/ai-lab-logo-red-black.svg", OUT / "logo.svg")
shutil.copyfile(OUT / "images/social-es.png", OUT / "images/social.png")
for lang in ("es","en"):
    (OUT/lang).mkdir(exist_ok=True)
    (OUT/lang/"index.html").write_text(build(lang),encoding="utf-8")
(OUT/"index.html").write_text(f'<!doctype html><html lang="es"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={base}es/"><title>AI LAB</title><a href="{base}es/">Español</a> · <a href="{base}en/">English</a></html>',encoding="utf-8")
(OUT/"robots.txt").write_text(f'User-agent: *\nAllow: /\nSitemap: {site}sitemap.xml\n')
(OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{site}{l}/</loc></url>' for l in ("es","en"))+'</urlset>')

class LinkCheck(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, f"Duplicate ID: {attrs['id']}"
            self.ids.add(attrs["id"])
        self.links.extend(attrs[key] for key in ("href", "src") if key in attrs)

for lang in ("es", "en"):
    page = LinkCheck()
    page.feed((OUT / lang / "index.html").read_text(encoding="utf-8"))
    for link in page.links:
        assert link.strip(), "Empty link"
        if link.startswith("#"):
            assert link[1:] in page.ids, f"Missing section: {link}"
        elif link.startswith(base):
            assert (OUT / link[len(base):]).exists(), f"Missing resource: {link}"
print("Built Spanish and English pages.")

