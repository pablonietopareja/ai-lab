"""Build the bilingual static site with the Python standard library."""
import json
import shutil
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlparse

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
    def section(id, eyebrow, title, intro, content):
        return f'<section id="{id}" class="section"><div class="section-head"><p class="eyebrow">{eyebrow}</p><h2>{title}</h2><p>{intro}</p></div>{content}</section>'
    def link(url,label,cls=""):
        download = " download" if url.endswith(".pdf") else ""
        return f'<a class="{cls}" href="{escape(url,quote=True)}"{download}>{label}</a>'
    nav = [("about",t("Sobre mí","About")),("projects",t("Proyectos","Projects")),("lab",t("Laboratorio","Lab")),("hardware",t("Material","Hardware")),("progress",t("Progreso","Progress"))]
    priorities = {"high":t("Alta","High"),"medium":t("Media","Medium"),"secondary":t("Secundaria","Secondary")}
    categories = {"compute":t("Equipos","Computers"),"parts":t("Componentes","Components"),"network":t("Infraestructura","Infrastructure"),"accessories":t("Accesorios","Accessories")}
    states = {"searching":t("En búsqueda","Seeking"),"available":t("Disponible","Available"),"planned":t("Planificado","Planned"),"complete":t("Completado","Complete"),"building":t("En construcción","Building"),"operational":t("Operativo","Operational")}
    title = t("Robótica e IA. Hardware con segunda vida.","Robotics and AI. Hardware with a second life.")
    description = t("Un laboratorio personal para investigar, aprender y compartir conocimientos sobre robótica e inteligencia artificial mediante la reutilización de equipos informáticos.","A personal laboratory for exploring robotics and AI, sharing knowledge and giving computing hardware a second life.")
    dossier = base+"documents/ai-lab-"+lang+".pdf"
    body = f'<header class="header"><a class="brand" href="#home"><img src="{base}logo.svg" alt="" width="34" height="34"> AI LAB</a><nav aria-label="{t("Navegación","Navigation")}">'+''.join(link("#"+k,v) for k,v in nav)+f'</nav><div class="controls"><a id="language" href="{base}{other}/" hreflang="{other}">{other.upper()}</a><button type="button" id="theme" aria-label="{t("Cambiar modo de color","Toggle color theme")}">◐</button></div></header>'
    body += f'<main id="main"><section class="hero" id="home"><div><p class="eyebrow">{t("INICIATIVA INDEPENDIENTE · ALBACETE","INDEPENDENT INITIATIVE · ALBACETE")}</p><h1>{title}</h1><p class="lead">{description}</p><p class="byline">Pablo Nieto Pareja <span>{t("Ingeniero de robótica e industrial","Robotics and industrial engineer")}</span></p><div class="actions">{link("#lab",t("Explorar el proyecto","Explore the project"),"primary")}{link("#offer",t("Ofrecer material","Offer hardware"),"outline")}</div><div class="minor">{link(config["github"],"GitHub ↗")}{link(dossier,t("Descargar dosier ↓","Download dossier ↓"))}</div></div><figure class="hero-media"><img fetchpriority="high" src="{base}images/cell.webp" alt="{t("Simulación real de una célula robótica ABB","Actual ABB robot cell simulation")}" width="1400" height="850"><figcaption><span>AI LAB / {t("PORTFOLIO TÉCNICO","ENGINEERING PORTFOLIO")}</span><b>ABB RobotStudio · CODESYS</b></figcaption></figure></section>'
    body += section("about",t("PERSONA","PERSON"),t("Ingeniería, curiosidad y conocimiento abierto.","Engineering, curiosity and open knowledge."),"",f'<div class="about"><p>{t("Soy ingeniero de robótica e industrial, con formación de máster en Virtual Product Realization e Industry & Robotics. Trabajo en conectividad y automatización industrial. He investigado con ABB Robotics y RISE sobre fabricación aditiva y he estudiado planificación inteligente para la colaboración humano-robot.","I am a robotics and industrial engineer with master’s-level studies in Virtual Product Realization and Industry & Robotics. I work in industrial connectivity and automation. My research has included additive manufacturing with ABB Robotics and RISE, and intelligent planning for human–robot collaboration.")}</p><p>{t("Quiero seguir aprendiendo de forma autónoma y compartir experimentos reproducibles. Tengo reconocida una discapacidad superior al 33 % y actualmente no puedo asumir la inversión del laboratorio. El equipamiento retirado puede ayudarme a empezar.","I want to keep learning independently and share reproducible experiments. I have a recognized disability rating above 33% and currently cannot afford the investment in the lab. Retired computing equipment can help me get started.")}</p></div>')
    cards = ''.join(f'<article class="project"><a href="{config["github"]}/{p["repo"]}"><img loading="lazy" src="{base}images/{p["id"]}.webp" alt="{tr(p,"title")}" width="700" height="420"></a><div><p class="tech">{escape(p["tech"])}</p><h3>{tr(p,"title")}</h3><p>{tr(p,"description")}</p><p class="result">{tr(p,"result")}</p>{link(config["github"]+"/"+p["repo"],t("Ver código y demostración ↗","View code and demonstration ↗"))}</div></article>' for p in projects)
    cards += f'<article class="research-note"><p class="eyebrow">{t("INVESTIGACIÓN ACADÉMICA","ACADEMIC RESEARCH")}</p><h3>{t("Planificación humano-robot mediante MCTS","Human–robot planning with MCTS")}</h3><p>{t("En mi trabajo de fin de máster integré ABB RobotStudio con un planificador Python basado en Monte Carlo Tree Search y comparé su comportamiento con FIFO. En el par de simulaciones de seis horas documentado en la tesis, se obtuvieron 203 y 231 ensamblajes sin defectos respectivamente.","For my master’s thesis, I integrated ABB RobotStudio with a Python Monte Carlo Tree Search planner and compared it with FIFO. The documented pair of six-hour simulations produced 203 and 231 defect-free assemblies respectively.")}</p><div class="comparison" aria-label="{t("Resultados de simulación de la tesis","Thesis simulation results")}"><div><span>FIFO</span><meter aria-label="FIFO" min="0" max="231" value="203">203</meter><b>203</b></div><div><span>MCTS</span><meter aria-label="MCTS" min="0" max="231" value="231">231</meter><b>231</b></div></div>{link("https://urn.kb.se/resolve?urn=urn:nbn:se:his:diva-26785",t("Publicación de la tesis ↗","Thesis publication ↗"))}</article><article class="research-note"><p class="eyebrow">ABB ROBOTICS / RISE</p><h3>{t("Fabricación aditiva robotizada","Robotic additive manufacturing")}</h3><p>{t("Durante mis prácticas de investigación desarrollé flujos de fabricación aditiva mediante extrusión de pellets con ABB IRB 6700, RobotStudio y 3D Printing PowerPac. La metodología y los resultados se documentaron en mi trabajo de fin de grado publicado.","During my research internship, I developed pellet-extrusion additive manufacturing workflows using an ABB IRB 6700, RobotStudio and 3D Printing PowerPac. The methodology and findings were documented in my published bachelor’s thesis.")}</p>{link("https://urn.kb.se/resolve?urn=urn:nbn:se:his:diva-24035",t("Publicación de la tesis ↗","Thesis publication ↗"))}</article>'
    body += section("projects",t("TRABAJO REALIZADO","COMPLETED WORK"),t("Proyectos y experimentos","Projects and experiments"),t("Simulación industrial, autonomía y aprendizaje por refuerzo.","Industrial simulation, autonomy and reinforcement learning."),f'<div class="projects">{cards}</div>')
    research=[t("Deep Reinforcement Learning","Deep Reinforcement Learning"),t("Robótica humanoide y políticas de control","Humanoid robotics and control policies"),t("Simulación industrial y colaboración humano-robot","Industrial simulation and human–robot collaboration"),t("Modelos de IA abiertos ejecutados localmente","Open AI models running locally"),t("Sistemas multiagente y automatización","Multi-agent systems and automation"),t("Computación eficiente y reutilización","Efficient computing and reuse")]
    body += section("research",t("PRÓXIMOS PASOS","NEXT STEPS"),t("Qué quiero investigar","What I want to explore"),t("Líneas futuras de experimentación abierta.","Future directions for open experimentation."),'<ol class="research">'+''.join(f'<li>{escape(r)}</li>' for r in research)+'</ol><p class="tech">ROS 2 · Gazebo · MuJoCo · PyTorch · Docker · Linux · llama.cpp</p>')
    nodes=[t("Coordinación","Coordination"),t("Automatización","Automation"),t("Inferencia","Inference"),t("Documentos","Documents"),t("Pruebas","Testing")]
    architecture=f'<div class="architecture"><article><p class="eyebrow">01 / AI SERVER</p><h3>{t("Servidor modular","Modular server")}</h3><p>{t("Un primer mini PC, ampliable según el material disponible y la carga real.","One initial mini PC, expandable as hardware and workload permit.")}</p><div class="nodes">'+''.join(f'<span>{n}</span>' for n in nodes)+f'</div><p class="tech">Linux · Docker · Ethernet · {t("Monitorización energética","Energy monitoring")}</p></article><div class="connection">↔<small>Ethernet</small></div><article><p class="eyebrow">02 / ROBOTICS WORKSTATION</p><h3>{t("Estación de trabajo","Workstation")}</h3><p>{t("GPU dedicada, memoria ampliable y SSD para simulación, visión, diseño 3D y entrenamiento de agentes.","Dedicated GPU, expandable RAM and SSD for simulation, vision, 3D design and agent training.")}</p><div class="nodes"><span>ROS 2</span><span>RobotStudio</span><span>PyTorch</span></div></article></div>'
    body += section("lab",t("ARQUITECTURA PROPUESTA","PROPOSED ARCHITECTURE"),t("Dos sistemas, un laboratorio.","Two systems, one laboratory."),t("Infraestructura en construcción. Cada función puede compartir equipo hasta que exista una necesidad real de ampliación.","Infrastructure in development. Roles can share hardware until there is a measured need to expand."),architecture)
    rows=''.join(f'<tr data-priority="{h["priority"]}"><th scope="row">{tr(h,"name")}<small>{categories[h["category"]]}</small></th><td>{priorities[h["priority"]]}</td><td>{h["available"]} / {h["target"] if h["target"] is not None else "—"}<small>{states[h["status"]]}</small></td><td>{tr(h,"purpose")}<small>{escape(h["compatibility"])}</small></td><td><a class="offer-link" data-item="{h["id"]}" href="#offer">{t("Ofrecer","Offer")} ↗</a></td></tr>' for h in hardware)
    table=f'<label for="filter">{t("Filtrar por prioridad","Filter by priority")}</label> <select id="filter"><option value="all">{t("Todas","All")}</option>'+''.join(f'<option value="{k}">{v}</option>' for k,v in priorities.items())+f'</select><div class="table-wrap"><table><thead><tr><th>{t("Material","Hardware")}</th><th>{t("Prioridad","Priority")}</th><th>{t("Confirmado / objetivo","Confirmed / target")}</th><th>{t("Utilidad / compatibilidad","Purpose / compatibility")}</th><th>{t("Colaborar","Contribute")}</th></tr></thead><tbody>{rows}</tbody></table></div>'
    body += section("hardware",t("INVENTARIO PÚBLICO","PUBLIC INVENTORY"),t("Una pieza puede marcar la diferencia.","One useful part can make a difference."),t("Preferiblemente equipos de 2022 en adelante. También acepto equipos anteriores útiles, incompletos, sin almacenamiento o sin sistema operativo.","Preferably equipment from 2022 onwards. Older useful, incomplete or diskless systems and equipment without an operating system are welcome."),table)
    counts = ''.join(f'<div><strong>{sum(h["available"] for h in hardware if h["category"] == key)}</strong><span>{label}</span></div>' for key,label in categories.items())
    progress=''.join(f'<li><span>{tr(m,"title")}</span><b class="{m["status"]}">{states[m["status"]]}</b></li>' for m in milestones)
    body += section("progress",t("ESTADO DEL LABORATORIO","LAB STATUS"),t("Progreso documentado","Documented progress"),t("Dispongo de un portátil ASUS Zenbook, un monitor curvo y un móvil como posible interfaz. Son equipos propios. No hay material recibido confirmado.","I have an ASUS Zenbook laptop, a curved monitor and a phone as a potential interface. These are my own devices. No hardware receipt has been confirmed."),f'<div class="category-progress" aria-label="{t("Componentes confirmados por categoría","Confirmed components by category")}">{counts}</div><ul class="milestones">{progress}</ul>')
    body += section("journal",t("DIARIO","JOURNAL"),t("El cuaderno de AI LAB","The AI LAB notebook"),"",''.join(f'<article class="journal"><time datetime="{u["date"]}">{u["date"]}</time><h3>{tr(u,"title")}</h3><p>{tr(u,"body")}</p></article>' for u in updates))
    fields=[("name",t("Nombre (opcional)","Name (optional)")),("organization",t("Empresa o entidad (opcional)","Organization (optional)")),("model",t("Marca y modelo","Make and model")),("quantity",t("Cantidad","Quantity")),("condition",t("Estado del equipo","Condition")),("location",t("Localidad","Location"))]
    inputs=''.join(f'<label>{label}<input name="{key}" {"type=number min=1 value=1" if key=="quantity" else "type=text"}></label>' for key,label in fields)
    options=''.join(f'<option value="{h["id"]}">{tr(h,"name")}</option>' for h in hardware)
    form=f'<form id="offer-form" data-email="{config["email"]}" data-subject="{t("Oferta de material para AI LAB","Hardware offer for AI LAB")}"><label>{t("Tipo de material","Hardware type")}<select name="item">{options}<option value="other">{t("Otro","Other")}</option></select></label>{inputs}<label class="wide">{t("Información adicional","Additional information")}<textarea name="details" rows="4"></textarea></label><div class="wide actions"><button class="primary" type="submit">{t("Preparar correo","Prepare email")}</button><button class="outline" type="button" id="copy">{t("Copiar mensaje","Copy message")}</button></div><label class="wide">{t("Mensaje para revisar","Message to review")}<textarea id="preview" rows="6" readonly></textarea></label><p class="wide" role="status" id="status"></p></form>'
    body += section("offer",t("COLABORAR","CONTRIBUTE"),t("Ofrecer material","Offer hardware"),t("Busco cesiones gratuitas y definitivas de material físico. Puedo coordinar la entrega en Albacete, firmar un recibo, seguir procedimientos administrativos y compartir avances.","I seek free, permanent transfers of physical equipment. I can coordinate delivery in Albacete, sign a receipt, follow administrative procedures and share progress."),f'<div class="contact-grid"><div><h3>{t("¿Tienes algún equipo que ya no usas?","Have equipment you no longer use?")}</h3><p>{t("Rellena el formulario para preparar un correo y revisarlo en tu aplicación habitual. También puedes copiar el mensaje y la dirección.","Fill out the form to prepare an email and review it in your usual application. You can also copy the message and address.")}</p>{link("mailto:"+config["email"],config["email"])}</div>{form}</div>')
    faq=[(t("¿Qué es AI LAB?","What is AI LAB?"),description),(t("¿Quién está detrás?","Who is behind it?"),t("Pablo Nieto Pareja, ingeniero de robótica e industrial.","Pablo Nieto Pareja, robotics and industrial engineer.")),(t("¿Qué material puedo ofrecer?","What can I offer?"),t("Equipos informáticos y componentes útiles, incluso una sola pieza.","Useful computers and components, even a single part.")),(t("¿Aceptas equipos incompletos o sin disco?","Do you accept incomplete or diskless equipment?"),t("Sí, especialmente si pueden reutilizarse o repararse.","Yes, especially if they can be reused or repaired.")),(t("¿Dónde está el laboratorio?","Where is the lab?"),"Albacete, España." if not i else "Albacete, Spain."),(t("¿Se puede formalizar la cesión?","Can the transfer be formalized?"),t("Sí, puedo firmar un recibo y seguir el procedimiento de la entidad.","Yes, I can sign a receipt and follow the organization's procedures.")),(t("¿Qué ocurre con los datos anteriores?","What about previous owners' data?"),t("Entrega los equipos sin datos personales o empresariales. Puedes retirar las unidades de almacenamiento previamente.","Please supply hardware free of personal or business data. Storage drives can be removed beforehand.")),(t("¿Dónde se publicarán los resultados?","Where will results be published?"),t("En GitHub y en el diario de esta web.","On GitHub and in this website’s journal."))]
    body += section("faq","FAQ",t("Preguntas frecuentes","Frequently asked questions"),"",''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faq))
    if config["funding"]["enabled"]:
        body += section("funding","",t("Aportaciones","Contributions"),"",''.join(link(x["url"],x["label"][i]) for x in config["funding"]["links"]))
    body += f'</main><footer><div><b>AI LAB — Pablo Nieto Pareja</b><p>Albacete, {t("España","Spain")}</p></div><div>{link(config["github"],"GitHub")} {link(config["linkedin"],"LinkedIn")} {link("mailto:"+config["email"],t("Correo","Email"))} {link(dossier,t("Dosier","Dossier"))} {link(config["repository"],t("Repositorio web","Website repository"))}</div><p>{t("Privacidad: web estática sin seguimiento ni cookies. El modo de color se guarda en tu navegador. El formulario prepara el correo localmente y no transmite datos a un servidor.","Privacy: static site without tracking or cookies. Your color preference is stored in your browser. The form prepares email locally and does not transmit data to a server.")}</p></footer>'
    meta=escape(description,quote=True)
    canonical=site+lang+"/"
    structured=json.dumps({"@context":"https://schema.org","@type":"WebSite","name":"AI LAB","url":canonical,"inLanguage":lang,"description":description,"creator":{"@type":"Person","name":"Pablo Nieto Pareja","sameAs":[config["github"],config["linkedin"]]}},ensure_ascii=False).replace("<","\\u003c")
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI LAB — {t("Robótica e inteligencia artificial","Open Robotics & Artificial Intelligence")}</title><meta name="description" content="{meta}"><link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="es" href="{site}es/"><link rel="alternate" hreflang="en" href="{site}en/"><link rel="alternate" hreflang="x-default" href="{site}es/"><meta property="og:title" content="AI LAB — Pablo Nieto Pareja"><meta property="og:description" content="{meta}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{site}images/social.png"><meta property="og:type" content="website"><meta property="og:locale" content="{t('es_ES','en_GB')}"><meta name="twitter:card" content="summary_large_image"><script type="application/ld+json">{structured}</script><link rel="icon" href="{base}logo.svg" type="image/svg+xml"><link rel="stylesheet" href="{base}style.css"><script defer src="{base}app.js"></script></head><body data-lang="{lang}"><a class="skip" href="#main">{t("Ir al contenido","Skip to content")}</a>{body}</body></html>'

OUT.mkdir(exist_ok=True)
assets = {
    "style.css", "app.js", "logo.svg", "images/social.png",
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

