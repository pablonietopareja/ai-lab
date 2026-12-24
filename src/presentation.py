"""Shared editorial markup for the static AI LAB pages."""
from html import escape
from pathlib import Path

FIGURES = Path(__file__).with_name("figures")
ICONS = {
    "arrow": '<path d="M4 8h8m-3-3 3 3-3 3"/>',
    "external": '<path d="M5 11 11 5M6 5h5v5"/>',
    "download": '<path d="M8 3v7m-3-3 3 3 3-3M4 13h8"/>',
    "theme": '<circle cx="8" cy="8" r="5.5"/><path d="M8 2.5a5.5 5.5 0 0 1 0 11Z" fill="currentColor" stroke="none"/>',
    "menu": '<path d="M3 5h10M3 11h10"/>',
}


def icon(name):
    return ('<svg class="icon" aria-hidden="true" focusable="false" width="16" height="16" '
            'viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def figure(name):
    return (FIGURES / f"{name}.svg").read_text(encoding="utf-8")


def logo(base, cls=""):
    def img(variant, theme):
        return (f'<img class="logo-{theme}" src="{base}brand/ai-lab-logo-{variant}.svg" '
                'alt="" width="44" height="44">')
    return f'<span class="logo-pair {cls}">{img("monochrome-black", "light")}{img("purple-white", "dark")}</span>'


def inventory(hardware, t, tr, categories, priorities, states):
    columns = [
        t("Material", "Hardware"), t("Prioridad", "Priority"),
        t("Confirmado / objetivo", "Confirmed / target"),
        t("Utilidad / compatibilidad", "Purpose / compatibility"),
        t("Colaborar", "Contribute"),
    ]
    def select(id, label, options):
        tickets = "".join(f'<option value="{key}">{item}</option>' for key, item in options.items())
        return (f'<label>{label}<select id="{id}"><option value="all">'
                f'{t("Todos", "All")}</option>{tickets}</select></label>')

    controls = f'''
    <form class="inventory-controls" id="inventory-controls" hidden role="search"
          aria-label="{t("Buscar en el inventario", "Search inventory")}">
      <label>{t("Buscar material", "Search hardware")}
        <input id="inventory-search" type="search" placeholder="{t("Ej. memoria, SSD", "e.g. memory, SSD")}">
      </label>
      {select("category-filter", t("Categoría", "Category"), categories)}
      {select("filter", t("Prioridad", "Priority"), priorities)}
      {select("state-filter", t("Estado", "Status"), states)}
      <button type="reset" class="text-button">{t("Restablecer", "Reset")}</button>
    </form>
    <p id="inventory-count" class="technical" role="status" hidden></p>
    '''
    rows = []
    for item in hardware:
        key = escape(item["id"], quote=True)
        name = tr(item, "name")
        category, priority, state = (item[field] for field in ("category", "priority", "status"))
        target = item["target"] if item["target"] is not None else t("Sin objetivo", "No target")
        rows.append(f'''
        <tr role="row" data-priority="{priority}" data-category="{category}" data-state="{state}">
          <th role="rowheader" scope="row"><strong class="item-name">{name}</strong><small>{categories[category]}</small></th>
          <td role="cell"><span class="cell-label">{columns[1]}</span><span class="priority priority-{priority}">{priorities[priority]}</span></td>
          <td role="cell"><span class="cell-label">{columns[2]}</span><strong class="technical">{item["available"]} / {target}</strong><small>{states[state]}</small></td>
          <td role="cell"><span class="cell-label">{columns[3]}</span>{tr(item,"purpose")}<small>{escape(item["compatibility"]).replace(" · ", " / ")}</small></td>
          <td role="cell"><a class="offer-link" data-item="{key}" href="#offer"
            aria-label="{t("Ofrecer", "Offer")} {name}">{t("Ofrecer", "Offer")}{icon("arrow")}</a></td>
        </tr>''')
    heads = "".join(f'<th role="columnheader" scope="col">{column}</th>' for column in columns)
    return (f'{controls}<div class="table-wrap"><table role="table" aria-label="{t("Inventario de material", "Hardware inventory")}">'
            f'<thead role="rowgroup"><tr role="row">{heads}</tr></thead><tbody role="rowgroup">{"".join(rows)}</tbody></table></div>'
            f'<p class="empty" id="inventory-empty" hidden>{t("No hay material que coincida con los filtros.", "No hardware matches these filters.")}</p>')
