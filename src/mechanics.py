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


def rack():
    rear = "".join(extrusion(x, -49, 0, 8, 8, 200) for x in (-68, 60))
    rear += "".join(extrusion(-68, -49, z, 136, 8, 8) for z in (0, 192))
    rear += "".join(extrusion(x, -41, z, 8, 83, 8) for x in (-68, 60) for z in (0, 192))
    front = "".join(extrusion(x, 42, 0, 8, 8, 200) for x in (-68, 60))
    front += "".join(extrusion(-60, 42, z, 120, 8, 8) for z in (0, 192))
    front += "".join(dot((x, 50.2, z), 1.8) for x in (-64, 64) for z in (5, 195))
    pieces = [Part("frame", rear, (0, 0, 0))]
    pdu = block(-53,-28,9,83,18,14,"power")
    pdu += ports(-45,-9.8,13,5,8,7,13)
    pieces.append(Part("pdu", pdu, (-12, -10, 17), (52,0,0), .23))
    adapters = "".join(block(x,9,9,19,23,10,"power") for x in (-50,-26,-2,22))
    adapters += "".join(line((x+10,9,14),(x+10,0,14),(x+10,-10,16),kind="powerline") for x in (-50,-26,-2,22))
    pieces.append(Part("adapters", adapters, (-5,33,12),(0,56,0),.26))
    for index, z in enumerate((38,72,106,140), 1):
        art = block(-61,-39,z,122,80,4,"tray")
        art += "".join(dot((x,39,z+4.1),1.4) for x in (-55,55))
        timing = .18 - index*.035
        pieces.append(Part(f"tray-{index:02}", art,(0,40,z+3),(0,41,0), timing+.055))
        art = block(-44,-28,z+4,88,60,15,"compute")
        art += ports(-35,32.2,z+9,4,7,5,11) + dot((35,32.2,z+12),2,"indicator")
        art += "".join(line((44.1,y,z+9),(44.1,y,z+15)) for y in range(-19,26,5))
        art += line((-32,-14,z+19.2),(32,-14,z+19.2),(32,15,z+19.2),kind="seam")
        pieces.append(Part(f"pc-{index:02}",art,(0,32,z+12),(0,81,6),timing))
    switch = block(-60,-32,171,120,48,3,"tray")
    switch += block(-55,-27,174,108,38,12,"network") + ports(-47,11.2,178,8,8,5,11)
    pieces.append(Part("switch",switch,(0,12,181),(0,109,14),0))
    board = block(28,-31,9,28,21,3,"optional")
    board += block(35,-25,12,9,9,2,"compute") + ports(31,-9.8,13,2,6,3,11)
    pieces.append(Part("pi",board,(39,-10,13),(65,0,0),.32))
    pieces.append(Part("frame", front, (0, 0, 0)))
    cables = ""
    for index, z in enumerate((50,84,118,152)):
        x = 26 + index*5
        cables += line((-35,32,z),(-35,37,z),(x,37,z),(x,37,181),(x,11,181),kind="etherline")
        cables += line((35,32,z),(52,38,z),(52,38,17),(25-index*12,32,14),kind="powerline")
    return pieces, cables


def workstation():
    pieces = []
    chassis = block(-64,-36,0,128,72,7,"rail") + block(-64,-36,190,128,72,7,"rail")
    chassis += block(-64,-36,7,128,5,183,"tray")
    chassis += block(57,-31,7,7,67,183,"rail")
    chassis += block(-64,-31,7,7,67,183,"rail")
    chassis += block(64,-36,7,5,72,181,"rail")
    chassis += "".join(line((69.2,-28,z),(69.2,26,z)) for z in range(35,172,8))
    chassis += "".join(dot((x,y,7.1),2) for x in (-57,57) for y in (-29,29))
    pieces.append(Part("chassis",chassis,(0,0,0)))
    board = block(-51,-26,45,103,4,130,"compute")
    board += "".join(dot((x,-21.8,z),2) for x in (-45,47) for z in (51,166))
    board += "".join(line((-45,-21.8,z),(44,-21.8,z),kind="seam") for z in (60,76,105))
    pieces.append(Part("board",board,(33,-22,99),(0,32,0),.16))
    processor = block(-25,-22,127,23,5,24,"compute")
    pieces.append(Part("cpu",processor,(-13,-17,140),(0,62,7),.20))
    cooling = block(-29,-16,124,30,18,32,"rail")
    cooling += "".join(line((x,2.2,127),(x,2.2,153)) for x in range(-26,0,4))
    cooling += dot((-14,2.3,140),8,"fan")
    pieces.append(Part("cooling",cooling,(-12,3,140),(0,112,23),.24))
    memory = "".join(block(x,-19,116,7,12,46,"optional") for x in (13,24))
    memory += "".join(line((x,-6.8,z),(x+5,-6.8,z)) for x in (14,25) for z in range(122,156,7))
    pieces.append(Part("ram",memory,(23,-7,148),(0,72,24),.26))
    gpu = block(-45,-21,77,91,42,13,"compute")
    gpu += "".join(dot((x,21.2,84),4,"fan") for x in (-22,0,22))
    gpu += ports(-40,21.3,80,2,6,4,10)
    pieces.append(Part("gpu",gpu,(0,21,84),(0,113,-2),.28))
    ssd = block(17,-19,49,26,7,13,"optional") + dot((39,-11.8,55),1.5)
    pieces.append(Part("ssd",ssd,(30,-11,56),(26,60,0),.32))
    psu = block(-50,-24,8,56,54,30,"power")
    psu += "".join(line((x,30.2,13),(x,30.2,32)) for x in range(-42,-3,5))
    psu += ports(-19,30.3,18,1,13,9)
    pieces.append(Part("psu",psu,(-22,30,23),(0,83,-1),.36))
    panel = block(-64,34,8,128,4,181,"side-panel")
    panel += face(((-55,38.2,19),(56,38.2,19),(56,38.2,179),(-55,38.2,179)),"panel-rim")
    panel += "".join(dot((x,38.3,z),2.3) for x in (-60,60) for z in (13,183))
    pieces.append(Part("panel",panel,(-15,38,114),(-5,195,34),0))
    return pieces, ""


def drawing(parts, cables):
    guides = []
    items = []
    for part in parts:
        dx, dy = project(part.slide)
        if part.slide != (0, 0, 0):
            end = tuple(a + b for a,b in zip(part.anchor,part.slide))
            guides.append(line(part.anchor,end,kind="guide") + dot(part.anchor,1.8,"guide-anchor"))
        classes = ' class="structural"' if part.key in ("chassis","frame") else ''
        items.append(f'<g data-part="{part.key}" data-x="{dx:.2f}" data-y="{dy:.2f}" '
                     f'data-delay="{part.delay:.3f}" transform="translate(0 0)"{classes}>{part.art}</g>')
    grid = "".join(line((i,-97,0),(i,97,0),kind="grid-line")+line((-97,i,0),(97,i,0),kind="grid-line") for i in range(-96,97,16))
    return ('<svg class="mechanical-svg" viewBox="-19 -24 488 404" aria-hidden="true" focusable="false">'
            '<g transform="translate(250 255)">' + grid + '<g class="assembly-guides">' + "".join(guides) +
            '</g>' + "".join(items) + f'<g class="assembly-cables">{cables}</g></g></svg>')
