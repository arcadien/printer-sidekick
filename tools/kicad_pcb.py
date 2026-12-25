"""KiCad 10 PCBs of the two perfboards, generated from tools/board.py (the source of truth): a look-alike of the build.

Every perfboard hole is a plated pad; parts are stock footprints whose pads are snapped onto the holes board.py gives
them; bare buses are 0.6 mm tracks on the face they are soldered on (B.Cu on both boards), insulated links 0.5 mm
tracks on F.Cu routed between the pads. In the renders the buses and links are drawn over the tracks on B.SilkS
(white, solid: the wires to solder, unlike the gold pads), and seen through on F.SilkS (thin dashes); inter-board wires W# are thin dashed B.SilkS lines from
their pad, through the gap between two hole columns (board.wire_gaps, as renders/wiring.svg), to the front edge (main board) / floor edge (panel).
Main board: F = component side, B = copper side. Panel: F = outer face (connectors), B = inner face (fuse, BS170,
NTC front end, buses), so the bottom view is the inner face seen from inside the box.
Not a board to manufacture: the copper side is made of wires. Grid offsets measured (enclosure.scad
`main0`, `px0`, `pz0`).

Run from the repository root with the python bundled with KiCad:
  Linux (AppImage, extract it once with --appimage-extract): <squashfs-root>/bin/python3.11 tools/kicad_pcb.py
  Windows: "C:/Program Files/KiCad/10.0/bin/python.exe" tools/kicad_pcb.py
-> hardware/kicad/main.kicad_pcb, hardware/kicad/panel.kicad_pcb (+ .kicad_pro).
"""
import itertools
import json
import math
import os
import sys

import board as bd
import pcbnew

FP_LIBS = next(d for d in (os.path.join(os.path.dirname(sys.executable), '..', 'usr', 'share', 'kicad', 'footprints'),  # AppImage
                           os.path.join(os.path.dirname(sys.executable), '..', 'share', 'kicad', 'footprints'))      # Windows
               if os.path.isdir(d))
PAD, DRILL = 1.6, 1.0  # mm: 1.6 leaves room for a 0.5 mm link between two pads at the default 0.2 mm clearance
BUS_W, LINK_W = 0.6, 0.5
TEXT = 1.0
ORIGIN = 100.0  # mm: board corner on the sheet

# DRC: pads restyled / snapped on purpose, and a perfboard has holes under every body
PROJECT = {'board': {'design_settings': {'rule_severities': {'lib_footprint_mismatch': 'ignore',
                                                             'pth_inside_courtyard': 'ignore'}}},
           'meta': {'version': 3}}

# footprint per part kind (value text decides between the panel connectors)
FOOTPRINT = {
    'mcu': ('Module', 'Arduino_Nano'),
    'to220': ('Package_TO_SOT_THT', 'TO-220-3_Vertical'),
    'to92': ('Package_TO_SOT_THT', 'TO-92_Inline_Wide'),
    'diode': ('Diode_THT', 'D_DO-35_SOD27_P2.54mm_Vertical_AnodeUp'),
    'res': ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical'),
    'cap': ('Capacitor_THT', 'C_Disc_D3.8mm_W2.6mm_P2.50mm'),
    'fuse': ('Capacitor_THT', 'C_Disc_D11.0mm_W5.0mm_P7.50mm'),  # radial PTC disc: closest stock outline; drawn centred on its pads, the real disc sits over rows 4-6 (lead 1 bent onto J1 +)
    'screw': ('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'),
    'fan': ('Connector', 'FanPinHeader_1x04_P2.54mm_Vertical'),
    'jst': ('Connector_JST', 'JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical'),
}
# board.py pin name -> footprint pad number, by kind (others: same name). Diode pad 1 = cathode (body on it, band
# side); standing resistor: body (pad 1) on pin 2, the row-6 hole of the gate resistors.
PIN_ORDER = {'to220': 'GDS', 'to92': 'DGS', 'diode': 'KA', 'res': '21'}


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


class Layout:
    """Hole grid of one board on the sheet: (column index, row) of board.py -> mm, with fractional holes allowed."""

    def __init__(self, b):
        self.b, self.is_panel = b, b is bd.PANEL_BOARD
        n_c, n_r = len(b['cols']), b['rows']
        # margins measured, as enclosure.scad: panel (drawn from the front, A at the right) hole A 5.5 mm from its
        # edge, row 1 3.5 mm; main column A 6.0 mm from its edge, column T 5.5, rows 3.5
        if self.is_panel:
            self.w, self.h = 80.0, 20.0
            self.x0 = ORIGIN + self.w - 5.5 - (n_r - 1) * bd.P
            self.y0 = ORIGIN + self.h - 3.5
        else:
            self.w, self.h = 6.0 + (n_c - 1) * bd.P + 5.5, 3.5 + (n_r - 1) * bd.P + 3.5
            self.x0, self.y0 = ORIGIN + 6.0, ORIGIN + self.h - 3.5

    def xy(self, c, r):
        """Internal (column index, row/position) -> mm on the sheet, top view."""
        if self.is_panel:  # internal column = panel row (up), internal row = position (A at the right)
            return self.x0 + (self.b['rows'] - r) * bd.P, self.y0 - c * bd.P
        return self.x0 + c * bd.P, self.y0 - (r - 1) * bd.P

    def hole(self, h):
        return self.xy(self.b['cols'].index(h[0]), int(h[1:]))

    def name(self, h):
        return bd.panel_name(h) if self.is_panel else h

    def all_holes(self):
        return [f'{c}{r}' for c in self.b['cols'] for r in range(1, self.b['rows'] + 1)]


def footprint_for(p):
    kind = p['kind']
    if kind == 'xh':
        kind = 'screw' if 'screw' in p['value'] else 'fan' if 'fan' in p['value'] else 'jst'
    lib, name = FOOTPRINT[kind]
    fp = pcbnew.FootprintLoad(os.path.join(FP_LIBS, lib + '.pretty'), name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def pad_number(p, pin):
    if p['kind'] == 'mcu':  # Arduino_Nano: pad 1 TX1 .. 15 D12 along row 8, 16 D13 .. 30 VIN along row 14
        names = bd.NANO_FRONT if pin[0] == 'F' else bd.NANO_TOP
        i = names.index(pin[1:])
        return str(15 - i if pin[0] == 'F' else 16 + i)
    order = PIN_ORDER.get(p['kind'])
    return str(order.index(pin) + 1) if order else pin


TURNED = {'J1'}  # screw terminal, pins stacked: stock wire entry would face position 2, board.py wants it toward A (+x)


def style_pad(pad):
    """Perfboard pad: same size and drill everywhere; pad 1 square."""
    pad.SetShape(pcbnew.PAD_SHAPE_RECT if pad.GetNumber() == '1' else pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(pt(PAD, PAD))
    pad.SetDrillSize(pt(DRILL, DRILL))


def place(brd, lay, p, back, nets):
    """Stock footprint turned and moved so its pads sit on the part's holes, then snapped exactly onto them."""
    fp = footprint_for(p)
    for pad in [q for q in fp.Pads() if q.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH]:
        fp.Remove(pad)  # mounting / locating holes of the stock part: not on a perfboard
    brd.Add(fp)
    if back:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetReference(p['ref'])
    fp.SetValue(p['value'][:40])
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(pt(TEXT, TEXT))
    fp.Reference().SetTextThickness(mm(TEXT * 0.15))
    target = {pad_number(p, pin): (lay.hole(h), net) for pin, (h, net) in p['pins'].items()}
    if p['ref'] in TURNED:  # symmetric 2-pole part: swap its pads so the stock footprint turns 180 deg
        (k1, v1), (k2, v2) = target.items()
        target = {k1: v2, k2: v1}
    pads = {q.GetNumber(): q for q in fp.Pads()}
    first, *_, last = target
    (tx1, ty1), (tx2, ty2) = target[first][0], target[last][0]
    a, c = pads[first].GetPosition(), pads[last].GetPosition()
    turn = math.atan2(ty2 - ty1, tx2 - tx1) - math.atan2(c.y - a.y, c.x - a.x)  # y down: positive = clockwise
    fp.Rotate(a, pcbnew.EDA_ANGLE(-math.degrees(turn), pcbnew.DEGREES_T))
    fp.Move(pt(tx1, ty1) - pads[first].GetPosition())
    fp.Reference().SetTextAngle(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))  # refs read horizontally
    if p['ref'] == 'F1':  # beside its disc, between it and the row numbers (centred, it overprints row 5)
        (x1, y1), (_, y2) = target[first][0], target[last][0]
        fp.Reference().SetPosition(pt(x1 + 3.2, (y1 + y2) / 2))
        fp.Reference().SetTextSize(pt(0.8, 0.8))
        fp.Reference().SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
    for num, ((x, y), net) in target.items():
        q = pads[num]
        off = math.hypot(pcbnew.ToMM(q.GetPosition().x) - x, pcbnew.ToMM(q.GetPosition().y) - y)
        assert off < 0.3, f"{p['ref']} pad {num} lands {off:.2f} mm off its hole"
        q.SetPosition(pt(x, y))
        if net != 'NC':
            q.SetNet(nets[net])
    for q in pads.values():
        style_pad(q)
    if p['kind'] == 'mcu':  # the Nano joins its two GND pins on its own PCB: same pad number = jumpered pads
        # shortcut: pad 29 renumbered 4 (JumperPadGroups() is not usable from SWIG), revisit if a netlist is imported
        pads['29'].SetNumber('4')
        fp.SetDuplicatePadNumbersAreJumpers(True)
    return fp


def text(brd, s, x, y, layer, size=TEXT):
    t = pcbnew.PCB_TEXT(brd)
    t.SetText(s)
    t.SetPosition(pt(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pt(size, size))
    t.SetTextThickness(mm(size * 0.15))
    t.SetMirrored(layer == pcbnew.B_SilkS)
    brd.Add(t)


def circle(brd, x, y, r, layer):
    s = pcbnew.PCB_SHAPE(brd, pcbnew.SHAPE_T_CIRCLE)
    s.SetCenter(pt(x, y))
    s.SetEnd(pt(x + r, y))
    s.SetLayer(layer)
    s.SetWidth(mm(0.12))
    brd.Add(s)


def segment(brd, a, c, width, layer):
    s = pcbnew.PCB_SHAPE(brd, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pt(*a))
    s.SetEnd(pt(*c))
    s.SetWidth(mm(width))
    s.SetLayer(layer)
    brd.Add(s)


def dashed(brd, a, c, width, layer):
    n = math.hypot(c[0] - a[0], c[1] - a[1])
    on, off = DASH
    t = 0.0
    while t < n:
        e = min(t + on, n)
        segment(brd, *[(a[0] + (c[0] - a[0]) * f / n, a[1] + (c[1] - a[1]) * f / n) for f in (t, e)], width, layer)
        t = e + off


def track(brd, a, c, width, layer, net):
    t = pcbnew.PCB_TRACK(brd)
    t.SetStart(pt(*a))
    t.SetEnd(pt(*c))
    t.SetWidth(mm(width))
    t.SetLayer(layer)
    t.SetNet(net)
    brd.Add(t)


def link_path(lay, a, c):
    """Insulated link: out of hole a to the gap between two hole lines, along it, back into hole c (no pad crossed)."""
    (c1, r1), (c2, r2) = [(lay.b['cols'].index(h[0]), int(h[1:])) for h in (a, c)]
    assert c1 == c2 or r1 == r2, f'link {a}-{c} is not straight'
    n = max(abs(c2 - c1), abs(r2 - r1))
    dc, dr = (c2 - c1) / n, (r2 - r1) / n
    side_c, side_r = dr / 2, dc / 2  # half a pitch beside the line of holes
    pts = [(c1, r1), (c1 + dc / 2 + side_c, r1 + dr / 2 + side_r), (c2 - dc / 2 + side_c, r2 - dr / 2 + side_r), (c2, r2)]
    return [lay.xy(*q) for q in pts]


WIRE_W, DASH = 0.2, (0.6, 0.4)  # mm: dashed silkscreen line of an inter-board wire (3 fit the 0.94 mm gap)


def wire_paths(lay):
    """Inter-board wires on the sheet: hole -> aside into its gap between two hole columns (board.wire_gaps, the same
    route as renders/wiring.svg; the sheet x runs the same way as the box x on both boards) -> straight to the edge the
    wire leaves by (main: y = ORIGIN + h; panel: the back rail's top)."""
    # panel: the run leaves the face at the back rail's top, 1.5 mm under row 1 (enclosure.scad), not at the floor edge
    edge = lay.y0 + 1.5 if lay.is_panel else ORIGIN + lay.h
    out = []
    for i, ((_, m, p, _, _), dx) in enumerate(zip(bd.WIRES, bd.wire_gaps(lay.is_panel)), 1):
        x, y = lay.hole(p if lay.is_panel else m)
        out.append((i, [(x, y), (x + dx, y), (x + dx, edge)]))
    return out


def build(b):
    lay = Layout(b)
    brd = pcbnew.CreateEmptyBoard()
    edge = pcbnew.PCB_SHAPE(brd, pcbnew.SHAPE_T_RECT)
    edge.SetStart(pt(ORIGIN, ORIGIN))
    edge.SetEnd(pt(ORIGIN + lay.w, ORIGIN + lay.h))
    edge.SetLayer(pcbnew.Edge_Cuts)
    edge.SetWidth(mm(0.1))
    brd.Add(edge)

    names = {net for p in b['parts'] for _, net in p['pins'].values()} | {n for n, _ in b['buses']} | \
            {n for _, n in b['wires']} | {n for _, _, n, _ in b['links']}
    nets = {}
    for n in sorted(names - {'NC'}):
        nets[n] = pcbnew.NETINFO_ITEM(brd, n)
        brd.Add(nets[n])

    used = set()
    for p in b['parts']:
        place(brd, lay, p, lay.is_panel and p['kind'] != 'xh', nets)
        used |= {h for h, _ in p['pins'].values()}

    # every other hole: a bare pad, carrying the net of the bus or wire on it
    hole_net = {h: n for h, n in b['wires']}
    for net, pts in b['buses']:
        for c, r in bd.bus_holes(b, pts):
            hole_net[f"{b['cols'][c]}{r}"] = net
    perf = pcbnew.FOOTPRINT(brd)
    perf.SetReference('PERF')
    perf.Reference().SetVisible(False)
    perf.SetValue('perfboard holes')
    perf.Value().SetVisible(False)
    brd.Add(perf)
    for h in lay.all_holes():
        if h in used:
            continue
        pad = pcbnew.PAD(perf)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        pad.SetLayerSet(pcbnew.PAD.PTHMask())
        pad.SetNumber(lay.name(h))
        style_pad(pad)
        perf.Add(pad)
        pad.SetPosition(pt(*lay.hole(h)))
        if h in hole_net:
            pad.SetNet(nets[hole_net[h]])

    for net, pts in b['buses']:
        for a, c in itertools.pairwise(pts):
            track(brd, lay.hole(a), lay.hole(c), BUS_W, pcbnew.B_Cu, nets[net])
            segment(brd, lay.hole(a), lay.hole(c), BUS_W, pcbnew.B_SilkS)  # the bare wire, white over the gold pads
            dashed(brd, lay.hole(a), lay.hole(c), WIRE_W, pcbnew.F_SilkS)  # seen through from the other face
    for a, c, net, _ in b['links']:
        path = link_path(lay, a, c)
        for p, q in itertools.pairwise(path):
            track(brd, p, q, LINK_W, pcbnew.F_Cu, nets[net])  # F.Cu: it crosses the B.Cu buses
            segment(brd, p, q, LINK_W, pcbnew.B_SilkS)  # where it really lies: over the buses, on the inner face
            dashed(brd, p, q, WIRE_W, pcbnew.F_SilkS)
    for i, path in wire_paths(lay):
        x, y = path[0]
        if lay.is_panel:  # in the floor-edge margin, beside its run: by the hole it would hide under the NTC parts
            text(brd, f'W{i}', path[2][0] + 1.27, path[2][1] + 1.0, pcbnew.B_SilkS, 0.8)
        else:
            text(brd, f'W{i}', x, y - 1.27, pcbnew.B_SilkS, 0.8)  # soldered on B on both boards
        for a, c in itertools.pairwise(path):
            dashed(brd, a, c, WIRE_W, pcbnew.B_SilkS)
    for h in b['keepout']:
        x, y = lay.hole(h)
        circle(brd, x, y, 1.3, pcbnew.F_SilkS)
        circle(brd, x, y, 1.3, pcbnew.F_CrtYd)

    # hole names along the edges, on both faces: main columns A..T / rows 1..14; panel positions A..AB / rows 1..6
    n_c, n_r = len(b['cols']), b['rows']
    for layer in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        for r in range(1, n_r + 1):
            for c in (n_c + 0.1,) if lay.is_panel else (-1.1, n_c + 0.1):  # panel letters: top edge only, as printed
                text(brd, bd.pos_letter(r) if lay.is_panel else str(r), *lay.xy(c, r), layer)
        for c in range(n_c):
            for r in (0.1, n_r + 0.9) if not lay.is_panel else (-0.2, n_r + 1.2):
                text(brd, str(c + 1) if lay.is_panel else b['cols'][c], *lay.xy(c, r), layer)
    return brd


def main():
    out = 'hardware/kicad'
    os.makedirs(out, exist_ok=True)
    for b in bd.BOARDS:
        brd = build(b)
        path = os.path.join(out, f"{b['name']}.kicad_pcb")
        pcbnew.SaveBoard(path, brd)
        with open(path.replace('.kicad_pcb', '.kicad_pro'), 'w', encoding='utf-8') as f:
            json.dump(PROJECT, f, indent=2)
        print('wrote', path)


if __name__ == '__main__':
    main()
