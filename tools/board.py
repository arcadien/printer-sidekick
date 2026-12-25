"""Hole-by-hole plan of the printer-sidekick boards: data, checks, SVG, wire list.

Two double-sided pad-per-hole perfboards (plated through, 2.54 mm pitch):
- main board, 20 x 14 holes on a 60 x 40 mm board: Nano, the light and fan MOSFETs, gate resistors, tach diodes, the
  reverse-polarity switch in the 12 V return;
- panel, 28 x 6 holes on an 80 x 20 mm board, standing against the front wall, connectors out through windows: the
  12 V screw terminal, the fan headers, the light and NTC JST-XH (outer face); the resettable fuse, the fan
  control-wire BS170 and the NTC front end (inner face).
Nothing is joined by copper: every connection is a bare tinned bus wire soldered along a row of pads (BUS), an
insulated link (LINK) or one of the insulated wires between the boards (WIRES).
Main board: columns A..T from the left of the component side, rows 1..14 from the front (panel) edge, A1 = front-left
corner. Only the letters A..T are printed, along one 60 mm edge (measured 2026-12-08): that edge is row 1, the front;
the row numbers are ours (1 penned under A). Holes 1.0 mm.
Panel: hole name <position letter><row>: positions A..Z, AA, AB along the long edge (printed on the board, A at the J1
end = right end seen from the front), rows 1..6 across (printed on the short edge, 6 next to A: 6 = the letter edge, at
the top, 1 = bottom edge on the box floor). Both boards are printed on both faces, mirrored: a hole has the same name
from either face.
Measured 2026-12-08. Internally (data below) a panel hole is <column A..F><position 1..28>,
column A = row 1; panel_name() converts it for everything printed.
Run: python3 -I tools/board.py  -> checks, then writes renders/board.svg, renders/wiring.svg (wiring path, to scale)
and renders/board_links.md.
"""
import itertools
import math
import sys
import xml.dom.minidom

P = 2.54
MAIN_COLS = 'ABCDEFGHIJKLMNOPQRST'

# Arduino Nano type board (ATmega328P + CH340G, micro-USB) on two 15-pin female headers, lying along the rows with
# the micro-USB end at column T (right wall), component side up. Usual Nano v3 order: check the silkscreen of the
# actual board before soldering the headers.
NANO_TOP = ['D13', '3V3', 'REF', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', '5V', 'RST', 'GND', 'VIN']    # row 14, T..F
NANO_FRONT = ['D12', 'D11', 'D10', 'D9', 'D8', 'D7', 'D6', 'D5', 'D4', 'D3', 'D2', 'GND', 'RST', 'RX0', 'TX1']  # row 8, T..F
# fan 1: switch D2, control wire D3 (timer2), tach D4; light D5 (timer0); fan 2: tach D8, switch D10, control wire D11
# (timer2). Each MOSFET gate sits in the column of its Nano pin: straight gate buses, nothing crosses.
NANO_NET = {'GND': 'GND', '5V': '5V', 'D2': 'D2', 'D3': 'D3', 'D4': 'D4', 'D5': 'D5', 'D8': 'D8', 'D10': 'D10',
            'D11': 'D11', 'A1': 'A1', 'A2': 'A2', 'A3': 'A3'}  # other pins: unused (NC)

mcu_pins = {}
for i, name in enumerate(NANO_TOP):
    mcu_pins['T' + name] = (f'{MAIN_COLS[19 - i]}14', NANO_NET.get(name, 'NC'))
for i, name in enumerate(NANO_FRONT):
    mcu_pins['F' + name] = (f'{MAIN_COLS[19 - i]}8', NANO_NET.get(name, 'NC'))

# Panel connectors on the outer face except J1 (see PANEL_BOARD), pins in internal column B = row 2, bodies over rows
# 1-3: ref, part, use, first position, position step between pins, nets in pin order. One free position between them.
PANEL = [
    ('J2', 'PC fan header 4-pin, 2.54 mm (Molex 47053 style)', 'fan 1 (1 GND switched, 2 +12 V, 3 tach, 4 PWM)', 5, 1,
     ['FAN1-', '12V', 'TACH1', 'FAN1_PWM']),
    ('J3', 'PC fan header 4-pin, 2.54 mm (Molex 47053 style)', 'fan 2 (1 GND switched, 2 +12 V, 3 tach, 4 PWM)', 10, 1,
     ['FAN2-', '12V', 'TACH2', 'FAN2_PWM']),
    ('J4', 'JST-XH 2-pin male, vertical', 'light (12 V LED bar, 1 A max)', 15, 1, ['12V', 'L1-']),
    ('J5', 'JST-XH 2-pin male, vertical', 'NTC1', 18, 1, ['GND', 'NTC1']),
    ('J6', 'JST-XH 2-pin male, vertical', 'NTC2', 21, 1, ['GND', 'NTC2']),
    ('J7', 'JST-XH 2-pin male, vertical', 'NTC3', 24, 1, ['GND', 'NTC3']),
]
NTC_ROWS = ((1, 18), (2, 21), (3, 24))  # NTCk: position g GND, g+1 divider node, g+2 5 V (the free position)


def part(ref, kind, value, pins, note='', body=()):
    """pins: {pin: (hole, net)}; body: holes covered by the body (no other lead there)."""
    return {'ref': ref, 'kind': kind, 'value': value, 'pins': pins, 'note': note, 'body': set(body)}


def area(c0, c1, r0, r1, cols):
    """Holes of columns c0..c1, rows r0..r1 that exist on a board with these columns."""
    return {f'{c}{r}' for c in cols[cols.index(c0):cols.index(c1) + 1] for r in range(r0, r1 + 1)}


def to220(ref, g, d, s, body, tab='back'):
    """IRLZ44N standing, leads G D S in one row; tab = drain toward the back (row + 1) or the front (row - 1)."""
    pins = {'G': g, 'D': d, 'S': s}
    return part(ref, 'to220', 'IRLZ44N', pins, f'standing, leads ~2 mm above the board, tab (drain) to the {tab}',
                body - {h for h, _ in pins.values()})


BOARD = {
    'name': 'main', 'cols': MAIN_COLS, 'rows': 14,
    'size': '20 x 14 holes (60 x 40 mm)',
    'parts': [
        part('U1', 'mcu', 'Arduino Nano type (ATmega328P + CH340G)', mcu_pins,
             'on 2 x 15-pin female headers; micro-USB at column T (right wall)',
             body=area('E', 'T', 8, 14, MAIN_COLS) - {h for h, _ in mcu_pins.values()}),
        # low-side IRLZ44N (logic-level): light 1 A, fans 0.5 A each; 220R gate series (gate-charge peak under the
        # pin's 40 mA), 10k gate pull-down (off at boot, FUNC-SAFE-001). Q2 is turned round (tab to the front) so its
        # gate is in column J, under D2.
        to220('Q2', ('J4', 'F1G'), ('I4', 'FAN1-'), ('H4', 'GND'), area('G', 'K', 3, 5, MAIN_COLS), 'front'),
        to220('Q1', ('M4', 'L1G'), ('N4', 'L1-'), ('O4', 'GND'), area('L', 'P', 3, 5, MAIN_COLS)),
        to220('Q3', ('R4', 'F2G'), ('S4', 'FAN2-'), ('T4', 'GND'), area('Q', 'T', 3, 5, MAIN_COLS)),
        # reverse-polarity switch in the 12 V return (J1 -, wire W1): source on GND, drain on GND_IN, so its body
        # diode conducts the return current. Reversed input: J1 - at +12 V, body diode blocked, VGS 0: no current, even
        # with the USB ground tied to the PSU - (a high-side switch would leave that path open). TECH-PWR-002
        to220('Q4', ('B4', 'Q4G'), ('C4', 'GND_IN'), ('D4', 'GND'), area('A', 'E', 3, 5, MAIN_COLS)),
        # gate divider from the 12 V rail (wire W14): VGS ~ 6 V, fully on, well under the +-16 V gate rating
        part('R20', 'res', '47k', {'1': ('B6', 'Q4G'), '2': ('B7', '12V')}, 'Q4 gate from 12 V, standing'),
        part('R21', 'res', '47k', {'1': ('B2', 'Q4G'), '2': ('B1', 'GND')}, 'Q4 gate-source, standing'),
        # rows 6-7, standing: body on the row-6 hole, bent lead on row 7 (the Nano PCB overhangs row 8)
        part('R4', 'res', '220R', {'1': ('J7', 'D2'), '2': ('J6', 'F1G')}, 'fan 1 gate series, standing'),
        # tach diodes (CR, not D: D2.. name Nano pins): anode on the pin (internal pull-up), cathode on the fan tach
        # wire; block the wire rising toward 12 V while the fan's ground is switched off
        part('CR1', 'diode', '1N4148', {'A': ('L7', 'D4'), 'K': ('L6', 'TACH1')}, 'fan 1 tach, standing, band on L6'),
        part('R2', 'res', '220R', {'1': ('M7', 'D5'), '2': ('M6', 'L1G')}, 'light gate series, standing'),
        part('CR2', 'diode', '1N4148', {'A': ('P7', 'D8'), 'K': ('P6', 'TACH2')}, 'fan 2 tach, standing, band on P6'),
        part('R17', 'res', '220R', {'1': ('R7', 'D10'), '2': ('R6', 'F2G')}, 'fan 2 gate series, standing'),
        # gate pull-downs, row 2 -> GND bus on row 1
        part('R3', 'res', '10k', {'1': ('J2', 'F1G'), '2': ('J1', 'GND')}, 'fan 1 gate pull-down, standing'),
        part('R1', 'res', '10k', {'1': ('M2', 'L1G'), '2': ('M1', 'GND')}, 'light gate pull-down, standing'),
        part('R16', 'res', '10k', {'1': ('R2', 'F2G'), '2': ('R1', 'GND')}, 'fan 2 gate pull-down, standing'),
    ],
    # bare tinned wire on the copper side: (net, polyline of holes, straight segments)
    'buses': [
        ('D2', ['J8', 'J7']), ('D3', ['K8', 'K6']), ('D4', ['L8', 'L7']), ('D5', ['M8', 'M7']),
        ('D8', ['P8', 'P7']), ('D10', ['R8', 'R7']), ('D11', ['S8', 'S6']),
        ('F1G', ['J6', 'J2']), ('L1G', ['M6', 'M2']), ('F2G', ['R6', 'R2']),
        ('GND', ['I8', 'I7', 'H7', 'H1']), ('GND', ['H1', 'T1']), ('GND', ['O4', 'O1']), ('GND', ['T4', 'T1']),
        ('Q4G', ['B6', 'B2']), ('GND', ['B1', 'H1']), ('GND', ['D4', 'D1']),
    ],
    'links': [],
    # holes kept free under the lid's hold-down pins (mechanicals/enclosure.scad)
    'keepout': {'A1': 'lid pin', 'A14': 'lid pin', 'T6': 'lid pin'},
}

PANEL_COLS = 'ABCDEF'  # internal columns = panel rows 1..6 (see panel_name)


def pos_letter(r):
    """Panel position 1..28 -> its printed letter A..Z, AA, AB."""
    return chr(64 + r) if r <= 26 else 'A' + chr(64 + r - 26)


def panel_name(h):
    """Internal panel hole <column A..F><position> -> printed name <position letter><row 1..6>, e.g. B4 -> D2."""
    return f'{pos_letter(int(h[1:]))}{PANEL_COLS.index(h[0]) + 1}'


def connector(ref, value, use_, r0, step, nets):
    """Outer-face connector: pins on row 2 (column B), body over rows 1-3 from the first to the last pin."""
    pins = {str(i + 1): (f'B{r0 + i * step}', net) for i, net in enumerate(nets)}
    span = range(r0, r0 + (len(nets) - 1) * step + 1)
    body = {f'{c}{r}' for c in 'ABC' for r in span} - {h for h, _ in pins.values()}
    return part(ref, 'xh', value, pins, use_, body)


PANEL_BOARD = {
    'name': 'panel', 'cols': PANEL_COLS, 'rows': 28,
    'drawn_down': True,  # drawn with position A at the top: a true view of each face
    'size': '28 x 6 holes (80 x 20 mm)',
    'parts': [connector(*c) for c in PANEL] + [
        # J1 turned 90 deg: pins stacked at position 1 (+ row 3, - row 1), wire entry toward position A (+x, the right
        # short side). TE 282837-2 body 8.2 deep: 3.30 mm toward position 2, 4.90 toward A, over the board's margin past
        # position A (hole A 5.5 mm from the edge: 0.6 mm left, as built 2026-12-25); 10.16 along the pins: rows 0-4,
        # top edge over the centre of hole D1 (empty: F1's lead 1 is soldered onto J1 +). Body: holes whose centre it
        # covers, edge included.
        part('J1', 'xh', 'screw terminal 2-pole, 5.08 mm pitch, TE 282837-2, turned 90°: pins stacked, wire entry '
             'toward the right short side', {'1': ('C1', '12V_IN'), '2': ('A1', 'GND_IN')}, '12 V in (+ top, - bottom)',
             area('A', 'D', 1, 2, PANEL_COLS) - {'A1', 'C1'}),
        # 12 V in: J1 + -> F1 resettable fuse (inner face, behind J1) -> 12 V rail; J1 - (GND_IN) goes to the
        # reverse-polarity switch Q4 on the main board through wire W1. As built 2026-12-25: F1's lead 1 is bent and
        # soldered onto J1 +'s pin where it leaves the inner face (lap joint, not in the hole), lead 2 in hole F1 (printed A6).
        part('F1', 'fuse', 'resettable PTC fuse 16 V, hold 3 A (ESKA FRG300-16F), radial, 5.08 mm',
             {'1': ('C1', '12V_IN'), '2': ('F1', '12V')}, 'standing on the inner face, body size MEASURE',
             area('D', 'F', 1, 2, PANEL_COLS) - {'F1'}),  # position 2 kept clear of the disc
        # fan control wires, open drain (Intel 4-wire spec): gate straight on D3 / D11 (wire W4 / W7), drain on header
        # pin 4, source on the fan's switched ground (header pin 1, FANn-), not GND: with the supply switch off the fan
        # can then find no ground through its PWM pin. The fan pulls the wire up. 60 V: the Nano pin never sees it.
        # BS170 TO-92 pins D G S (flat face toward you, leads down), datasheets/
        part('Q5', 'to92', 'BS170', {'D': ('B9', 'FAN1_PWM'), 'G': ('C9', 'D3'), 'S': ('D9', 'FAN1-')},
             'fan 1 control wire, standing'),
        part('Q6', 'to92', 'BS170', {'D': ('B14', 'FAN2_PWM'), 'G': ('C14', 'D11'), 'S': ('D14', 'FAN2-')},
             'fan 2 control wire, standing'),
    ] + [p for k, g in NTC_ROWS for p in (
        part(f'R{5 + k}', 'res', '47k', {'1': (f'D{g + 1}', f'NTC{k}'), '2': (f'D{g + 2}', '5V')},
             f'NTC{k} pull-up, standing'),
        part(f'C{k}', 'cap', '100n', {'1': (f'E{g + 1}', f'NTC{k}'), '2': (f'E{g}', 'GND')}, 'ceramic, 2.54 mm'),
        # 10k between the divider node and the analog pin: limits the current if 12 V ever reaches the node
        part(f'R{10 + k}', 'res', '10k', {'1': (f'F{g + 1}', f'NTC{k}'), '2': (f'F{g + 2}', f'A{4 - k}')},
             f'A{4 - k} series protection, standing'))],
    # on the inner face (the outer face carries the connector bodies over rows 1-3, J1's up to row 4)
    'buses': [
        # polyline start = where the drawing puts the net name: chosen clear of the refs and pin letters
        ('12V', ['F1', 'F3', 'E3']),
        ('12V', ['E15', 'E3']), ('12V', ['E15', 'B15']), ('12V', ['E6', 'B6']), ('12V', ['E11', 'B11']),
        ('FAN1_PWM', ['B8', 'B9']), ('FAN2_PWM', ['B13', 'B14']),
        ('GND', ['A4', 'A24']),
    ] + [b for k, g in NTC_ROWS for b in (
        ('GND', [f'A{g}', f'E{g}']), (f'NTC{k}', [f'B{g + 1}', f'F{g + 1}']), ('5V', [f'C{g + 2}', f'E{g + 2}']))] + [
        # BS170 source to header pin 1, in two halves joined by a link over the 12 V branch to header pin 2; last so
        # the other PB# keep their numbers
        ('FAN1-', ['B5', 'D5']), ('FAN1-', ['D7', 'D9']), ('FAN2-', ['B10', 'D10']), ('FAN2-', ['D12', 'D14'])],
    'buses_inside': True,  # the buses are drawn on the inner-face view
    'links': [('C20', 'C23', '5V', 'red/white'), ('C23', 'C26', '5V', 'red/white'),
              ('D5', 'D7', 'FAN1-', 'brown'), ('D10', 'D12', 'FAN2-', 'brown')],
    'keepout': {},
    'lap_joints': {('F1.1', 'J1.1')},  # lead soldered onto another lead of the same hole
    'bus_first': 2,  # PB1 (J1 + to F1) gone 2026-12-25 (F1 on J1's pin): the other PB# keep their numbers
}

# insulated wires between the boards: (net, main hole, panel hole, colour, section). On the main board they are
# soldered on the copper side and leave under the board edge; on the panel, on the inner face.
WIRES = [
    ('GND_IN', 'C4', 'A1', 'black', '0.5 mm²'),
    ('L1-', 'N4', 'B16', 'brown', '0.5 mm²'),
    ('FAN1-', 'I4', 'B5', 'brown', '0.5 mm²'),
    ('D3', 'K6', 'C9', 'brown', '0.14–0.25 mm²'),
    ('TACH1', 'L6', 'B7', 'yellow', '0.14–0.25 mm²'),
    ('FAN2-', 'S4', 'B10', 'brown', '0.5 mm²'),
    ('D11', 'S6', 'C14', 'brown', '0.14–0.25 mm²'),
    ('TACH2', 'P6', 'B12', 'yellow', '0.14–0.25 mm²'),
    ('5V', 'I14', 'E20', 'red/white', '0.14–0.25 mm²'),
    ('A3', 'N14', 'F20', 'brown', '0.14–0.25 mm²'),
    ('A2', 'O14', 'F23', 'brown', '0.14–0.25 mm²'),
    ('A1', 'P14', 'F26', 'brown', '0.14–0.25 mm²'),
    ('GND', 'N1', 'A9', 'black', '0.14–0.25 mm²'),     # panel GND (NTC grounds, C1-C3): no load current
    ('12V', 'B7', 'E4', 'red', '0.14–0.25 mm²'),       # Q4 gate divider only (~0.13 mA)
]
WIRE_AT = {'main': {m: (i, col) for i, (_, m, _, col, _) in enumerate(WIRES, 1)},   # hole -> wire number, colour
           'panel': {p: (i, col) for i, (_, _, p, col, _) in enumerate(WIRES, 1)}}
BOARD['wires'] = [(m, net) for net, m, _, _, _ in WIRES]
PANEL_BOARD['wires'] = [(p, net) for net, _, p, _, _ in WIRES]

BOARDS = [BOARD, PANEL_BOARD]

# Box geometry shared with mechanicals/enclosure.scad (origin: hole A1 of the main board, top face; mm)
PANEL_Y = -16.8                 # panel outer face (enclosure.scad panel_y)
PANEL_FACE_Y = PANEL_Y + 1.6    # panel inner face
PANEL_COL_A_Z = -2.0            # panel column A (its bottom row of holes): enclosure.scad pz0
WIRE_SLACK = 20                 # mm: stripped ends and a loose route
PANEL_WIRE_SLACK = 70           # MEASURE. mm: lets the lid (carrying the panel) lie open beside the base, panel connected
FLOOR_Z = -1.5 - 4.0            # floor top: copper side 4 mm up on the corner posts
GAP_LANE = (0.0, 0.3, -0.3)     # mm: offsets of up to three wires sharing a gap between two hole columns


def panel_xyz(h):
    c, r = PANEL_COLS.index(h[0]), int(h[1:])
    return (20 - r) * P, PANEL_FACE_Y, PANEL_COL_A_Z + c * P


def main_xyz(h):
    c, r = MAIN_COLS.index(h[0]), int(h[1:])
    return c * P, (r - 1) * P, -1.5  # copper side: the board is 1.5 mm thick


def wire_gaps(on_panel):
    """Per wire, x offset (mm) from its hole to its run in the gap between two hole columns on one board (both boards
    share the box x axis). Each takes the emptier of the two gaps beside its hole (no jog over a neighbour's pad), the
    runs farthest from the edge picking first; up to three share a gap, spread by GAP_LANE. wiring.svg and
    kicad_pcb.py both use it, so they draw the same route."""
    xyz = [panel_xyz(p) if on_panel else main_xyz(m) for _, m, p, _, _ in WIRES]
    # main board: a gap whose x a panel run takes counts as half busy (its top-view line could lie on that run)
    other = set() if on_panel else {round(panel_xyz(p)[0] + d, 3) for (_, _, p, _, _), d in zip(WIRES, wire_gaps(True))}
    used, dx = {}, [0.0] * len(WIRES)
    for i in sorted(range(len(WIRES)), key=lambda i: -xyz[i][2 if on_panel else 1]):
        g = min((round(xyz[i][0] + s * P, 3) for s in (-0.5, 0.5)),
                key=lambda g: len(used.get(g, [])) + 0.5 * (g in other))
        k = len(used.setdefault(g, []))
        assert k < len(GAP_LANE), f'W{i + 1}: gap {g} full'
        used[g].append(i)
        dx[i] = g + GAP_LANE[k] - xyz[i][0]
    return dx


def wire_length(i):
    """Cut length of inter-board wire i (0-based): aside into its gap on each board, down to the floor, along the
    box axes and up the panel's inner face to its hole, plus WIRE_SLACK and PANEL_WIRE_SLACK (every wire goes to the
    panel)."""
    _, m, p, _, _ = WIRES[i]
    (mx, my, mz), (px, py, pz) = main_xyz(m), panel_xyz(p)
    dm, dp = wire_gaps(False)[i], wire_gaps(True)[i]
    return (abs(dm) + abs((mx + dm) - (px + dp)) + abs(dp) + abs(my - py) + (mz - FLOOR_Z) + (pz - FLOOR_Z)
            + WIRE_SLACK + PANEL_WIRE_SLACK)


def hole(b, h):
    c, r = b['cols'].index(h[0]), int(h[1:])
    assert 1 <= r <= b['rows'], h
    return c, r


def bus_holes(b, points):
    """Holes covered by a bus polyline; every segment must run along a row or a column."""
    out = [hole(b, points[0])]
    for a, c in itertools.pairwise(points):
        (c1, r1), (c2, r2) = hole(b, a), hole(b, c)
        assert c1 == c2 or r1 == r2, f'bus segment {a}-{c} is not straight'
        n = max(abs(c2 - c1), abs(r2 - r1))
        out += [(c1 + (c2 - c1) * i // n, r1 + (r2 - r1) * i // n) for i in range(1, n + 1)]
    return out


def check(b):
    errs = []
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, c):
        parent[find(a)] = find(c)

    leads = {}   # hole -> ref.pin
    ends = {}    # hole -> number of link / wire ends
    for pt in b['parts']:
        for pin, (h, net) in pt['pins'].items():
            name = f"{pt['ref']}.{pin}"
            if h in leads and (name, leads[h]) not in b.get('lap_joints', ()):
                errs.append(f'{name}: hole {h} already taken by {leads[h]}')
            leads[h] = name
            hole(b, h)
    for net, pts in b['buses']:
        hs = bus_holes(b, pts)
        for p in hs:
            union(hs[0], p)
    for h, what in [(h, f'link {a}-{c}') for a, c, _, _ in b['links'] for h in (a, c)] + \
                   [(h, f'wire {net}') for h, net in b['wires']]:
        ends[h] = ends.get(h, 0) + 1
        if ends[h] + (h in leads) > 2:
            errs.append(f'{what}: hole {h} takes more than two leads / wire ends')
    for a, c, _, _ in b['links']:
        union(hole(b, a), hole(b, c))
    for pt in b['parts']:  # pins of one net on a module are joined on its own PCB (the Nano's two GND)
        if pt['kind'] == 'mcu':
            first = {}
            for h, net in pt['pins'].values():
                if net != 'NC':
                    union(first.setdefault(net, hole(b, h)), hole(b, h))
    for pt in b['parts']:
        for h in pt['body']:
            if h in leads and not leads[h].startswith(pt['ref'] + '.'):
                errs.append(f"{leads[h]}: hole {h} under the body of {pt['ref']}")
            if h in ends:
                errs.append(f"wire end in hole {h} under the body of {pt['ref']}")
    for a, c, _, _ in b['links']:  # an insulated link on the component side must not run under a raised body
        (x1, y1), (x2, y2) = hole(b, a), hole(b, c)
        n = 4 * max(abs(x2 - x1), abs(y2 - y1))
        path = {(round(x1 + (x2 - x1) * i / n), round(y1 + (y2 - y1) * i / n)) for i in range(1, n)}
        for pt in b['parts']:
            if pt['kind'] in ('mcu', 'to220', 'fuse') and path & {hole(b, h) for h in pt['body']}:
                errs.append(f"link {a}-{c} runs under {pt['ref']}")
    for h, why in b.get('keepout', {}).items():
        if h in leads or h in ends or any(hole(b, h) in bus_holes(b, pts) for _, pts in b['buses']):
            errs.append(f'hole {h} is kept free ({why}) but holds something')

    # nets per connected group
    group_nets = {}

    def add(h, net, who):
        group_nets.setdefault(find(hole(b, h)), {}).setdefault(net, []).append(who)

    for pt in b['parts']:
        for pin, (h, net) in pt['pins'].items():
            add(h, net, f"{pt['ref']}.{pin}")
    for net, pts in b['buses']:
        add(pts[0], net, f"bus {'-'.join(pts)}")
    for a, c, net, _ in b['links']:
        add(a, net, f'link {a}-{c}')
    for h, net in b['wires']:
        add(h, net, f'wire at {h}')
    for h, net in b['wires']:  # a wire must land on a pad that leads somewhere
        if len(group_nets[find(hole(b, h))].get(net, [])) + sum(len(v) for n, v in group_nets[find(hole(b, h))].items()
                                                             if n != net) < 2:
            errs.append(f'wire {net} at {h}: lands on a dead pad')
    where = {}
    for g, ns in group_nets.items():
        real = {n: v for n, v in ns.items() if n != 'NC'}
        if len(real) > 1 or (real and 'NC' in ns):
            errs.append('short: ' + '; '.join(f"{n} ({', '.join(v)})" for n, v in ns.items()))
        for n in real:
            where.setdefault(n, set()).add(g)
    for n, gs in where.items():
        if len(gs) > 1:
            errs.append(f'net {n} split into {len(gs)} unconnected groups')
    return errs


# ---- drawing ----

COLOUR = {'red': '#d22', 'black': '#222', 'white': '#fff', 'yellow': '#e6c000', 'brown': '#8b4513', 'green': '#2a2', 'blue': '#24c',
          'grey': '#aaa'}
LINK_USE = [('black', 'GND (W1 GND_IN: PSU "-", before Q4; W13 GND: after Q4)'), ('red', '12 V'), ('red/white', '5 V (red, white band)'), ('yellow', 'fan tach'),
            ('brown', 'PWM, switched "-" of the light and fans, analog signals')]
COLOUR_NOTE = ('Wire colours (project convention): black GND, red 12 V, red with a white band 5 V, yellow fan tach, brown PWM, '
               'switched "-" (light, fans) and analog. W1 (GND_IN, before Q4) and W13 (GND, after Q4) are both black but '
               'different nets: swapped, they bypass the reverse-polarity protection.')
LINK_LEN_EXTRA = 6  # mm: 3 mm bent into each hole


def wire(x1, y1, x2, y2, col, width=3):
    """A link drawn in its colour; 'a/b' is colour a with a band of colour b."""
    base, _, band = col.partition('/')
    out = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{COLOUR[base]}" stroke-width="{width}" stroke-opacity="0.85"/>']
    if band:
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{COLOUR[band]}" stroke-width="{width / 2}" '
                   f'stroke-dasharray="4 6"/>')
    return out


def colour_name(col):
    return col.replace('/', ', band ')


def hole_mm(b, a, c):
    (ca, ra), (cc, rc) = hole(b, a), hole(b, c)
    return math.hypot(ca - cc, ra - rc) * P


S = 22  # px per pitch
M = 40  # margin


def xy(b, h, mirror=False):
    c, r = hole(b, h)
    if mirror:
        c = len(b['cols']) - 1 - c
    return M + c * S, row_y(b, r)


def row_y(b, r):
    return M + ((r - 1) if b.get('drawn_down') else (b['rows'] - r)) * S


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# label placement where the default one collides (render only)
REF_LEFT = {'R4', 'CR1', 'Q1', 'Q3'}   # ref drawn left of its lead: the next column holds a part / a wire end
REF_LAST_PIN = {'J2', 'J3', 'F1'}   # ref beside the last pin: a wire end is labelled at the first (F1: J1's ref there)
LABEL_DOWN = {'O14', 'E20', 'I4'}   # this label one line lower: clear of the next wire end (W10, W12) or of Q2
PAIR_LABEL_SIDE = {'K6': -1, 'L6': 1, 'A9': -1}  # main D3 / TACH1 side by side: labels outside the pair; W13 clear of Q5


def wire_end(b, h, net, mirror):
    x, y = xy(b, h, mirror)
    side = PAIR_LABEL_SIDE[h] * (-1 if mirror else 1) if h in PAIR_LABEL_SIDE else 1
    lx, anchor = (x - 8, 'end') if side < 0 else (x + 8, 'start')
    num, col = WIRE_AT['panel' if b is PANEL_BOARD else 'main'][h]
    base, _, band = col.partition('/')
    out = [f'<path d="M{x},{y - 8}L{x + 8},{y}L{x},{y + 8}L{x - 8},{y}z" fill="{COLOUR[base]}" stroke="#c0c" stroke-width="1.5"/>']
    if band:
        out.append(f'<line x1="{x - 5}" y1="{y}" x2="{x + 5}" y2="{y}" stroke="{COLOUR[band]}" stroke-width="3"/>')
    if any(h == hp for pt in b['parts'] for hp, _ in pt['pins'].values()):  # a part lead shares the hole
        out.append(f'<circle cx="{x}" cy="{y}" r="3" fill="{"#555" if mirror else "#fff"}" stroke="#000"/>')
    out.append(f'<text x="{lx}" y="{y + (21 if h in LABEL_DOWN else 12)}" font-size="7" fill="#a0a" text-anchor="{anchor}" stroke="#fff" stroke-width="2" '
               f'paint-order="stroke"><tspan font-weight="bold">W{num}</tspan> {esc(net)}</text>')
    return out


def panel(b, mirror):
    w, hgt = len(b['cols']) * S, b['rows'] * S
    out = [(f'<rect x="{M - S / 2}" y="{M - S / 2}" width="{w}" height="{hgt}" fill="{"#e8d2a8" if mirror else "#f4ecd8"}" '
           f'stroke="#999"/>')]
    is_panel = b is PANEL_BOARD  # panel: drawn columns are its rows 1..6, drawn rows its positions A..AB
    for i, c in enumerate(b['cols']):
        x = M + (len(b['cols']) - 1 - i if mirror else i) * S
        c = i + 1 if is_panel else c
        out.append(f'<text x="{x}" y="{M - S + 2}" font-size="10" text-anchor="middle">{c}</text>')
        out.append(f'<text x="{x}" y="{M + b["rows"] * S + 4}" font-size="10" text-anchor="middle">{c}</text>')
    for r in range(1, b['rows'] + 1):
        y = row_y(b, r) + 3
        r = pos_letter(r) if is_panel else r
        out.append(f'<text x="{M - S}" y="{y}" font-size="10" text-anchor="end">{r}</text>')
        out.append(f'<text x="{M + len(b["cols"]) * S}" y="{y}" font-size="10">{r}</text>')
    for c in range(len(b['cols'])):
        for r in range(1, b['rows'] + 1):
            x, y = xy(b, f'{b["cols"][c]}{r}', mirror)
            out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="#b08850"/>')
    if not mirror:  # hole grid span: width under the column letters, height right of the row numbers
        x0, x1 = M - S / 2, M - S / 2 + w
        y0, y1 = M - S / 2, M - S / 2 + hgt
        yd, xd = y1 + 22, x1 + 26
        arrow = 'stroke="#036" stroke-width="1" marker-start="url(#arr)" marker-end="url(#arr)"'
        out.append(f'<line x1="{x0}" y1="{yd}" x2="{x1}" y2="{yd}" {arrow}/>')
        out.append(f'<text x="{(x0 + x1) / 2}" y="{yd + 12}" font-size="10" fill="#036" text-anchor="middle">'
                   f'{len(b["cols"])} holes</text>')
        out.append(f'<line x1="{xd}" y1="{y0}" x2="{xd}" y2="{y1}" {arrow}/>')
        out.append(f'<text x="{xd + 10}" y="{(y0 + y1) / 2}" font-size="10" fill="#036" text-anchor="middle" '
                   f'transform="rotate(90 {xd + 10} {(y0 + y1) / 2})">{b["rows"]} holes, board {b["size"]}</text>')
    if mirror != bool(b.get('buses_inside')):  # bare buses on the face they are soldered on; net name near their start
        for net, pts in b['buses']:
            xys = [xy(b, h, mirror) for h in pts]
            out.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in xys)}" fill="none" stroke="#9aa" '
                       f'stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
            (x, y), (x2, y2) = xys[:2]
            if y == y2:  # along a row: under the line, half a pitch in (clear of the leads and the row above)
                out.append(f'<text x="{x + math.copysign(S / 2, x2 - x)}" y="{y + 12}" font-size="8" fill="#603" '
                           f'text-anchor="middle" stroke="#fff" stroke-width="2" paint-order="stroke">{esc(net)}'
                           f'</text>')
            else:  # across the rows: centred on its own column, in the gap beyond its first hole (never read as the next column)
                ty = y - math.copysign(S / 2, y2 - y) + 3
                out.append(f'<text x="{x}" y="{ty}" font-size="8" fill="#603" text-anchor="middle" stroke="#fff" '
                           f'stroke-width="2" paint-order="stroke">{esc(net)}</text>')
    if mirror:  # copper side / outer face: leads and wire ends
        for pt in b['parts']:
            for pin, (h, net) in pt['pins'].items():
                x, y = xy(b, h, True)
                out.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#555"/>')
        for h, net in b['wires']:
            out += wire_end(b, h, net, True)
        return out
    for pt in b['parts']:
        pins = list(pt['pins'].values())
        if pt['body'] and pt['kind'] in ('xh', 'fuse', 'to220', 'mcu'):  # bodies (outer-face connectors, raised parts)
            bx = [xy(b, h)[0] for h in pt['body'] | {h for h, _ in pins}]
            by = [xy(b, h)[1] for h in pt['body'] | {h for h, _ in pins}]
            fill = {'xh': '#888', 'fuse': '#c60', 'to220': '#333', 'mcu': '#1a5aa8'}[pt['kind']]
            out.append(f'<rect x="{min(bx) - S / 2 + 2}" y="{min(by) - S / 2 + 2}" width="{max(bx) - min(bx) + S - 4}" '
                       f'height="{max(by) - min(by) + S - 4}" fill="{fill}" fill-opacity="0.2" stroke="{fill}"/>')
        if pt['kind'] == 'mcu':
            xs = [xy(b, h)[0] for h, _ in pins]
            ys = [xy(b, h)[1] for h, _ in pins]
            out.append(f'<text x="{max(xs) - S * 0.4}" y="{(min(ys) + max(ys)) / 2}" font-size="8" '
                       f'text-anchor="end">micro-USB end &#8594;</text>')
            out.append(f'<text x="{(min(xs) + max(xs)) / 2}" y="{(min(ys) + max(ys)) / 2 + 4}" font-size="11" '
                       f'font-weight="bold" text-anchor="middle">U1 Nano</text>')
            for pin, (h, net) in pt['pins'].items():
                x, y = xy(b, h)
                top = pin[0] == 'T'
                out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#1a5aa8"/>')
                out.append(f'<text x="{x}" y="{y + (-9 if top else 13)}" font-size="7" text-anchor="middle">'
                           f'{esc(pin[1:])}</text>')
            continue
        if len(pins) >= 2:
            pts = ' '.join(f'{xy(b, h)[0]},{xy(b, h)[1]}' for h, _ in pins)
            out.append(f'<polyline points="{pts}" fill="none" stroke="#999" stroke-width="1.5"/>')
        for pin, (h, net) in pt['pins'].items():
            x, y = xy(b, h)
            out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#000"/>')
            if pt['kind'] in ('to220', 'xh', 'diode', 'to92'):
                out.append(f'<text x="{x + 6}" y="{y - 4}" font-size="7">{esc(pin)}</text>')
        x, y = xy(b, pins[-1 if pt['ref'] in REF_LAST_PIN else 0][0])
        lx, anchor = (x - 6, 'end') if pt['ref'] in REF_LEFT else (x + 6, 'start')
        out.append(f'<text x="{lx}" y="{y + 10}" font-size="9" font-weight="bold" text-anchor="{anchor}">{pt["ref"]}'
                   f'</text>')
    for h in b.get('keepout', {}):
        x, y = xy(b, h)
        out.append(f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="#06c" stroke-width="2" stroke-dasharray="3 2"/>')
    for a, c, net, col in b['links']:
        (x1, y1), (x2, y2) = xy(b, a), xy(b, c)
        out += wire(x1 + 3, y1, x2 + 3, y2, col)
    for h, net in b['wires']:
        out += wire_end(b, h, net, False)
    return out


def legend(x, y):
    """Key of the wire colours and marks, under the drawings."""
    out = []
    lx = x
    for col, use_ in LINK_USE:
        out += wire(lx, y, lx + 24, y, col, 4)
        out.append(f'<text x="{lx + 30}" y="{y + 4}" font-size="11">{esc(use_)}</text>')
        lx += 60 + 6 * len(use_)
    y += 18
    out.append(f'<circle cx="{x + 6}" cy="{y}" r="4" fill="#fff" stroke="#000"/>'
               f'<text x="{x + 16}" y="{y + 4}" font-size="11">part lead</text>'
               f'<line x1="{x + 110}" y1="{y}" x2="{x + 134}" y2="{y}" stroke="#9aa" stroke-width="5"/>'
               f'<text x="{x + 140}" y="{y + 4}" font-size="11">bare tinned bus wire (copper side of the main board, '
               f'inner face of the panel)</text>'
               f'<path d="M{x + 606},{y - 7}L{x + 613},{y}L{x + 606},{y + 7}L{x + 599},{y}z" fill="#fff" stroke="#c0c" '
               f'stroke-width="2"/><text x="{x + 620}" y="{y + 4}" font-size="11">W# wire end, in its colour</text>'
               f'<rect x="{x + 790}" y="{y - 6}" width="20" height="12" fill="#888" fill-opacity="0.2" stroke="#888"/>'
               f'<text x="{x + 816}" y="{y + 4}" font-size="11">body (panel connectors, TO-220, Nano; fuse in orange)</text>'
               f'<circle cx="{x + 1136}" cy="{y}" r="6" fill="none" stroke="#06c" stroke-width="2" stroke-dasharray="3 2"/>'
               f'<text x="{x + 1148}" y="{y + 4}" font-size="11">keep free: lid pin</text>')
    y += 18
    out.append(f'<text x="{x}" y="{y + 4}" font-size="11">Net names: L1G / F1G / F2G gates of Q1 / Q2 / Q3; L1-, FAN1-, '
               f'FAN2- switched "-" (drains); FANn_PWM control wire at the drain of Q5 / Q6 (BS170, panel); TACHn tach wire at the cathode of CR1 / CR2;</text>'
               f'<text x="{x}" y="{y + 18}" font-size="11">12V_IN terminal + to fuse F1, 12V after F1, GND_IN terminal - to Q4 drain, Q4G its gate; Dn Nano pins; NTCk '
               f'divider node; A1-A3 analog pins (after R11-R13).</text>')
    return out


def write_links(path):
    """Cut list of the buses, links and inter-board wires (generated from the hole positions)."""
    rows = ['# Wires of the sidekick boards (generated by tools/board.py, do not edit)', '',
            ('Bare tinned copper wire (~0.6 mm) soldered on every pad it crosses; length = hole to hole + '
            f'{LINK_LEN_EXTRA} mm.'), '', COLOUR_NOTE, '',
            ('Hole names. Main board: <column A..T, printed><row 1..14, our convention, 1 = the printed edge, not '
            'printed>, A1 = front-left corner (panel side). Panel: <position A..AB><row 1..6>, both printed: letters along '
            'the top long edge (A at the J1 end), numbers on the short edge (1 = floor edge, 6 = top edge, next to A). '
            'Both boards are printed on both faces, mirrored: a hole has the same name from either face.'), '']
    for b in BOARDS:
        nm = panel_name if b is PANEL_BOARD else str
        side = 'copper side' if b is BOARD else 'inner face'
        pre = 'M' if b is BOARD else 'P'  # MB# / PB# / PL#: never read as a hole name
        rows += [f'## {b["name"].capitalize()} board: bare buses ({side})', '',
                 '| # | Net | Path | Cut length |', '|---|---|---|---|']
        for i, (net, pts) in enumerate(b['buses'], b.get('bus_first', 1)):
            ln = sum(hole_mm(b, a, c) for a, c in itertools.pairwise(pts)) + LINK_LEN_EXTRA
            rows.append(f'| {pre}B{i} | {net} | {" - ".join(map(nm, pts))} | {ln:.0f} mm |')
        rows.append('')
        if b['links']:
            rows += [f'## {b["name"].capitalize()} board: insulated links', '',
                     '| # | From | To | Net | Colour | Cut length |', '|---|---|---|---|---|---|']
            for i, (a, c, net, col) in enumerate(b['links'], 1):
                rows.append(f'| {pre}L{i} | {nm(a)} | {nm(c)} | {net} | {colour_name(col)} | '
                            f'{hole_mm(b, a, c) + LINK_LEN_EXTRA:.0f} mm |')
            rows.append('')
    rows += ['## Wires between the boards', '',
             ('Insulated stranded wire; main-board end on the copper side, panel end on the inner face. Length: aside '
             'into its gap between two hole columns, down to the floor, along the box axes '
             f'and up the inner face (`renders/wiring.svg`), + {WIRE_SLACK} mm (ends, slack) + {PANEL_WIRE_SLACK} mm '
             '(the lid, which carries the panel, lies open beside the base).'), '',
             '| # | Net | Main board | Panel | Colour | Section | Cut length | Marking |',
             '|---|---|---|---|---|---|---|---|']
    for i, (net, m, p, col, sec) in enumerate(WIRES, 1):
        mark = f'W{i} flag, both ends' if [w[3] for w in WIRES].count(col) > 1 else 'colour'  # look-alikes
        rows.append(f'| W{i} | {net} | {m} | {panel_name(p)} | {colour_name(col)} | {sec} | {wire_length(i - 1):.0f} mm | {mark} |')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(rows) + '\n')


def render(boards, path):
    """Component sides on the left, copper sides (mirrored) on the right."""
    widths = [len(b['cols']) * S + 2 * M + 30 for b in boards]
    h = max(b['rows'] for b in boards) * S + 2 * M + 124
    total = sum(widths)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{2 * total + 40}" height="{h}" font-family="sans-serif">',
           ('<defs><marker id="arr" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" '
           'orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="#036"/></marker></defs>'),
           '<rect width="100%" height="100%" fill="#fff"/>',
           (f'<text x="{M}" y="{h - 26}" font-size="12">Component side: main board | panel, inner face (seen '
           f'from inside the box, turned a quarter turn clockwise: row 1 on the floor, position A at the top)</text>'),
           (f'<text x="{total + 40 + M}" y="{h - 26}" font-size="12">Copper side, mirrored: panel outer face | main '
           f'board (bare buses)</text>'),
           (f'<text x="{M}" y="{h - 8}" font-size="11">Pitch 2.54 mm, double-sided plated pads. Cut lengths: '
           f'renders/board_links.md. Hole names: main &lt;column A..T, printed&gt;&lt;row 1..14, '
           f'our convention, 1 = the printed edge&gt;; panel &lt;position A..AB&gt;&lt;row 1..6&gt;, both printed. Both '
           f'boards printed on both faces, mirrored.</text>')]
    out += legend(M, h - 106)
    for x0, bs, mirror in ((0, boards, False), (total + 40, boards[::-1], True)):
        for b in bs:
            w = len(b['cols']) * S + 2 * M + 30
            out.append(f'<g transform="translate({x0},0)">')
            out += panel(b, mirror)
            out.append('</g>')
            x0 += w
    out.append('</svg>')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')


# ---- wiring path: to-scale views of the open box (geometry copied from mechanicals/enclosure.scad) ----

K = 8                                           # px per mm
MAIN0, MAIN_SZ = (-6.0, -3.5), (6.0 + 19 * P + 5.5, 3.5 + 13 * P + 3.5)
PX0 = 19 * P + 5.5 - 80                         # panel corner (AB end)
IN0 = (PX0 - 0.5, PANEL_Y - 1.2)                 # inside of the walls (panel_gap 1.2)
IN1 = (MAIN0[0] + MAIN_SZ[0] + 0.5, MAIN0[1] + MAIN_SZ[1] + 0.5)
WALL, WALL_F, ZF = 2, 2.8, FLOOR_Z               # wall, front wall (lid), floor top
POST = 2.2                                      # main-board corner posts: 4.4 mm square on each board corner
LANE_Y = (-5.7 - 0.6, PANEL_FACE_Y + 0.7)       # wire lanes: between the front posts and the panel's inner face + 2 mm
# outer-face connectors: ref, first / last position, body out of the face, label, external cable
CONN_W = {'J2': 10.2, 'J3': 10.2}                # body widths along the panel (enclosure.scad FAN_HDR, XH2)


def conn_x(ref, a, b):
    """x span of an outer-face connector body (J1: TE 282837-2, 3.30 mm toward position 2, 4.90 toward A)."""
    if ref == 'J1':
        return (20 - a) * P - 3.3, (20 - a) * P + 4.9
    xc, half = (40 - a - b) * P / 2, CONN_W.get(ref, 7.4) / 2
    return xc - half, xc + half


CONN_VIEW = [('J1', 1, 1, 10, '12 V IN', 'PSU cable'), ('J2', 5, 8, 7.5, 'FAN 1', 'fan 1'),
             ('J3', 10, 13, 7.5, 'FAN 2', 'fan 2'), ('J4', 15, 16, 7, 'LIGHT', 'LED bar'),
             ('J5', 18, 19, 7, 'TEMP 1', 'NTC 1'), ('J6', 21, 22, 7, 'TEMP 2', 'NTC 2'),
             ('J7', 24, 25, 7, 'TEMP 3', 'NTC 3')]


def wiring_routes():
    """Top-view route of each inter-board wire: (x under the main board, main y, gap lane y, panel x). The x runs are
    the gaps of wire_gaps() on each board; the lanes between the main board's corner posts and the panel
    are ordered by a pairwise-swap search for the fewest crossings (each crossing = a vertical run over another wire's
    jog)."""
    n = len(WIRES)
    xs = [main_xyz(m)[0] + d for (_, m, _, _, _), d in zip(WIRES, wire_gaps(False))]
    ys = [main_xyz(m)[1] for _, m, _, _, _ in WIRES]
    pxs = [panel_xyz(p)[0] + d for (_, _, p, _, _), d in zip(WIRES, wire_gaps(True))]
    lane_y = [LANE_Y[0] - k * (LANE_Y[0] - LANE_Y[1]) / (n - 1) for k in range(n)]

    def crossings(order):
        lane = {i: lane_y[k] for k, i in enumerate(order)}
        verts = [v for i in range(n) for v in ((xs[i], ys[i], lane[i]), (pxs[i], lane[i], PANEL_FACE_Y))]
        c = 0
        for i in range(n):
            a, b = sorted((xs[i], pxs[i]))
            c += sum(a < x < b and min(y0, y1) < lane[i] < max(y0, y1) for x, y0, y1 in verts)
        return c + 100 * len(vertical_overlaps([(xs[i], ys[i], lane[i], pxs[i]) for i in range(n)]))

    def descend(order):
        best, improved = crossings(order), True
        while improved:
            improved = False
            for a, b in itertools.combinations(range(n), 2):
                order[a], order[b] = order[b], order[a]
                c = crossings(order)
                if c < best:
                    best, improved = c, True
                else:
                    order[a], order[b] = order[b], order[a]
        return best, order

    starts = [sorted(range(n), key=k) for k in (lambda i: pxs[i], lambda i: -pxs[i], lambda i: xs[i], lambda i: -xs[i])]
    start = crossings(starts[0])
    best, order = min((descend(o) for o in starts), key=lambda r: r[0])  # local search: a few starting orders
    lane = {i: lane_y[k] for k, i in enumerate(order)}
    return [(xs[i], ys[i], lane[i], pxs[i]) for i in range(n)], (start, best)


def vertical_overlaps(routes, tol=0.25):
    """Pairs of wires whose vertical runs (top view) lie on the same line over a common stretch."""
    segs = [(i, x, *sorted(ys)) for i, (mx, my, ln, px) in enumerate(routes)
            for x, ys in ((mx, (MAIN0[1], ln)), (px, (ln, PANEL_FACE_Y)))]
    return [(a[0] + 1, b[0] + 1) for a, b in itertools.combinations(segs, 2)
            if a[0] != b[0] and abs(a[1] - b[1]) < tol and min(a[3], b[3]) - max(a[2], b[2]) > 0.1]


def render_wiring(path):
    """Top view of the open box (wires under the main board dashed) over a front view of the panel's inner face."""
    xmin, xmax = IN0[0] - WALL - 2, IN1[0] + WALL + 22
    ymin, ymax = IN0[1] - WALL_F - 34, IN1[1] + WALL + 2
    ox, oy = 60, 80
    X = lambda x: ox + (x - xmin) * K
    Y = lambda y: oy + (ymax - y) * K
    top_h = (ymax - ymin) * K
    ez0, ez1 = ZF - 2, ZF + 20 + 2                  # elevation: floor .. panel top
    ey0 = oy + top_h + 90
    Z = lambda z: ey0 + (ez1 - z) * K
    w = int(X(xmax) + 440)
    h = int(Z(ez0) + 60)

    def rect(x0, y0, x1, y1, fill, stroke='#555', extra=''):
        return (f'<rect x="{X(min(x0, x1)):.1f}" y="{Y(max(y0, y1)):.1f}" width="{abs(x1 - x0) * K:.1f}" '
                f'height="{abs(y1 - y0) * K:.1f}" fill="{fill}" stroke="{stroke}" {extra}/>')

    def txt(x, y, s, size=11, anchor='middle', fill='#222', extra=''):
        return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" {extra}>{esc(s)}</text>'

    def cable(pts, col, width, dash=''):
        base, _, band = col.partition('/')
        d = 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ''
        out = [f'<path d="{d}" fill="none" stroke="#333" stroke-width="{width + 1.6}" stroke-linejoin="round"{da}/>',
               f'<path d="{d}" fill="none" stroke="{COLOUR[base]}" stroke-width="{width}" stroke-linejoin="round"{da}/>']
        if band:
            out.append(f'<path d="{d}" fill="none" stroke="{COLOUR[band]}" stroke-width="{width / 2}" '
                       f'stroke-dasharray="3 9"/>')
        return out

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="sans-serif">',
           '<rect width="100%" height="100%" fill="#fff"/>',
           txt(ox, 28, 'printer-sidekick: wiring path, to scale', 20, 'start', extra='font-weight="bold"'),
           txt(ox, 48, 'Top: the open box seen from above (lid off), front wall at the bottom. Bottom: the panel seen '
               f'from the front, through the wall (same x). {K} px = 1 mm.', 12, 'start'),
           txt(ox, 64, 'Wires dashed where they run under the main board (copper side, in the 4 mm standoff gap), '
               'solid across the gap to the panel, flat on the floor, up the panel\'s inner face.', 12, 'start')]
    # walls, tie guide, USB notch
    o0, o1 = (IN0[0] - WALL, IN0[1] - WALL_F), (IN1[0] + WALL, IN1[1] + WALL)
    out.append(rect(*o0, *o1, '#d8dbe0', '#555'))
    out.append(rect(*IN0, *IN1, '#f6f6f2', '#555'))
    tie_y = o0[1] + 12
    out.append(rect(o1[0], tie_y - 4, o1[0] + 3.8, tie_y + 4, '#d8dbe0', '#555'))
    out.append(rect(o1[0], tie_y - 2, o1[0] + 1.8, tie_y + 2, '#fff', '#555'))
    out.append(txt(X(o1[0] + 4.5), Y(tie_y) + 4, 'cable-tie guide', 10, 'start', '#555'))
    nano_y = 10 * P
    out.append(rect(IN1[0], nano_y - 7.5, o1[0], nano_y + 7.5, '#fff', '#555', 'stroke-dasharray="3 2"'))
    out.append(txt(X(o1[0] + 4.5), Y(nano_y) + 4, 'USB notch', 10, 'start', '#555'))
    # main board, parts on it, panel and F1
    out.append(rect(MAIN0[0], MAIN0[1], MAIN0[0] + MAIN_SZ[0], MAIN0[1] + MAIN_SZ[1], '#f4ecd8', '#999'))
    out.append(rect(12 * P - 43.85 / 2, nano_y - 9.15, 12 * P + 43.85 / 2, nano_y + 9.15, '#1a5aa8', '#1a5aa8',
                    'fill-opacity="0.15"'))
    out.append(txt(X(18 * P), Y(nano_y) - 2, 'U1 Nano', 11, fill='#1a5aa8'))  # right of the W9-W12 runs
    out.append(txt(X(18 * P), Y(nano_y) + 12, 'rows 8–14', 9, fill='#1a5aa8'))
    for ref, c in (('Q4', 2), ('Q2', 8), ('Q1', 13), ('Q3', 18)):
        out.append(rect(c * P - 5.27, 3 * P - 2.35, c * P + 5.27, 3 * P + 2.35, '#333', '#333', 'fill-opacity="0.25"'))
        out.append(txt(X(c * P - 3.5), Y(3 * P - 2.35) + 12, ref, 10, extra='font-weight="bold"'))
    for cx in (MAIN0[0], MAIN0[0] + MAIN_SZ[0]):
        for cy in (MAIN0[1], MAIN0[1] + MAIN_SZ[1]):
            out.append(rect(cx - POST, cy - POST, cx + POST, cy + POST, '#c8ccd2', '#555'))
    out.append(rect(PX0, PANEL_Y, PX0 + 80, PANEL_FACE_Y, '#f4ecd8', '#999'))
    out.append(txt(X(o0[0]) - 4, Y(PANEL_Y + 0.8) + 4, 'panel', 9, 'end', '#555'))
    out.append(rect(19 * P - 1.5, PANEL_FACE_Y, 19 * P + 1.5, PANEL_FACE_Y + 19.3, 'orange', '#a60', 'fill-opacity="0.5"'))
    out.append(txt(X(19 * P), Y(3.3) - 4, 'F1', 10, fill='#a60', extra='font-weight="bold"'))
    # outer-face connectors and the external cables
    for ref, a, b, depth, label, ext in CONN_VIEW:
        x0, x1 = conn_x(ref, a, b)
        out.append(rect(x0, PANEL_Y, x1, PANEL_Y - depth, '#fff', '#333'))
        out.append(txt(X((x0 + x1) / 2), Y(PANEL_Y) + 18, ref, 10, extra='font-weight="bold"'))
        out.append(txt(X((x0 + x1) / 2), Y(PANEL_Y) + 32, label, 8, fill='#555'))
        xc = (x0 + x1) / 2
        if ref == 'J1':  # wires enter along +x, round the corner, back along the right wall through the tie guide
            for d, col in ((-2.5, 'red'), (2.5, 'black')):  # side by side all the way, red inside the corner
                xr = X(o1[0] + 0.9) + d
                out += cable([(X(x1), Y(-23) + d), (xr, Y(-23) + d), (xr, Y(IN1[1] + WALL + 1))], col, 3)
            out.append(txt(X(o1[0] + 4.5), Y(IN1[1] - 2), 'PSU cable, red / black 0.5 mm²', 10, 'start'))
            out.append(txt(X(o1[0] + 4.5), Y(IN1[1] - 2) + 13, '→ printer PSU', 10, 'start'))
            continue
        if ref == 'J4':  # the light's "-" is switched: brown, never black
            out += cable([(X(xc) - 2, Y(PANEL_Y - depth)), (X(xc) - 2, Y(ymin + 4))], 'red', 2.5)
            out += cable([(X(xc) + 2, Y(PANEL_Y - depth)), (X(xc) + 2, Y(ymin + 4))], 'brown', 2.5)
        else:  # fans and thermistors: their own cable, as supplied
            out += cable([(X(xc), Y(PANEL_Y - depth)), (X(xc), Y(ymin + 4))], 'grey', 5)
        out.append(txt(X(xc), Y(ymin + 4) + 14, ext, 10))
    # inter-board wires: under the board along -y, across the gap in its lane, along -y to the panel
    routes, _ = wiring_routes()
    for i, (net, m, p, col, sec) in enumerate(WIRES):
        mx, my, lane, px_ = routes[i]
        hx = main_xyz(m)[0]
        width = 3 if sec.startswith('0.5') else 2
        out += cable([(X(hx), Y(my)), (X(mx), Y(my)), (X(mx), Y(MAIN0[1]))], col, width, '5 3')
        out += cable([(X(mx), Y(MAIN0[1])), (X(mx), Y(lane)), (X(px_), Y(lane)), (X(px_), Y(PANEL_FACE_Y))], col,
                     width)
        out.append(f'<circle cx="{X(hx):.1f}" cy="{Y(my):.1f}" r="3.5" fill="#fff" stroke="#c0c" stroke-width="2"/>')
        out.append(txt(X(hx), Y(my) - 6, f'W{i + 1}', 9, 'middle', '#808', 'font-weight="bold" '
                       'paint-order="stroke" stroke="#fff" stroke-width="3"'))
    # front elevation of the panel (seen from the front, through the wall)
    out.append(txt(ox, ey0 - 30, 'Panel seen from the front, through the wall: where each wire lands on the inner '
                   'face (it comes along the floor and rises on the inner face, in the gap beside its hole)', 12, 'start'))
    out.append(f'<rect x="{X(PX0):.1f}" y="{Z(ZF + 20):.1f}" width="{80 * K}" height="{20 * K}" fill="#f4ecd8" stroke="#999"/>')
    out.append(f'<line x1="{X(IN0[0]):.1f}" y1="{Z(ZF):.1f}" x2="{X(IN1[0]):.1f}" y2="{Z(ZF):.1f}" stroke="#555" stroke-width="2"/>')
    out.append(txt(X(IN1[0]) + 6, Z(ZF) + 4, 'floor', 10, 'start', '#555'))
    for r in range(1, 29):
        out.append(txt(X((20 - r) * P), Z(ZF + 20) - 6, pos_letter(r), 8, fill='#777'))
    for c in range(6):
        out.append(txt(X(PX0) - 6, Z(PANEL_COL_A_Z + c * P) + 3, str(c + 1), 8, 'end', '#777'))
        for r in range(1, 29):
            out.append(f'<circle cx="{X((20 - r) * P):.1f}" cy="{Z(PANEL_COL_A_Z + c * P):.1f}" r="2" fill="none" stroke="#b08850"/>')
    for ref, a, b, depth, label, ext in CONN_VIEW:
        x0, x1 = conn_x(ref, a, b)
        z0, z1 = PANEL_COL_A_Z - 1.2, PANEL_COL_A_Z + 2 * P + 1.2
        if ref == 'J1':
            z0, z1 = PANEL_COL_A_Z + P - 5.08, PANEL_COL_A_Z + P + 5.08
        out.append(f'<rect x="{X(x0):.1f}" y="{Z(z1):.1f}" width="{(x1 - x0) * K:.1f}" height="{(z1 - z0) * K:.1f}" '
                   f'fill="#888" fill-opacity="0.15" stroke="#888" stroke-dasharray="3 2"/>')
        out.append(txt(X((x0 + x1) / 2), Z(ZF) + 14, ref, 9, fill='#666'))
    for i, (net, m, p, col, sec) in enumerate(WIRES):
        hx, _, pz = panel_xyz(p)
        gx = routes[i][3]
        width = 3 if sec.startswith('0.5') else 2
        out += cable([(X(gx), Z(ZF)), (X(gx), Z(pz)), (X(hx), Z(pz))], col, width)
        out.append(f'<circle cx="{X(hx):.1f}" cy="{Z(pz):.1f}" r="3.5" fill="#fff" stroke="#c0c" stroke-width="2"/>')
        out.append(txt(X(hx), Z(pz) - 6, f'W{i + 1}', 9, 'middle', '#808', 'font-weight="bold" '
                       'paint-order="stroke" stroke="#fff" stroke-width="3"'))
    # wire list beside the top view
    tx, ty = X(xmax) + 20, oy + 10
    out.append(txt(tx, ty, 'Wires between the boards (soldered both ends)', 12, 'start', extra='font-weight="bold"'))
    for i, (net, m, p, col, sec) in enumerate(WIRES):
        y = ty + 22 + i * 19
        out += cable([(tx, y - 4), (tx + 22, y - 4)], col, 3 if sec.startswith('0.5') else 2)
        out.append(txt(tx + 30, y, f'W{i + 1}  {net}, {colour_name(col)}: main {m} → panel {panel_name(p)}, {sec}, cut {wire_length(i):.0f} mm',
                       10.5, 'start'))
    y = ty + 22 + len(WIRES) * 19 + 10
    for line in ('Thick line: 0.5 mm² (load current), thin: 0.14–0.25 mm².',
                 'Main holes: copper side; panel holes: inner face.',
                 'Each wire runs in the gap beside its hole (as the',
                 'KiCad renders). Lanes in the gap are a suggestion:',
                 'keep the wires flat on the floor, between the',
                 'corner posts and the panel, then up its inner face.',
                 f'Cut lengths include that route + {WIRE_SLACK + PANEL_WIRE_SLACK} mm (lid open).',
                 'W1 and W13 are both black but different nets (before / after Q4).',
                 'External cables: plugs from outside, no tool needed.',
                 'Grey (fans, thermistors): their own wire colours, as supplied.'):
        out.append(txt(tx, y, line, 10, 'start', '#555'))
        y += 15
    out.append('</svg>')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')


def self_test():
    """A bad board must be caught: a short, a split net, a shared hole, a link under the MCU, a crooked bus."""
    bad = {'cols': 'ABC', 'rows': 3, 'parts': [part('X1', 'res', '1k', {'1': ('A1', 'N1'), '2': ('C1', 'N2')}),
                      part('X2', 'res', '1k', {'1': ('A1', 'N1'), '2': ('A3', 'N1')}),
                      part('U9', 'mcu', 'mcu', {}, body={'B2'})],
               'buses': [('N2', ['C1', 'C3']), ('N9', ['A3', 'B3'])], 'wires': [], 'links': [('A2', 'C2', 'N3', 'black')]}
    errs = check(bad)
    try:
        bus_holes(bad, ['A1', 'B2'])
        crooked = False
    except AssertionError:
        crooked = True
    assert any('short' in e for e in errs), errs
    assert any('split' in e for e in errs), errs
    assert any('already taken' in e for e in errs), errs
    assert any('runs under U9' in e for e in errs), errs
    assert crooked
    assert [panel_name(h) for h in ('B4', 'A26', 'F28')] == ['D2', 'Z1', 'AB6']
    routes, (start, cross) = wiring_routes()
    assert not vertical_overlaps(routes), vertical_overlaps(routes)
    assert cross <= start, (start, cross)                                # the search never makes it worse
    assert len({r[2] for r in routes}) == len(WIRES)                      # one lane per wire


def main():
    self_test()
    errs = []
    for b in BOARDS:
        errs += [f"{b['name']}: {e}" for e in check(b)]
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    render(BOARDS, 'renders/board.svg')
    xml.dom.minidom.parse('renders/board.svg')  # a malformed SVG fails here, not in the viewer
    write_links('renders/board_links.md')
    render_wiring('renders/wiring.svg')
    xml.dom.minidom.parse('renders/wiring.svg')
    print('main board and panel OK, renders/board.svg, renders/wiring.svg and renders/board_links.md written')


if __name__ == '__main__':
    main()
