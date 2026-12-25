"""Isometric line drawings. Coordinates describe placement, not hardware dimensions."""
from dataclasses import dataclass
from math import sqrt


@dataclass(frozen=True)
class Part:
    key: str
    art: str
    anchor: tuple
    slide: tuple = (0, 0, 0)
    delay: float = 0
    category: str = "hardware"
    release: tuple | None = None

    @property
    def exploded(self):
        return tuple(a + b for a, b in zip(self.anchor, self.slide))


def project(point):
    x, y, z = point
    return ((x - y) * sqrt(3) / 2, (x + y) / 2 - z)


def points(vertices):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in map(project, vertices))


def face(vertices, kind):
    return f'<polygon class="{kind}" points="{points(vertices)}"/>'


def line(*vertices, kind="detail"):
    return f'<polyline class="{kind}" points="{points(vertices)}"/>'


def dot(point, radius=2, kind="fastener"):
    x, y = project(point)
    return f'<circle class="{kind}" cx="{x:.2f}" cy="{y:.2f}" r="{radius}"/>'


def block(x, y, z, width, depth, height, kind=""):
    """Faces facing the viewer use the same projection in every assembly."""
    a, b, c = x + width, y + depth, z + height
    return f'<g class="solid {kind}">' + "".join((
        face(((a, y, z), (a, b, z), (a, b, c), (a, y, c)), "plane right"),
        face(((x, b, z), (a, b, z), (a, b, c), (x, b, c)), "plane front"),
        face(((x, y, c), (a, y, c), (a, b, c), (x, b, c)), "plane top"),
    )) + '</g>'


def ports(x, y, z, count, width=8, height=5, step=12):
    return "".join(face(((p, y, z), (p+width, y, z), (p+width, y, z+height), (p, y, z+height)), "socket")
                   for p in (x + v * step for v in range(count)))


def extrusion(x, y, z, width, depth, height):
    art = block(x, y, z, width, depth, height, "rail")
    if height > width and height > depth:
        return art + line((x+width/2, y+depth+.1, z+4), (x+width/2, y+depth+.1, z+height-4))
    if width > depth:
        return art + line((x+4, y+depth+.1, z+height/2), (x+width-4, y+depth+.1, z+height/2))
    return art + line((x+width+.1, y+4, z+height/2), (x+width+.1, y+depth-4, z+height/2))


def travel(anchor, x, y, level):
    """Set a spatial extraction and clear the neighbouring row using Z."""
    return x, y, (anchor[0] + x + anchor[1] + y) / 2 - anchor[2] - level


def rack_frame(front):
    # The four sides are removed perpendicular to their own extrusion.
    rails = (
        ("rear", (-68, -49, 136, 8), (0, -35)),
        ("right", (60, -41, 8, 83), (215, 0)),
        ("left", (-68, -41, 8, 83), (-34, 0)),
        ("front", (-60, 42, 120, 8), (0, 208)),
    )
    posts = (
        ("rear-left", -68, -49, -175, 160, -80, (-18, 0, 0)),
        ("rear-right", 60, -49, 104, -99, -32, (0, -18, 0)),
        ("front-left", -68, 42, -98, 101, -32, (0, 18, 0)),
        ("front-right", 60, 42, 175, -159, -80, (18, 0, 0)),
    )
    pieces = []
    for side, (x, y, w, d), (dx, dy) in rails:
        if (side == "front") != front:
            continue
        for level, z, shelf in ((302, 0, "base"), (-238, 192, "top")):
            anchor = (x+w/2, y+d/2, z+4)
            lift = 12 if shelf == "top" else -12
            pieces.append(Part(f"{shelf}-{side}", extrusion(x,y,z,w,d,8), anchor,
                               travel(anchor,dx,dy,level), .42 if shelf=="top" else .48,
                               "structure", (0,0,lift)))
    for index, (key,x,y,dx,dy,level,release) in enumerate(posts):
        if key.startswith("front") != front:
            continue
        anchor = (x+4,y+4,100)
        pieces.append(Part(f"post-{key}",extrusion(x,y,0,8,8,200),anchor,
                           travel(anchor,dx,dy,level),.55+index*.026,"structure",release))
    if front:
        for index,x in enumerate((-64,64),1):
            # Two removable plates stand in for the corner connections.
            anchor = (x,51,193)
            art = block(x-6,50.2,187,12,2,12,"rail") + dot((x,52.4,193),2.1)
            offset = (-125,15) if x < 0 else (262,-25)
            pieces.append(Part(f"joint-{index:02}",art,anchor,travel(anchor,*offset,-175),
                               .61,"structure",(0,14,0)))
    return pieces


def rack():
    pieces = rack_frame(front=False)
    anchor = (-12,-19,16)
    pdu = block(-53,-28,9,83,18,14,"power") + ports(-45,-9.8,13,5,8,7,13)
    pieces.append(Part("pdu",pdu,anchor,travel(anchor,67,0,237),.13,"hardware",(18,0,0)))
    adapters = "".join(block(x,9,9,19,23,10,"power") for x in (-50,-26,-2,22))
    anchor = (-5,22,14)
    pieces.append(Part("adapters",adapters,anchor,travel(anchor,0,106,237),.18,"hardware",(0,17,0)))
    for index, z in enumerate((38,72,106,140), 1):
        level = 178 - (index - 1) * 88
        tray = block(-61,-39,z,122,80,4,"tray")
        tray += "".join(dot((x,39,z+4.1),1.4) for x in (-55,55))
        anchor = (0,1,z+2)
        pieces.append(Part(f"tray-{index:02}",tray,anchor,travel(anchor,0,-135,level),
                           .25+(4-index)*.026,"structure",(0,-16,0)))
        node = block(-44,-28,z+4,88,60,15,"compute")
        node += ports(-35,32.2,z+9,4,7,5,11) + dot((35,32.2,z+12),2,"indicator")
        node += "".join(line((44.1,y,z+9),(44.1,y,z+15)) for y in range(-19,26,5))
        node += line((-32,-14,z+19.2),(32,-14,z+19.2),(32,15,z+19.2),kind="seam")
        anchor = (0,2,z+11)
        pieces.append(Part(f"pc-{index:02}",node,anchor,travel(anchor,0,130,level),
                           .04+(4-index)*.032,"hardware",(0,22,3)))
    anchor = (0,-8,179)
    switch = block(-55,-27,174,108,38,12,"network") + ports(-47,11.2,178,8,8,5,11)
    pieces.append(Part("switch",switch,anchor,travel(anchor,64,78,-166),0,"hardware",(0,20,5)))
    anchor = (0,-8,172)
    tray = block(-60,-32,171,120,48,3,"tray")
    pieces.append(Part("switch-tray",tray,anchor,travel(anchor,0,-225,-161),
                       .28,"structure",(0,-18,0)))
    anchor = (42,-21,13)
    pi = block(28,-31,9,28,21,3,"optional")
    pi += block(35,-25,12,9,9,2,"compute") + ports(31,-9.8,13,2,6,3,11)
    pieces.append(Part("pi",pi,anchor,travel(anchor,162,0,238),.21,"hardware",(17,0,0)))
    pieces.extend(rack_frame(front=True))
    cables = ""
    for index, z in enumerate((50,84,118,152)):
        x = 26 + index*5
        cables += line((-35,32,z),(-35,37,z),(x,37,z),(x,37,181),(x,11,181),kind="etherline")
        cables += line((35,32,z),(52,38,z),(52,38,17),(25-index*12,32,14),kind="powerline")
    return pieces, cables


def workstation():
    pieces = []

    def add(key, art, anchor, offset, level, delay, release, category="hardware"):
        pieces.append(Part(key,art,anchor,travel(anchor,*offset,level),delay,category,release))

    add("opposite-panel",block(-64,-38,7,128,4,183,"tray"),(0,-36,99),(72,-145),-9,.05,(0,-22,0),"structure")
    add("base-panel",block(-64,-36,0,128,72,7,"rail"),(0,0,4),(30,-85),285,.27,(0,0,-16),"structure")
    add("top-panel",block(-64,-36,190,128,72,7,"rail"),(0,0,194),(-60,45),-237,.07,(0,0,18),"structure")
    rear = block(-64,-34,7,6,68,181,"rail")
    rear += "".join(line((-57.8,y,42),(-57.8,y,168)) for y in (-25,24))
    add("rear-frame",rear,(-61,0,99),(-254,64),32,.23,(-20,0,0),"structure")
    front = block(64,-36,7,5,72,181,"rail")
    front += "".join(line((69.2,-28,z),(69.2,26,z)) for z in range(35,172,8))
    add("front-panel",front,(67,0,99),(222,-82),30,.02,(24,0,0),"structure")
    for prefix,z,level in (("upper",181,-235),("lower",8,259)):
        for side,y,dx,dy in (("far",-30,0,-255),("near",25,-225,0)):
            dx += -36 if prefix == "upper" and side == "near" else 0
            dy += 125 if prefix == "upper" and side == "far" else 0
            anchor = (1,y+2.5,z+3.5)
            add(f"chassis-{prefix}-{side}",extrusion(-58,y,z,118,5,7),anchor,
                (dx,dy),level,.30,(0,0,14 if prefix == "upper" else -14),"structure")
    tray = block(-53,-31,35,107,4,145,"tray")
    tray += "".join(dot((x,-26.8,z),2) for x in (-46,47) for z in (43,173))
    add("board-tray",tray,(0,-28,108),(0,130),5,.32,(0,17,0),"structure")
    board = block(-51,-26,45,103,4,130,"compute")
    board += "".join(dot((x,-21.8,z),2) for x in (-45,47) for z in (51,166))
    board += "".join(line((-45,-21.8,z),(44,-21.8,z),kind="seam") for z in (60,76,105))
    add("board",board,(0,-24,110),(5,-28),0,.41,(0,19,0))
    processor = block(-25,-22,127,23,5,24,"compute")
    add("cpu",processor,(-13,-19,139),(18,58),-131,.55,(0,20,0))
    cooling = block(-29,-16,124,30,18,32,"rail")
    cooling += "".join(line((x,2.2,127),(x,2.2,153)) for x in range(-26,0,4))
    cooling += dot((-14,2.3,140),8,"fan")
    add("cooling",cooling,(-12,-7,139),(-2,165),-141,.51,(0,25,0))
    memory = "".join(block(x,-19,116,7,12,46,"optional") for x in (13,24))
    memory += "".join(line((x,-6.8,z),(x+5,-6.8,z)) for x in (14,25) for z in range(122,156,7))
    add("ram",memory,(22,-12,139),(124,20),-129,.53,(0,23,0))
    gpu = block(-45,-21,77,91,42,13,"compute")
    gpu += "".join(dot((x,21.2,84),4,"fan") for x in (-22,0,22))
    gpu += ports(-40,21.3,80,2,6,4,10)
    add("gpu",gpu,(0,0,83),(0,142),145,.44,(0,32,0))
    ssd = block(17,-19,49,26,7,13,"optional") + dot((39,-11.8,55),1.5)
    add("ssd",ssd,(30,-15,56),(40,25),124,.57,(0,20,0))
    psu = block(-50,-24,8,56,54,30,"power")
    psu += "".join(line((x,30.2,13),(x,30.2,32)) for x in range(-42,-3,5))
    psu += ports(-19,30.3,18,1,13,9)
    add("psu",psu,(-22,3,23),(154,0),176,.47,(26,0,0))
    panel = block(-64,34,8,128,4,181,"side-panel")
    panel += face(((-55,38.2,19),(56,38.2,19),(56,38.2,179),(-55,38.2,179)),"panel-rim")
    panel += "".join(dot((x,38.3,z),2.3) for x in (-60,60) for z in (13,183))
    add("panel",panel,(0,36,99),(-12,218),-30,0,(0,27,0),"structure")
    # Opaque exterior planes sit in front of the internal components when closed.
    shell = ("front-panel", "top-panel", "panel")
    by_key = {part.key: part for part in pieces}
    return [part for part in pieces if part.key not in shell] + [by_key[key] for key in shell], ""


VIEWBOX = (-378, -295, 756, 656)
ASSEMBLED_CAMERA = "translate(0 167) scale(1.65)"
EXPLODED_CAMERA = "translate(0 0) scale(1)"


def drawing(parts, cables):
    guides = []
    items = []
    for part in parts:
        dx, dy = project(part.slide)
        rx, ry = project(part.release or part.slide)
        guides.append(f'<g data-guide="{part.key}">' + line(part.anchor,part.exploded,kind="guide")
                      + dot(part.anchor,1.8,"guide-anchor") + "</g>")
        classes = ' class="structural"' if part.category == "structure" else ''
        items.append(f'<g data-part="{part.key}" data-x="{dx:.2f}" data-y="{dy:.2f}" '
                     f'data-release-x="{rx:.2f}" data-release-y="{ry:.2f}" data-delay="{part.delay:.3f}" '
                     f'transform="translate(0 0)"{classes}>{part.art}</g>')
    grid = "".join(line((i,-88,0),(i,88,0),kind="grid-line")+line((-88,i,0),(88,i,0),kind="grid-line") for i in range(-80,81,16))
    box = " ".join(map(str,VIEWBOX))
    return (f'<svg class="mechanical-svg" viewBox="{box}" aria-hidden="true" focusable="false">'
            f'<g data-camera data-open-transform="{EXPLODED_CAMERA}" transform="{ASSEMBLED_CAMERA}">'
            + f'<g class="assembly-grid">{grid}</g><g class="assembly-guides">{"".join(guides)}</g>'
            + "".join(items) + f'<g class="assembly-cables">{cables}</g></g></svg>')
