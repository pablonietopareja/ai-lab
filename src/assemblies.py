"""Bilingual inspection controls and shared assembly markup."""
from html import escape

from src.mechanics import drawing, rack, workstation


RACK = {
    "frame": ("Bastidor de aluminio", "Aluminium frame",
              "Montantes ranurados y travesaños sostienen las bandejas y dejan el conjunto abierto.",
              "Slotted uprights and crossbars support the shelves and keep the assembly open."),
    "switch": ("Switch Ethernet", "Ethernet switch",
               "Interconecta los nodos por cable y enlaza el rack con la red local.",
               "Connects the nodes by cable and links the rack to the local network."),
    "pdu": ("Distribución eléctrica", "Power distribution",
            "La regleta distribuye la alimentación a los adaptadores compatibles de cada equipo.",
            "The power strip supplies each computer through its compatible adapter."),
    "adapters": ("Adaptadores de corriente", "Power adapters",
                 "Cada mini PC conserva un adaptador apropiado para sus requisitos eléctricos.",
                 "Each mini PC retains an adapter appropriate to its electrical requirements."),
    "pi": ("Raspberry Pi (opcional)", "Raspberry Pi (optional)",
           "Posible ampliación para servicios auxiliares si se dispone del módulo.",
           "A possible expansion for support services if the module becomes available."),
}

for index in range(1,5):
    n = f"{index:02}"
    RACK[f"pc-{n}"] = (
        f"Mini PC {n}", f"Mini PC {n}",
        "Nodo conceptual para servicios locales, contenedores o pruebas. La ampliación depende del material disponible.",
        "Conceptual node for local services, containers or testing. Expansion depends on available equipment.",
    )
    RACK[f"tray-{n}"] = (
        f"Bandeja {n}", f"Shelf {n}",
        "Soporte horizontal que mantiene accesibles los conectores y deja espacio de ventilación.",
        "Horizontal support that leaves connectors accessible and allows space for ventilation.",
    )

STATION = {
    "chassis": ("Chasis", "Chassis", "Estructura que sostiene la placa, la fuente y el panel lateral.", "Structure supporting the board, power supply and side panel."),
    "panel": ("Panel lateral", "Side panel", "Se retira para acceder a las piezas internas.", "Removes to provide access to the internal parts."),
    "board": ("Placa base", "Motherboard", "Soporta el procesador, la memoria y las conexiones de expansión.", "Supports the processor, memory and expansion connections."),
    "cpu": ("Procesador", "Processor", "Ejecuta el sistema y las cargas de propósito general.", "Runs the system and general-purpose workloads."),
    "cooling": ("Refrigeración", "Cooling", "Disipador y ventilador para evacuar calor del procesador.", "Heatsink and fan remove heat from the processor."),
    "ram": ("Memoria RAM", "RAM", "Memoria de trabajo ampliable si la plataforma lo permite.", "Working memory, expandable if the platform permits."),
    "gpu": ("Tarjeta gráfica", "Graphics card", "Aceleración propuesta para simulación, visión y entrenamiento.", "Proposed acceleration for simulation, vision and training."),
    "ssd": ("Almacenamiento SSD", "SSD storage", "Almacena el sistema, escenas de simulación, modelos y resultados.", "Stores the system, simulation scenes, models and results."),
    "psu": ("Fuente de alimentación", "Power supply", "Alimenta los componentes internos desde el compartimento inferior.", "Supplies the internal components from the lower bay."),
}


def assembly(kind, instance, t):
    parts, cables = rack() if kind == "server" else workstation()
    catalog = RACK if kind == "server" else STATION
    assert {part.key for part in parts} == catalog.keys()
    options = "".join(
        f'<option value="{key}" data-description="{escape(t(es_description, en_description), quote=True)}">'
        f'{escape(t(es_name, en_name))}</option>'
        for key,(es_name,en_name,es_description,en_description) in catalog.items()
    )
    name = "AI Server" if kind == "server" else "Robotics Workstation"
    heading = "h2" if instance == "hero-server" else "h3"
    description = t(
        "Propuesta ampliable. El plan comienza con un mini PC. El plano ilustra cuatro nodos con bandejas, red y alimentación.",
        "Expandable proposal. The plan begins with one mini PC. The drawing illustrates four nodes with shelves, networking and power.",
    ) if kind == "server" else t(
        "Torre propuesta con placa base, tarjeta gráfica y panel lateral extraíble. Los componentes ilustrados son conceptuales.",
        "Proposed tower with a motherboard, graphics card and removable side panel. The components shown are conceptual.",
    )
    return f'''
    <section class="assembly" data-assembly="{kind}" data-state="assembled" aria-labelledby="{instance}-name">
      <div class="assembly-heading">
        <{heading} id="{instance}-name">{name}</{heading}>
        <span class="technical" data-view data-assembled="{t("Montado","Assembled")}" data-exploded="{t("Desmontado","Exploded")}">{t("Montado","Assembled")}</span>
      </div>
      <div class="assembly-stage">{drawing(parts,cables)}</div>
      <div class="assembly-controls">
        <div class="assembly-actions">
          <button type="button" class="outline" data-explode aria-pressed="false">{t("Desmontar","Explode")}</button>
          <button type="button" class="outline" data-mount>{t("Montar","Assemble")}</button>
        </div>
        <label for="{instance}-parts" class="sr-only">{t("Inspeccionar componente","Inspect component")} · {name}</label>
        <select id="{instance}-parts" data-inspect>
          <option value="">{t("Inspeccionar pieza","Inspect part")}</option>{options}
        </select>
      </div>
      <div class="assembly-note" aria-live="polite" aria-atomic="true">
        <strong data-part-name hidden></strong>
        <p data-part-description>{description}</p>
      </div>
    </section>
    '''
