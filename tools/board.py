"""Hole-by-hole plan of the printer-sidekick boards: data, checks, SVG, wire list.

Two double-sided pad-per-hole perfboards (plated through, 2.54 mm pitch):
- main board, 20 x 14 holes on a 60 x 40 mm board: Nano, the two light MOSFETs, gate and fan resistors;
- XH panel, 28 x 6 holes on an 80 x 20 mm board, standing against the front wall, XH out through a window: J1-J8,
  the NTC front end and R10.
Nothing is joined by copper: every connection is a bare tinned bus wire soldered along a row of pads (BUS), an
insulated link (LINK) or one of the insulated wires between the boards (WIRES).
Main board: columns A..T from the left of the component side, rows 1..14 from the front (panel) edge, A1 = front-left
corner (letters along row 1); believed to match its silkscreen, to confirm on the board.
Panel: hole name <position letter><row>: positions A..Z, AA, AB along the long edge (printed on the board, A at the J1
end = right end seen from the front), rows 1..6 across (our convention, not printed: 1 = bottom edge on the box floor,
6 = top edge; printed face still to confirm). Internally (data below) a panel hole is <column A..F><position 1..28>,
column A = row 1; panel_name() converts it for everything printed.
Run: python3 -I tools/board.py  -> checks, then writes renders/board.svg and renders/board_links.md.
"""
import itertools
import math
import sys
import xml.dom.minidom

P = 2.54
COLS, ROWS = 'ABCDEFGHIJKLMNOPQRST', 14  # current board of the grid helpers (use())

# Arduino Nano type board (ATmega328P + CH340G, micro-USB) on two 15-pin female headers, lying along the rows with
# the micro-USB end at column T (right wall), component side up. Usual Nano v3 order: check the silkscreen of the
# actual board before soldering the headers.
NANO_TOP = ['D13', '3V3', 'REF', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', '5V', 'RST', 'GND', 'VIN']    # row 14, T..F
NANO_FRONT = ['D12', 'D11', 'D10', 'D9', 'D8', 'D7', 'D6', 'D5', 'D4', 'D3', 'D2', 'GND', 'RST', 'RX0', 'TX1']  # row 8, T..F
NANO_NET = {'GND': 'GND', '5V': '5V', 'D2': 'D2', 'D3': 'D3', 'D5': 'D5', 'D6': 'D6',
            'A0': 'A0', 'A1': 'A1', 'A2': 'A2', 'A3': 'A3'}  # other pins: unused (NC)

mcu_pins = {}
for i, name in enumerate(NANO_TOP):
    mcu_pins['T' + name] = (f'{COLS[19 - i]}14', NANO_NET.get(name, 'NC'))
for i, name in enumerate(NANO_FRONT):
    mcu_pins['F' + name] = (f'{COLS[19 - i]}8', NANO_NET.get(name, 'NC'))

# Panel connectors (JST-XH male, vertical, on the panel's outer face, pins in internal column B = row 2): ref, use,
# first position, nets in pin order. One free position between connectors (an XH body is ~3 holes wide per 2 pins).
# J1 is an XH-3 with 12 V on pin 3: the PSU plug cannot go into an XH-2 thermistor socket. An XH-3 plug forced into the XH-4 fan
# socket (GND, PWM, 12V, TACH) meets GND / 12 V over pins 1-3, or PWM / TACH through R5 / R15 over pins 2-4.
PANEL = [
    ('J1', '12 V in (XH-3: pin 2 unused, keying)', 2, ['GND', 'NC', '12V']),
    ('J2', 'light 1 (12 V LED strip, 1 A max)', 6, ['12V', 'L1-']),
    ('J3', 'light 2 (1 A max)', 9, ['12V', 'L2-']),
    ('J4', 'fan, re-crimped (1 GND, 2 PWM, 3 +12 V, 4 tach)', 12, ['GND', 'FAN_PWM', '12V', 'TACH']),
    ('J5', 'NTC1 (MOSFET heatsink)', 17, ['GND', 'NTC1']),
    ('J6', 'NTC2 (housing)', 20, ['GND', 'NTC2']),
    ('J7', 'NTC3 (bed "-" terminal)', 23, ['GND', 'NTC3']),
    ('J8', 'NTC4 (spare)', 26, ['GND', 'NTC4']),
]
NTC_ROWS = ((1, 17), (2, 20), (3, 23), (4, 26))  # NTCk: position g GND, g+1 divider node, g+2 5 V (the free position)


def part(ref, kind, value, pins, note='', body=()):
    """pins: {pin: (hole, net)}; body: holes covered by the body (no other lead there)."""
    return {'ref': ref, 'kind': kind, 'value': value, 'pins': pins, 'note': note, 'body': set(body)}


def area(c0, c1, r0, r1, cols):
    """Holes of columns c0..c1, rows r0..r1 that exist on a board with these columns."""
    return {f'{c}{r}' for c in cols[cols.index(c0):cols.index(c1) + 1] for r in range(r0, r1 + 1)}


def to220(ref, g, d, s, body):
    """IRLZ44N standing, leads G D S in one row, tab = drain toward the back (row + 1)."""
    pins = {'G': g, 'D': d, 'S': s}
    return part(ref, 'to220', 'IRLZ44N', pins, 'standing, leads ~2 mm above the board, tab (drain) to the back',
                body - {h for h, _ in pins.values()})


MAIN_COLS = 'ABCDEFGHIJKLMNOPQRST'
BOARD = {
    'name': 'main', 'cols': MAIN_COLS, 'rows': 14,
    'size': '20 x 14 holes (60 x 40 mm)',
    'parts': [
        part('U1', 'mcu', 'Arduino Nano type (ATmega328P + CH340G)', mcu_pins,
             'on 2 x 15-pin female headers; micro-USB at column T (right wall)',
             body=area('E', 'T', 8, 14, MAIN_COLS) - {h for h, _ in mcu_pins.values()}),
        # R2, R4, R5, R15 in rows 6-7: body on the row-6 hole, bent lead on row 7 (the Nano PCB overhangs row 8)
        # lights: low-side IRLZ44N (logic-level, 1 A max per light), 220R gate series (gate-charge peak under the
        # pin's 40 mA), 10k gate pull-down (off at boot)
        to220('Q2', ('M4', 'L2G'), ('N4', 'L2D'), ('O4', 'GND'), area('L', 'P', 3, 5, MAIN_COLS)),
        to220('Q1', ('R4', 'L1G'), ('S4', 'L1-'), ('T4', 'GND'), area('Q', 'T', 3, 5, MAIN_COLS)),
        part('R4', 'res', '220R', {'1': ('M7', 'D5'), '2': ('M6', 'L2G')}, 'gate series, standing'),
        part('R3', 'res', '10k', {'1': ('L2', 'L2G'), '2': ('L1', 'GND')}, 'gate pull-down, standing'),
        part('R2', 'res', '220R', {'1': ('N7', 'D6'), '2': ('N6', 'L1G')}, 'gate series, standing'),
        part('R1', 'res', '10k', {'1': ('R2', 'L1G'), '2': ('R1', 'GND')}, 'gate pull-down, standing'),
        part('R5', 'res', '1k', {'1': ('K7', 'D3'), '2': ('K6', 'FAN_PWM')}, 'fan PWM series, standing'),
        part('R15', 'res', '4.7k', {'1': ('J7', 'D2'), '2': ('J6', 'TACH')},
             'tach series protection, standing (D2 internal pull-up still reads the fan)'),
    ],
    # bare tinned wire on the copper side: (net, polyline of holes, straight segments)
    'buses': [
        ('D2', ['J8', 'J7']), ('D3', ['K8', 'K7']), ('D5', ['M8', 'M7']), ('D6', ['N8', 'N7']),
        ('L2G', ['M6', 'M2', 'L2']), ('L1G', ['N6', 'R6', 'R2']),
        ('GND', ['I8', 'I1', 'T1']), ('GND', ['O4', 'O1']), ('GND', ['T4', 'T1']),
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


xh_parts = [part(ref, 'xh', f'JST-XH {len(nets)}-pin male, vertical, outer face',
                 {str(i + 1): (f'B{r0 + i}', net) for i, net in enumerate(nets)}, use,
                 body={f'{c}{r0 + i}' for c in 'AC' for i in range(len(nets))})
            for ref, use, r0, nets in PANEL]
PANEL_BOARD = {
    'name': 'panel', 'cols': PANEL_COLS, 'rows': 28,
    'size': '28 x 6 holes (80 x 20 mm)',
    'parts': xh_parts + [
        part('R10', 'res', '0R wire link for a 12 V LED strip (R_IR for bare IR LEDs)',
             {'1': ('D10', 'L2-'), '2': ('E10', 'L2D')}, 'light 2 series resistor, at the board end, standing'),
    ] + [p for k, g in NTC_ROWS for p in (
        part(f'R{5 + k}', 'res', '47k', {'1': (f'D{g + 1}', f'NTC{k}'), '2': (f'D{g + 2}', '5V')},
             f'NTC{k} pull-up, standing'),
        part(f'C{k}', 'cap', '100n', {'1': (f'E{g + 1}', f'NTC{k}'), '2': (f'E{g}', 'GND')}, 'ceramic, 2.54 mm'),
        # 10k between the divider node and the analog pin: limits the current if 12 V ever reaches the node
        part(f'R{10 + k}', 'res', '10k', {'1': (f'F{g + 1}', f'NTC{k}'), '2': (f'F{g + 2}', f'A{4 - k}')},
             f'A{4 - k} series protection, standing'))],
    # on the inner face (the outer face carries the XH bodies over rows 1-3)
    'buses': [
        ('12V', ['B4', 'F4', 'F14', 'B14']), ('12V', ['F6', 'B6']), ('12V', ['F9', 'B9']),
        ('GND', ['A2', 'A26']), ('GND', ['A2', 'B2']), ('GND', ['A12', 'B12']),
        ('L2-', ['B10', 'D10']),
    ] + [b for k, g in NTC_ROWS for b in (
        ('GND', [f'A{g}', f'E{g}']), (f'NTC{k}', [f'B{g + 1}', f'F{g + 1}']), ('5V', [f'C{g + 2}', f'E{g + 2}']))],
    'buses_inside': True,  # the buses are drawn on the inner-face view
    'links': [('C19', 'C22', '5V', 'red/white'), ('C22', 'C25', '5V', 'red/white'), ('C25', 'C28', '5V', 'red/white')],
    'keepout': {},
}

# insulated wires between the boards: (net, main hole, panel hole, colour, section). On the main board they are
# soldered on the copper side and leave under the board edge; on the panel, on the inner face.
WIRES = [
    ('GND', 'N1', 'A5', 'black', '0.5 mm²'),
    ('L1-', 'S4', 'B7', 'brown', '0.5 mm²'),
    ('L2D', 'N4', 'E10', 'brown', '0.5 mm²'),
    ('FAN_PWM', 'K6', 'B13', 'brown', '0.14–0.25 mm²'),
    ('TACH', 'J6', 'B15', 'yellow', '0.14–0.25 mm²'),
    ('5V', 'I14', 'E19', 'red/white', '0.14–0.25 mm²'),
    ('A3', 'N14', 'F19', 'brown', '0.14–0.25 mm²'),
    ('A2', 'O14', 'F22', 'brown', '0.14–0.25 mm²'),
    ('A1', 'P14', 'F25', 'brown', '0.14–0.25 mm²'),
    ('A0', 'Q14', 'F28', 'brown', '0.14–0.25 mm²'),
]
BOARD['wires'] = [(m, net) for net, m, _, _, _ in WIRES]
PANEL_BOARD['wires'] = [(p, net) for net, _, p, _, _ in WIRES]

BOARDS = [BOARD, PANEL_BOARD]

# Box geometry shared with mechanicals/enclosure.scad (origin: hole A1 of the main board, top face; mm)
PANEL_FACE_Y = -17.6 + 1.6      # panel inner face
PANEL_COL_A_Z = -1.95           # panel column A (its bottom row of holes)
WIRE_SLACK = 20                 # mm: stripped ends and a loose route


def panel_xyz(h):
    c, r = PANEL_COLS.index(h[0]), int(h[1:])
    return (20 - r) * P, PANEL_FACE_Y, PANEL_COL_A_Z + c * P


def main_xyz(h):
    c, r = MAIN_COLS.index(h[0]), int(h[1:])
    return c * P, (r - 1) * P, -1.6


def wire_length(m, p):
    """Cut length of an inter-board wire: route along the box axes plus the ends."""
    return sum(abs(a - b) for a, b in zip(main_xyz(m), panel_xyz(p))) + WIRE_SLACK


def use(b):
    """Point the grid helpers (hole, drawing) at board b."""
    global COLS, ROWS, ROW_DOWN
    COLS, ROWS = b['cols'], b['rows']
    ROW_DOWN = b is PANEL_BOARD  # panel drawn with position A at the top: a true view of each face


def hole(h):
    c, r = COLS.index(h[0]), int(h[1:])
    assert 1 <= r <= ROWS, h
    return c, r


def bus_holes(points):
    """Holes covered by a bus polyline; every segment must run along a row or a column."""
    out = [hole(points[0])]
    for a, b in itertools.pairwise(points):
        (c1, r1), (c2, r2) = hole(a), hole(b)
        assert c1 == c2 or r1 == r2, f'bus segment {a}-{b} is not straight'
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
            if h in leads:
                errs.append(f'{name}: hole {h} already taken by {leads[h]}')
            leads[h] = name
            hole(h)
    for net, pts in b['buses']:
        hs = bus_holes(pts)
        for p in hs:
            union(hs[0], p)
    for h, what in [(h, f'link {a}-{c}') for a, c, _, _ in b['links'] for h in (a, c)] + \
                   [(h, f'wire {net}') for h, net in b['wires']]:
        ends[h] = ends.get(h, 0) + 1
        if ends[h] + (h in leads) > 2:
            errs.append(f'{what}: hole {h} takes more than two leads / wire ends')
    for a, c, _, _ in b['links']:
        union(hole(a), hole(c))
    for pt in b['parts']:  # pins of one net on a module are joined on its own PCB (the Nano's two GND)
        if pt['kind'] == 'mcu':
            first = {}
            for h, net in pt['pins'].values():
                if net != 'NC':
                    union(first.setdefault(net, hole(h)), hole(h))
    for pt in b['parts']:
        for h in pt['body']:
            if h in leads and not leads[h].startswith(pt['ref'] + '.'):
                errs.append(f"{leads[h]}: hole {h} under the body of {pt['ref']}")
            if h in ends:
                errs.append(f"wire end in hole {h} under the body of {pt['ref']}")
    for a, c, _, _ in b['links']:  # an insulated link on the component side must not run under a raised body
        (x1, y1), (x2, y2) = hole(a), hole(c)
        n = 4 * max(abs(x2 - x1), abs(y2 - y1))
        path = {(round(x1 + (x2 - x1) * i / n), round(y1 + (y2 - y1) * i / n)) for i in range(1, n)}
        for pt in b['parts']:
            if pt['kind'] in ('mcu', 'to220') and path & {hole(h) for h in pt['body']}:
                errs.append(f"link {a}-{c} runs under {pt['ref']}")
    for h, why in b.get('keepout', {}).items():
        if h in leads or h in ends or any(hole(h) in bus_holes(pts) for _, pts in b['buses']):
            errs.append(f'hole {h} is kept free ({why}) but holds something')

    # nets per connected group
    group_nets = {}

    def add(h, net, who):
        group_nets.setdefault(find(hole(h)), {}).setdefault(net, []).append(who)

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
        if len(group_nets[find(hole(h))].get(net, [])) + sum(len(v) for n, v in group_nets[find(hole(h))].items()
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

COLOUR = {'red': '#d22', 'black': '#222', 'white': '#fff', 'yellow': '#e6c000', 'brown': '#8b4513', 'green': '#2a2', 'blue': '#24c'}
LINK_USE = [('black', 'GND'), ('red', '12 V'), ('red/white', '5 V (red, white band)'), ('yellow', 'fan tach'),
            ('brown', 'PWM, light "-" and analog signals')]
LINK_LEN_EXTRA = 6  # mm: 3 mm bent into each hole


def wire(x1, y1, x2, y2, col, width=3):
    """A link drawn in its colour; 'a/b' is colour a with a band of colour b."""
    base, _, band = col.partition('/')
    out = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{COLOUR[base]}" stroke-width="{width}" stroke-opacity="0.85"/>']
    if band:
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{COLOUR[band]}" stroke-width="{width / 2}" '
                   f'stroke-dasharray="4 6"/>')
    return out


def hole_mm(a, c):
    (ca, ra), (cc, rc) = hole(a), hole(c)
    return math.hypot(ca - cc, ra - rc) * P


S = 22  # px per pitch
M = 40  # margin


def xy(h, mirror=False):
    c, r = hole(h)
    if mirror:
        c = len(COLS) - 1 - c
    return M + c * S, row_y(r)


def row_y(r):
    return M + ((r - 1) if ROW_DOWN else (ROWS - r)) * S


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# label placement where the default one collides (render only)
REF_LEFT = {'R15', 'R10', 'Q1', 'Q2'}   # ref drawn left of its lead: the next column holds R5 / a wire end
PAIR_LABEL_SIDE = {'J6': -1, 'K6': 1}  # main TACH / FAN_PWM wire ends side by side: labels outside the pair


def wire_end(h, net, mirror):
    x, y = xy(h, mirror)
    side = PAIR_LABEL_SIDE[h] * (-1 if mirror else 1) if h in PAIR_LABEL_SIDE else 1
    lx, anchor = (x - 8, 'end') if side < 0 else (x + 8, 'start')
    return [f'<path d="M{x},{y - 7}L{x + 7},{y}L{x},{y + 7}L{x - 7},{y}z" fill="none" stroke="#c0c" stroke-width="2"/>',
            f'<text x="{lx}" y="{y + 12}" font-size="7" fill="#c0c" text-anchor="{anchor}">{esc(net)}</text>']


def panel(b, mirror):
    w, hgt = len(COLS) * S, ROWS * S
    out = [(f'<rect x="{M - S / 2}" y="{M - S / 2}" width="{w}" height="{hgt}" fill="{"#e8d2a8" if mirror else "#f4ecd8"}" '
           f'stroke="#999"/>')]
    is_panel = b is PANEL_BOARD  # panel: drawn columns are its rows 1..6, drawn rows its positions A..AB
    for i, c in enumerate(COLS):
        x = M + (len(COLS) - 1 - i if mirror else i) * S
        c = i + 1 if is_panel else c
        out.append(f'<text x="{x}" y="{M - S + 2}" font-size="10" text-anchor="middle">{c}</text>')
        out.append(f'<text x="{x}" y="{M + ROWS * S + 4}" font-size="10" text-anchor="middle">{c}</text>')
    for r in range(1, ROWS + 1):
        y = row_y(r) + 3
        r = pos_letter(r) if is_panel else r
        out.append(f'<text x="{M - S}" y="{y}" font-size="10" text-anchor="end">{r}</text>')
        out.append(f'<text x="{M + len(COLS) * S}" y="{y}" font-size="10">{r}</text>')
    for c in range(len(COLS)):
        for r in range(1, ROWS + 1):
            x, y = xy(f'{COLS[c]}{r}', mirror)
            out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="#b08850"/>')
    if not mirror:  # hole grid span: width under the column letters, height right of the row numbers
        x0, x1 = M - S / 2, M - S / 2 + w
        y0, y1 = M - S / 2, M - S / 2 + hgt
        yd, xd = y1 + 22, x1 + 26
        arrow = 'stroke="#036" stroke-width="1" marker-start="url(#arr)" marker-end="url(#arr)"'
        out.append(f'<line x1="{x0}" y1="{yd}" x2="{x1}" y2="{yd}" {arrow}/>')
        out.append(f'<text x="{(x0 + x1) / 2}" y="{yd + 12}" font-size="10" fill="#036" text-anchor="middle">'
                   f'{len(COLS)} holes</text>')
        out.append(f'<line x1="{xd}" y1="{y0}" x2="{xd}" y2="{y1}" {arrow}/>')
        out.append(f'<text x="{xd + 10}" y="{(y0 + y1) / 2}" font-size="10" fill="#036" text-anchor="middle" '
                   f'transform="rotate(90 {xd + 10} {(y0 + y1) / 2})">{ROWS} holes, board {b["size"]}</text>')
    if mirror != bool(b.get('buses_inside')):  # bare buses on the face they are soldered on; net name near their start
        for net, pts in b['buses']:
            xys = [xy(h, mirror) for h in pts]
            out.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in xys)}" fill="none" stroke="#9aa" '
                       f'stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
            (x, y), (x2, y2) = xys[:2]
            if y == y2:  # along a row: under the line, half a pitch in (clear of the leads and the row above)
                out.append(f'<text x="{x + math.copysign(S / 2, x2 - x)}" y="{y + 12}" font-size="8" fill="#603" '
                           f'text-anchor="middle" stroke="#fff" stroke-width="2" paint-order="stroke">{esc(net)}'
                           f'</text>')
            else:
                out.append(f'<text x="{x - 8}" y="{y - 6}" font-size="8" fill="#603" text-anchor="end">{esc(net)}'
                           f'</text>')
    if mirror:  # copper side / outer face: leads and wire ends
        for pt in b['parts']:
            for pin, (h, net) in pt['pins'].items():
                x, y = xy(h, True)
                out.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#555"/>')
        for h, net in b['wires']:
            out += wire_end(h, net, True)
        return out
    for pt in b['parts']:
        pins = list(pt['pins'].values())
        if pt['body'] and pt['kind'] in ('xh', 'to220', 'mcu'):  # bodies (XH on the outer face, raised parts)
            bx = [xy(h)[0] for h in pt['body'] | {h for h, _ in pins}]
            by = [xy(h)[1] for h in pt['body'] | {h for h, _ in pins}]
            fill = {'xh': '#888', 'to220': '#333', 'mcu': '#1a5aa8'}[pt['kind']]
            out.append(f'<rect x="{min(bx) - S / 2 + 2}" y="{min(by) - S / 2 + 2}" width="{max(bx) - min(bx) + S - 4}" '
                       f'height="{max(by) - min(by) + S - 4}" fill="{fill}" fill-opacity="0.2" stroke="{fill}"/>')
        if pt['kind'] == 'mcu':
            xs = [xy(h)[0] for h, _ in pins]
            ys = [xy(h)[1] for h, _ in pins]
            out.append(f'<text x="{max(xs) - S * 0.4}" y="{(min(ys) + max(ys)) / 2}" font-size="8" '
                       f'text-anchor="end">micro-USB end &#8594;</text>')
            out.append(f'<text x="{(min(xs) + max(xs)) / 2}" y="{(min(ys) + max(ys)) / 2 + 4}" font-size="11" '
                       f'font-weight="bold" text-anchor="middle">U1 Nano</text>')
            for pin, (h, net) in pt['pins'].items():
                x, y = xy(h)
                top = pin[0] == 'T'
                out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#1a5aa8"/>')
                out.append(f'<text x="{x}" y="{y + (-9 if top else 13)}" font-size="7" text-anchor="middle">'
                           f'{esc(pin[1:])}</text>')
            continue
        if len(pins) >= 2:
            pts = ' '.join(f'{xy(h)[0]},{xy(h)[1]}' for h, _ in pins)
            out.append(f'<polyline points="{pts}" fill="none" stroke="#444" stroke-width="3"/>')
        for pin, (h, net) in pt['pins'].items():
            x, y = xy(h)
            out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#000"/>')
            if pt['kind'] in ('to220', 'xh'):
                out.append(f'<text x="{x + 6}" y="{y - 4}" font-size="7">{esc(pin)}</text>')
        x, y = xy(pins[0][0])
        lx, anchor = (x - 6, 'end') if pt['ref'] in REF_LEFT else (x + 6, 'start')
        out.append(f'<text x="{lx}" y="{y + 10}" font-size="9" font-weight="bold" text-anchor="{anchor}">{pt["ref"]}'
                   f'</text>')
    for h in b.get('keepout', {}):
        x, y = xy(h)
        out.append(f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="#06c" stroke-width="2" stroke-dasharray="3 2"/>')
    for a, c, net, col in b['links']:
        (x1, y1), (x2, y2) = xy(a), xy(c)
        out += wire(x1 + 3, y1, x2 + 3, y2, col)
    for h, net in b['wires']:
        out += wire_end(h, net, False)
    return out


def legend(x, y):
    """Key of the wire colours and marks, under the drawings."""
    out = []
    for i, (col, use_) in enumerate(LINK_USE):
        out += wire(x + i * 170, y, x + i * 170 + 24, y, col, 4)
        out.append(f'<text x="{x + i * 170 + 30}" y="{y + 4}" font-size="11">{esc(use_)}</text>')
    y += 18
    out.append(f'<circle cx="{x + 6}" cy="{y}" r="4" fill="#fff" stroke="#000"/>'
               f'<text x="{x + 16}" y="{y + 4}" font-size="11">part lead</text>'
               f'<line x1="{x + 110}" y1="{y}" x2="{x + 134}" y2="{y}" stroke="#9aa" stroke-width="5"/>'
               f'<text x="{x + 140}" y="{y + 4}" font-size="11">bare tinned bus wire (copper side of the main board, '
               f'inner face of the panel)</text>'
               f'<path d="M{x + 606},{y - 7}L{x + 613},{y}L{x + 606},{y + 7}L{x + 599},{y}z" fill="none" stroke="#c0c" '
               f'stroke-width="2"/><text x="{x + 620}" y="{y + 4}" font-size="11">wire to the other board</text>'
               f'<rect x="{x + 790}" y="{y - 6}" width="20" height="12" fill="#888" fill-opacity="0.2" stroke="#888"/>'
               f'<text x="{x + 816}" y="{y + 4}" font-size="11">body (XH outer face, TO-220, Nano)</text>'
               f'<circle cx="{x + 1046}" cy="{y}" r="6" fill="none" stroke="#06c" stroke-width="2" stroke-dasharray="3 2"/>'
               f'<text x="{x + 1058}" y="{y + 4}" font-size="11">keep free: lid pin</text>')
    y += 18
    out.append(f'<text x="{x}" y="{y + 4}" font-size="11">Net names: L1G / L2G gates of Q1 / Q2; L1- / L2- light '
               f'"-" (switched); L2D drain of Q2 (after R10); FAN_PWM fan PWM after R5; TACH fan tach before R15; '
               f'D2, D3, D5, D6 Nano pins; NTCk divider node; A0-A3 analog pins (after R11-R14).</text>')
    return out


def write_links(path):
    """Cut list of the buses, links and inter-board wires (generated from the hole positions)."""
    rows = ['# Wires of the sidekick boards (generated by tools/board.py, do not edit)', '',
            ('Bare tinned copper wire (~0.6 mm) soldered on every pad it crosses; length = hole to hole + '
            f'{LINK_LEN_EXTRA} mm. Insulated wire colours: hardware-rbd-extension plugin default convention.'), '',
            ('Hole names. Main board: <column A..T><row 1..14>, A1 = front-left corner (panel side), believed to match '
            'the silkscreen, to confirm on the board. Panel: <position A..AB><row 1..6>; the letters are printed along '
            'the long edge (A at the J1 end), the row numbers are our convention (1 = floor edge, 6 = top edge, not '
            'printed); printed face to confirm on the board.'), '']
    for b in BOARDS:
        use(b)
        nm = panel_name if b is PANEL_BOARD else str
        side = 'copper side' if b is BOARD else 'inner face'
        pre = 'M' if b is BOARD else 'P'  # MB# / PB# / PL#: never read as a hole name
        rows += [f'## {b["name"].capitalize()} board: bare buses ({side})', '',
                 '| # | Net | Path | Cut length |', '|---|---|---|---|']
        for i, (net, pts) in enumerate(b['buses'], 1):
            ln = sum(hole_mm(a, c) for a, c in itertools.pairwise(pts)) + LINK_LEN_EXTRA
            rows.append(f'| {pre}B{i} | {net} | {" - ".join(map(nm, pts))} | {ln:.0f} mm |')
        rows.append('')
        if b['links']:
            rows += [f'## {b["name"].capitalize()} board: insulated links', '',
                     '| # | From | To | Net | Colour | Cut length |', '|---|---|---|---|---|---|']
            for i, (a, c, net, col) in enumerate(b['links'], 1):
                rows.append(f'| {pre}L{i} | {nm(a)} | {nm(c)} | {net} | {col.replace("/", ", band ")} | '
                            f'{hole_mm(a, c) + LINK_LEN_EXTRA:.0f} mm |')
            rows.append('')
    rows += ['## Wires between the boards', '',
             ('Insulated stranded wire; main-board end on the copper side, panel end on the inner face. Length: route '
             f'along the box axes + {WIRE_SLACK} mm (ends, slack).'), '',
             '| # | Net | Main board | Panel | Colour | Section | Cut length | Marking |',
             '|---|---|---|---|---|---|---|---|']
    for i, (net, m, p, col, sec) in enumerate(WIRES, 1):
        mark = f'W{i} flag, both ends' if col == 'brown' else 'colour'  # brown wires look alike
        rows.append(f'| W{i} | {net} | {m} | {panel_name(p)} | {col.replace("/", ", band ")} | {sec} | {wire_length(m, p):.0f} mm | {mark} |')
    use(BOARD)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(rows) + '\n')


def render(boards, path):
    """Component sides on the left, copper sides (mirrored) on the right."""
    widths = [len(b['cols']) * S + 2 * M + 30 for b in boards]
    h = max(b['rows'] for b in boards) * S + 2 * M + 110
    total = sum(widths)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{2 * total + 40}" height="{h}" font-family="sans-serif">',
           ('<defs><marker id="arr" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" '
           'orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="#036"/></marker></defs>'),
           '<rect width="100%" height="100%" fill="#fff"/>',
           (f'<text x="{M}" y="{h - 26}" font-size="13">Component side: main board | XH panel, inner face (seen '
           f'from inside the box, turned a quarter turn clockwise: row 1 on the floor, position A at the top)</text>'),
           (f'<text x="{total + 40 + M}" y="{h - 26}" font-size="13">Copper side, mirrored: XH panel outer face | main '
           f'board (bare buses)</text>'),
           (f'<text x="{M}" y="{h - 8}" font-size="11">Pitch 2.54 mm, double-sided plated pads. Cut lengths: '
           f'renders/board_links.md. Hole names: main &lt;column&gt;&lt;row&gt;, believed to match its silkscreen '
           f'(to confirm on the board); panel &lt;position A..AB, printed&gt;&lt;row 1..6, our convention, not '
           f'printed&gt;, printed face to confirm on the board.</text>')]
    out += legend(M, h - 92)
    for x0, bs, mirror in ((0, boards, False), (total + 40, boards[::-1], True)):
        for b in bs:
            use(b)
            w = len(b['cols']) * S + 2 * M + 30
            out.append(f'<g transform="translate({x0},0)">')
            out += panel(b, mirror)
            out.append('</g>')
            x0 += w
    out.append('</svg>')
    use(BOARD)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')


def self_test():
    """A bad board must be caught: a short, a split net, a shared hole, a link under the MCU, a crooked bus."""
    bad = {'parts': [part('X1', 'res', '1k', {'1': ('A1', 'N1'), '2': ('C1', 'N2')}),
                      part('X2', 'res', '1k', {'1': ('A1', 'N1'), '2': ('A3', 'N1')}),
                      part('U9', 'mcu', 'mcu', {}, body={'B2'})],
               'buses': [('N2', ['C1', 'C3']), ('N9', ['A3', 'B3'])], 'wires': [], 'links': [('A2', 'C2', 'N3', 'black')]}
    use({'cols': 'ABC', 'rows': 3})
    errs = check(bad)
    try:
        bus_holes(['A1', 'B2'])
        crooked = False
    except AssertionError:
        crooked = True
    use(BOARD)
    assert any('short' in e for e in errs), errs
    assert any('split' in e for e in errs), errs
    assert any('already taken' in e for e in errs), errs
    assert any('runs under U9' in e for e in errs), errs
    assert crooked
    assert [panel_name(h) for h in ('B4', 'A26', 'F28')] == ['D2', 'Z1', 'AB6']


def main():
    self_test()
    errs = []
    for b in BOARDS:
        use(b)
        errs += [f"{b['name']}: {e}" for e in check(b)]
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    render(BOARDS, 'renders/board.svg')
    xml.dom.minidom.parse('renders/board.svg')  # a malformed SVG fails here, not in the viewer
    write_links('renders/board_links.md')
    print('main board and XH panel OK, renders/board.svg and renders/board_links.md written')


if __name__ == '__main__':
    main()
