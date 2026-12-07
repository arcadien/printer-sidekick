"""Hole-by-hole stripboard plan of the printer-sidekick boards: data, checks, SVG, link list.

Main board: columns A.. from the left of the component side, rows 1.. from the bottom; copper strips run along the
rows. Every outside connection is a JST-XH on a small panel board standing at 90 degrees on the main board (between
columns B and C), joined by a right-angle header in column A: panel position k lands on main-board row k (PANEL).
Run: python3 -I tools/board.py  -> checks, then writes renders/board.svg and renders/board_links.md.
"""
import math
import string
import sys
import xml.dom.minidom

COLS = string.ascii_uppercase[:22]  # A..V
ROWS = 30
P = 2.54

# Arduino Nano type board (ATmega328P + CH340G, micro-USB) on two 15-pin female headers, USB end at the top edge,
# component side up. Usual Nano v3 order: check the silkscreen of the actual board before cutting.
NANO_LEFT = ['D13', '3V3', 'REF', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', '5V', 'RST', 'GND', 'VIN']    # column L, rows 30..16
NANO_RIGHT = ['D12', 'D11', 'D10', 'D9', 'D8', 'D7', 'D6', 'D5', 'D4', 'D3', 'D2', 'GND', 'RST', 'RX0', 'TX1']  # column R, rows 30..16
NANO_NET = {'GND': 'GND', '5V': '5V', 'D2': 'D2', 'D3': 'D3', 'D5': 'D5', 'D6': 'D6',
            'A0': 'A0', 'A1': 'A1', 'A2': 'A2', 'A3': 'A3'}  # other pins: unused (NC)

mcu_pins = {}
for i, name in enumerate(NANO_LEFT):
    mcu_pins['L' + name] = (f'L{30 - i}', NANO_NET.get(name, 'NC'))
for i, name in enumerate(NANO_RIGHT):
    mcu_pins['R' + name] = (f'R{30 - i}', NANO_NET.get(name, 'NC'))

# Panel connectors (JST-XH male, vertical, on the outer face): ref, use, first position, nets in pin order.
# Each connector is followed by one free position (its body is ~3 holes wide per 2 pins). J1 is an XH-3 with 12 V on
# pin 3: the PSU plug cannot go into an XH-2 thermistor socket (12 V on an analog pin would kill the ATmega).
# An XH-3 plug (-, unused, +) can be forced into the XH-4 fan socket, over pins 1-3 or 2-4. J4 is ordered GND, PWM,
# 12V, TACH: over 1-3 the plug's - meets GND and + meets 12 V (harmless); over 2-4, - meets PWM (through R5 1k) and +
# meets TACH (through R15 4.7k): a few mA into the clamp diodes, survivable.
PANEL = [
    ('J1', '12 V in (XH-3: pin 2 unused, keying)', 1, ['GND', 'NC', '12V']),
    ('J2', 'light 1 (12 V LED strip, 1 A max)', 5, ['12V', 'L1-']),
    ('J3', 'light 2 (1 A max)', 8, ['12V', 'L2-']),
    ('J4', 'fan, re-crimped (1 GND, 2 PWM, 3 +12 V, 4 tach)', 11, ['GND', 'FAN_PWM', '12V', 'TACH']),
    ('J5', 'NTC1 (MOSFET heatsink)', 16, ['GND', 'NTC1']),
    ('J6', 'NTC2 (housing)', 19, ['GND', 'NTC2']),
    ('J7', 'NTC3 (bed "-" terminal)', 22, ['GND', 'NTC3']),
    ('J8', 'NTC4 (spare)', 25, ['GND', 'NTC4']),
]
header_pins = {f'{r0 + i}': (f'A{r0 + i}', net) for _, _, r0, nets in PANEL for i, net in enumerate(nets)}


def part(ref, kind, value, pins, note='', body=()):
    """pins: {pin: (hole, net)}; body: holes covered by the body (no other lead there)."""
    return dict(ref=ref, kind=kind, value=value, pins=pins, note=note, body=set(body))


def span(col, r0, r1, cols=1):
    """Holes of a body: `cols` columns centred on `col`, rows r0..r1."""
    c = COLS.index(col)
    return {f'{COLS[c + d]}{r}' for d in range(-(cols // 2), cols // 2 + 1) for r in range(r0, r1 + 1)}


NTC_ROWS = ((1, 16), (2, 19), (3, 22), (4, 25))  # rows r (GND), r+1 (node NTCk), r+2 (5V)

BOARD = dict(
    name='main', cols=COLS, rows=ROWS,
    size='22 x 30 holes (55.9 x 76.2 mm)',
    note='column B under the header plastic and column C under the panel stay free',
    parts=[
        part('U1', 'mcu', 'Arduino Nano type (ATmega328P + CH340G)', mcu_pins,
             'on 2 x 15-pin female headers; micro-USB at the top edge',
             body={f'{c}{r}' for c in 'LMNOPQR' for r in range(16, 31)} - {h for h, _ in mcu_pins.values()}),
        part('P1', 'header', 'right-angle male 2.54 mm, one piece per XH', header_pins, 'to the XH panel; plastic over column B',
             body={f'B{r}' for r in range(1, ROWS + 1)}),
        # lights: low-side IRLZ44N (logic-level, 1 A max per light), 10k gate pull-down, 220R gate series (gate charge peak
        # under the pin's 40 mA). shortcut: holes below are the old TO-92 footprint (D G S); the TO-220 (G D S, laid flat)
        # is placed in the perfboard redesign
        part('Q1', 'to92', 'IRLZ44N', {'D': ('H6', 'L1-'), 'G': ('H7', 'L1G'), 'S': ('H8', 'GND')}, 'TO-220 placement: perfboard redesign'),
        part('R1', 'res', '10k', {'1': ('I7', 'L1G'), '2': ('I8', 'GND')}, 'gate pull-down, standing'),
        part('R2', 'res', '220R', {'1': ('K7', 'L1G'), '2': ('M7', 'D6')}, 'gate series, standing'),
        part('Q2', 'to92', 'IRLZ44N', {'D': ('H9', 'L2D'), 'G': ('H10', 'L2G'), 'S': ('H11', 'GND')},
             'TO-220 placement: perfboard redesign'),
        part('R3', 'res', '10k', {'1': ('I10', 'L2G'), '2': ('I11', 'GND')}, 'gate pull-down, standing'),
        part('R4', 'res', '220R', {'1': ('K10', 'L2G'), '2': ('M10', 'D5')}, 'gate series, standing'),
        part('R5', 'res', '1k', {'1': ('E12', 'FAN_PWM'), '2': ('G12', 'D3')}, 'fan PWM series, standing'),
        part('R15', 'res', '4.7k', {'1': ('E14', 'TACH'), '2': ('G14', 'D2')},
             'tach series protection, standing (D2 internal pull-up still reads the fan)'),
        part('R10', 'res', '0R wire link for a 12 V LED strip (R_IR for bare IR LEDs)', {'1': ('E9', 'L2-'), '2': ('G9', 'L2D')},
             'light 2 series resistor, at the board end, standing'),
    ] + [p for k, r in NTC_ROWS for p in (
        part(f'R{5 + k}', 'res', '47k', {'1': (f'D{r + 1}', f'NTC{k}'), '2': (f'D{r + 2}', '5V')}, f'NTC{k} pull-up, standing'),
        part(f'C{k}', 'cap', '100n', {'1': (f'E{r + 1}', f'NTC{k}'), '2': (f'E{r}', 'GND')}, 'ceramic, 2.54 mm'),
        # 10k between the divider node and the analog pin: limits the current if 12 V ever reaches the node
        part(f'R{10 + k}', 'res', '10k', {'1': (f'K{23 + k}', f'A{4 - k}'), '2': (f'I{23 + k}', f'NTC{k}')},
             f'A{4 - k} series protection, standing'))],
    # strip cuts (copper side): H (rows 16-27) and O (rows 16-30) split NTC block | Nano left row | Nano right row
    cuts=[f'H{r}' for r in range(16, 28)] + [f'O{r}' for r in range(16, 31)]
         + ['F8', 'F9', 'F12', 'F14', 'L7', 'L10']  # F8: 12 V | GND of Q1; F9: R10; F12: R5; F14: R15; L7, L10: gates
         + [f'J{r}' for r in range(24, 28)],  # 10k series resistors of A0-A3
    # insulated wire links on the component side: (hole, hole, net, colour); colours: hardware-rbd-extension plugin default convention
    links=[
        ('E3', 'E5', '12V', 'red'), ('E5', 'E8', '12V', 'red'), ('E8', 'E13', '12V', 'red'),
        ('J1', 'J8', 'GND', 'black'), ('J8', 'J11', 'GND', 'black'), ('J17', 'J11', 'GND', 'black'),
        ('G11', 'F16', 'GND', 'black'), ('F16', 'F19', 'GND', 'black'), ('F19', 'F22', 'GND', 'black'),
        ('F22', 'F25', 'GND', 'black'),
        ('G18', 'G21', '5V', 'red/white'), ('G21', 'G24', '5V', 'red/white'), ('G24', 'G27', '5V', 'red/white'),
        ('I19', 'G18', '5V', 'red/white'),
        # D2, D3, D5, D6: straight down beside the Nano, nested (no crossing), never under its right header
        ('S20', 'S14', 'D2', 'yellow'), ('T21', 'T12', 'D3', 'brown'),
        ('U23', 'U10', 'D5', 'brown'), ('V24', 'V7', 'D6', 'brown'),
        ('I24', 'F17', 'NTC1', 'brown'), ('I25', 'F20', 'NTC2', 'brown'), ('I26', 'F23', 'NTC3', 'brown'),
        ('I27', 'F26', 'NTC4', 'brown'),
    ],
    # holes kept free: under the enclosure lid's hold-down pins (mechanicals/enclosure.scad), and under the Nano's
    # mounting holes if they land on the grid (assumed L15 / R15, to check on the real board)
    keepout={'D1': 'lid pin', 'J30': 'lid pin', 'V1': 'lid pin', 'V30': 'lid pin',
             'L15': 'Nano mounting hole (optional standoff)', 'R15': 'Nano mounting hole (optional standoff)'},
)

# XH panel: outer face = component side (XH, header plastic), copper on the inner face (toward the main board).
# Drawn unfolded beside the main board: panel position k on drawing row k, column A = header legs (panel's bottom
# row), column C = XH pins (panel's 3rd row). Strips run along the drawing rows: one strip per position.
PANEL_BOARD = dict(
    name='panel', cols='ABCD', rows=26,
    size='4 x 26 holes (10.2 x 66.0 mm)',
    note='stands at 90 degrees between main-board columns B and C, XH facing out',
    parts=[part('P1', 'header', 'right-angle male 2.54 mm, plastic on the outer face', dict(header_pins),
                'legs into main-board column A')]
    + [part(ref, 'xh', f'JST-XH {len(nets)}-pin male, vertical',
            {str(i + 1): (f'C{r0 + i}', net) for i, net in enumerate(nets)}, use,
            body=span('C', r0, r0 + len(nets) - 1, 3) - {f'C{r0 + i}' for i in range(len(nets))})
       for ref, use, r0, nets in PANEL],
    cuts=[], links=[],
    split_ok=True,  # GND and 12V strips of the panel are joined on the main board, through the header
)

BOARDS = [BOARD, PANEL_BOARD]


def use(b):
    """Point the grid helpers (hole, segments, drawing) at board b."""
    global COLS, ROWS
    COLS, ROWS = b['cols'], b['rows']


def crosscheck():
    """The header pin at each position carries the same net on both boards."""
    main = {h: net for h, net in BOARD['parts'][1]['pins'].values()}
    pan = {h: net for h, net in PANEL_BOARD['parts'][0]['pins'].values()}
    return [f'header {h}: {main.get(h)} on the main board, {pan.get(h)} on the panel'
            for h in sorted(set(main) | set(pan)) if main.get(h) != pan.get(h)]


def hole(h):
    c, r = COLS.index(h[0]), int(h[1:])
    assert 1 <= r <= ROWS, h
    return c, r


def segments(cuts):
    """Map each hole to its strip segment id: (row, first column of the segment)."""
    seg = {}
    cut = {hole(h) for h in cuts}
    for r in range(1, ROWS + 1):
        start = 0
        for c in range(len(COLS)):
            if (c, r) in cut:
                start = c + 1
                continue
            seg[(c, r)] = (r, start)
    return seg


def check(b):
    errs = []
    seg = segments(b['cuts'])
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
    ends = {}    # hole -> number of wire ends
    where = {}   # net -> groups
    cutset = {hole(h) for h in b['cuts']}

    def at(h, what):
        p = hole(h)
        if p in cutset:
            errs.append(f'{what}: hole {h} is a strip cut')
            return None
        return seg[p]

    for pt in b['parts']:
        for pin, (h, net) in pt['pins'].items():
            name = f"{pt['ref']}.{pin}"
            if h in leads:
                errs.append(f'{name}: hole {h} already taken by {leads[h]}')
            leads[h] = name
            at(h, name)
    for a, c, net, _ in b['links']:
        for h in (a, c):
            ends[h] = ends.get(h, 0) + 1
            if ends[h] + (h in leads) > 2:
                errs.append(f'link {a}-{c}: hole {h} takes more than two leads / wire ends')
        sa, sc = at(a, f'link {a}-{c}'), at(c, f'link {a}-{c}')
        if sa and sc:
            union(sa, sc)
    for pt in b['parts']:  # pins of one net on a module are joined on its own PCB (the Nano's two GND, two RST)
        if pt['kind'] == 'mcu':
            first = {}
            for h, net in pt['pins'].values():
                if net != 'NC' and seg.get(hole(h)):
                    union(first.setdefault(net, seg[hole(h)]), seg[hole(h)])
    for pt in b['parts']:
        for h in pt['body']:
            if h in leads and not leads[h].startswith(pt['ref'] + '.'):
                errs.append(f"{leads[h]}: hole {h} under the body of {pt['ref']}")
            if h in ends:
                errs.append(f"wire end in hole {h} under the body of {pt['ref']}")
    for a, c, _, _ in b['links']:  # a straight link must not run under a raised body (the Nano on its headers)
        (x1, y1), (x2, y2) = hole(a), hole(c)
        n = 4 * max(abs(x2 - x1), abs(y2 - y1))
        path = {(round(x1 + (x2 - x1) * i / n), round(y1 + (y2 - y1) * i / n)) for i in range(1, n)}
        for pt in b['parts']:
            if pt['kind'] == 'mcu' and path & {hole(h) for h in pt['body'] | {h for h, _ in pt['pins'].values()}}:
                errs.append(f"link {a}-{c} runs under {pt['ref']}")
    for h, why in b.get('keepout', {}).items():
        if h in leads or h in ends:
            errs.append(f'hole {h} is kept free ({why}) but holds {leads.get(h, "a wire end")}')

    # nets per connected group
    group_nets = {}
    for pt in b['parts']:
        for pin, (h, net) in pt['pins'].items():
            s = seg.get(hole(h))
            if s is None:
                continue
            g = find(s)
            group_nets.setdefault(g, {}).setdefault(net, []).append(f"{pt['ref']}.{pin}")
    for a, c, net, _ in b['links']:
        s = seg.get(hole(a))
        if s is not None:
            group_nets.setdefault(find(s), {}).setdefault(net, []).append(f'link {a}-{c}')
    for g, ns in group_nets.items():
        real = {n: v for n, v in ns.items() if n != 'NC'}
        if len(real) > 1 or (real and 'NC' in ns):
            errs.append('short: ' + '; '.join(f"{n} ({', '.join(v)})" for n, v in ns.items()))
        for n in real:
            where.setdefault(n, set()).add(g)
    for n, gs in where.items():
        if len(gs) > 1 and not b.get('split_ok'):
            errs.append(f'net {n} split into {len(gs)} unconnected groups')
    return errs


# ---- drawing ----

COLOUR = dict(red='#d22', black='#222', white='#fff', yellow='#e6c000', brown='#8b4513', green='#2a2', blue='#24c')
LINK_USE = [('black', 'GND'), ('red', '12 V'), ('red/white', '5 V (red, white band)'), ('yellow', 'fan tach'),
            ('brown', 'PWM and analog signals')]
LINK_LEN_EXTRA = 6  # mm: 3 mm bent into each hole


def wire(x1, y1, x2, y2, col, width=3):
    """A link drawn in its colour; 'a/b' is colour a with a band of colour b."""
    base, _, band = col.partition('/')
    out = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{COLOUR[base]}" stroke-width="{width}" stroke-opacity="0.85"/>']
    if band:
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{COLOUR[band]}" stroke-width="{width / 2}" '
                   f'stroke-dasharray="4 6"/>')
    return out


def link_length(a, c):
    """Cut length of a link in mm: straight distance between the holes plus the ends."""
    (ca, ra), (cc, rc) = hole(a), hole(c)
    return math.hypot(ca - cc, ra - rc) * P + LINK_LEN_EXTRA
S = 22  # px per pitch
M = 40  # margin


def xy(h, mirror=False):
    c, r = hole(h)
    if mirror:
        c = len(COLS) - 1 - c
    return M + c * S, M + (ROWS - r) * S


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def panel(b, mirror):
    w, hgt = len(COLS) * S, ROWS * S
    out = [f'<rect x="{M - S / 2}" y="{M - S / 2}" width="{w}" height="{hgt}" fill="#f4ecd8" stroke="#999"/>']
    for r in range(1, ROWS + 1):  # strips
        y = M + (ROWS - r) * S
        out.append(f'<rect x="{M - S / 2 + 2}" y="{y - S / 2 + 3}" width="{w - 4}" height="{S - 6}" '
                   f'fill="{"#e8b98a" if mirror else "#efe2c8"}"/>')
    for i, c in enumerate(COLS):
        x = M + (len(COLS) - 1 - i if mirror else i) * S
        out.append(f'<text x="{x}" y="{M - S + 2}" font-size="10" text-anchor="middle">{c}</text>')
        out.append(f'<text x="{x}" y="{M + ROWS * S + 4}" font-size="10" text-anchor="middle">{c}</text>')
    for r in range(1, ROWS + 1):
        y = M + (ROWS - r) * S + 3
        out.append(f'<text x="{M - S}" y="{y}" font-size="10" text-anchor="end">{r}</text>')
        out.append(f'<text x="{M + len(COLS) * S}" y="{y}" font-size="10">{r}</text>')
    for c in range(len(COLS)):
        for r in range(1, ROWS + 1):
            x, y = xy(f'{COLS[c]}{r}', mirror)
            out.append(f'<circle cx="{x}" cy="{y}" r="2" fill="#555"/>')
    for h in b['cuts']:
        x, y = xy(h, mirror)
        if mirror:
            out.append(f'<path d="M{x - 7},{y - 7}L{x + 7},{y + 7}M{x + 7},{y - 7}L{x - 7},{y + 7}" stroke="#c00" stroke-width="3"/>')
    if not mirror:  # board dimensions: width under the column letters, height right of the row numbers
        x0, x1 = M - S / 2, M - S / 2 + w
        y0, y1 = M - S / 2, M - S / 2 + hgt
        yd, xd = y1 + 22, x1 + 26
        arrow = 'stroke="#036" stroke-width="1" marker-start="url(#arr)" marker-end="url(#arr)"'
        out.append(f'<line x1="{x0}" y1="{yd}" x2="{x1}" y2="{yd}" {arrow}/>')
        out.append(f'<text x="{(x0 + x1) / 2}" y="{yd + 12}" font-size="10" fill="#036" text-anchor="middle">'
                   f'{len(COLS) * P:.1f} mm ({len(COLS)} holes)</text>')
        out.append(f'<line x1="{xd}" y1="{y0}" x2="{xd}" y2="{y1}" {arrow}/>')
        out.append(f'<text x="{xd + 10}" y="{(y0 + y1) / 2}" font-size="10" fill="#036" text-anchor="middle" '
                   f'transform="rotate(90 {xd + 10} {(y0 + y1) / 2})">{ROWS * P:.1f} mm ({ROWS} holes)</text>')
    if mirror:
        # net name at the start of every used strip segment
        seg = segments(b['cuts'])
        named = {}
        for pt in b['parts']:
            for pin, (h, net) in pt['pins'].items():
                if net != 'NC':
                    named.setdefault(seg[hole(h)], net)
        for (r, start), net in named.items():
            x, y = xy(f'{COLS[start]}{r}', mirror)
            out.append(f'<text x="{x - 8}" y="{y - 4}" font-size="8" fill="#603" text-anchor="end">{esc(net)}</text>')
        for pt in b['parts']:
            for pin, (h, net) in pt['pins'].items():
                x, y = xy(h, mirror)
                out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#999" stroke="#333"/>')
        for a, c, net, col in b['links']:
            for h in (a, c):
                x, y = xy(h, mirror)
                out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{COLOUR[col.split("/")[0]]}" stroke="#333"/>')
        return out
    for pt in b['parts']:
        pins = list(pt['pins'].values())
        if pt['kind'] == 'mcu':
            xs = [xy(h)[0] for h, _ in pins]
            ys = [xy(h)[1] for h, _ in pins]
            out.append(f'<rect x="{min(xs) - S * 0.7}" y="{min(ys) - S * 1.2}" width="{max(xs) - min(xs) + S * 1.4}" '
                       f'height="{max(ys) - min(ys) + S * 1.9}" fill="#1a5aa8" fill-opacity="0.25" stroke="#1a5aa8"/>')
            out.append(f'<text x="{(min(xs) + max(xs)) / 2}" y="{min(ys) - 6}" font-size="8" text-anchor="middle">'
                       f'micro-USB end, top edge</text>')
            out.append(f'<text x="{(min(xs) + max(xs)) / 2}" y="{max(ys) + S * 0.6}" font-size="9" font-weight="bold" '
                       f'text-anchor="middle">U1 Nano</text>')
            for pin, (h, net) in pt['pins'].items():
                x, y = xy(h)
                left = pin[0] == 'L'
                out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#1a5aa8"/>')
                out.append(f'<text x="{x + (8 if left else -8)}" y="{y + 3}" font-size="8" '
                           f'text-anchor="{"start" if left else "end"}">{esc(pin[1:])}</text>')
            continue
        if pt['body'] and pt['kind'] in ('xh', 'header'):  # XH bodies; header plastic (keep-out)
            bx = [xy(h)[0] for h in pt['body']]
            by = [xy(h)[1] for h in pt['body']]
            fill = '#888' if pt['kind'] == 'xh' else '#c66'
            out.append(f'<rect x="{min(bx) - S / 2 + 2}" y="{min(by) - S / 2 + 2}" width="{max(bx) - min(bx) + S - 4}" '
                       f'height="{max(by) - min(by) + S - 4}" fill="{fill}" fill-opacity="0.3" stroke="{fill}"/>')
        if len(pins) >= 2 and pt['kind'] != 'header':  # the header is in pieces: no line across the free positions
            pts = ' '.join(f'{xy(h)[0]},{xy(h)[1]}' for h, _ in pins)
            out.append(f'<polyline points="{pts}" fill="none" stroke="#444" stroke-width="3"/>')
        for pin, (h, net) in pt['pins'].items():
            x, y = xy(h)
            out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#000"/>')
            if pt['kind'] in ('to92', 'header', 'xh'):
                out.append(f'<text x="{x + 6}" y="{y - 4}" font-size="7">{esc(pin)}</text>')
        x, y = xy(pins[0][0])
        out.append(f'<text x="{x + 6}" y="{y + 10}" font-size="9" font-weight="bold">{pt["ref"]}</text>')
    for h in b.get('keepout', {}):  # lid pins and Nano mounting holes
        x, y = xy(h)
        out.append(f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="#06c" stroke-width="2" stroke-dasharray="3 2"/>')
    for a, c, net, col in b['links']:
        (x1, y1), (x2, y2) = xy(a), xy(c)
        out += wire(x1, y1, x2, y2, col)
        for x, y in ((x1, y1), (x2, y2)):
            out.append(f'<circle cx="{x}" cy="{y}" r="3" fill="{COLOUR[col.split("/")[0]]}"/>')
    return out


def legend(x, y):
    """Key of the link colours and dot types, under the drawings."""
    out = []
    for i, (col, use_) in enumerate(LINK_USE):
        out += wire(x + i * 150, y, x + i * 150 + 24, y, col, 4)
        out.append(f'<text x="{x + i * 150 + 30}" y="{y + 4}" font-size="11">{esc(use_)}</text>')
    y += 18
    out.append(f'<circle cx="{x + 6}" cy="{y}" r="4" fill="#fff" stroke="#000"/>'
               f'<text x="{x + 16}" y="{y + 4}" font-size="11">part lead (component side)</text>'
               f'<circle cx="{x + 206}" cy="{y}" r="4" fill="#999" stroke="#333"/>'
               f'<text x="{x + 216}" y="{y + 4}" font-size="11">lead seen from the copper side</text>'
               f'<rect x="{x + 430}" y="{y - 6}" width="20" height="12" fill="#c66" fill-opacity="0.3" stroke="#c66"/>'
               f'<text x="{x + 456}" y="{y + 4}" font-size="11">header plastic: keep column B free; column C free '
               f'under the panel</text>'
               f'<rect x="{x + 860}" y="{y - 6}" width="20" height="12" fill="#888" fill-opacity="0.3" stroke="#888"/>'
               f'<text x="{x + 886}" y="{y + 4}" font-size="11">XH body</text>'
               f'<circle cx="{x + 966}" cy="{y}" r="6" fill="none" stroke="#06c" stroke-width="2" stroke-dasharray="3 2"/>'
               f'<text x="{x + 978}" y="{y + 4}" font-size="11">keep free: lid pin, Nano mounting hole</text>')
    y += 18
    out.append(f'<text x="{x}" y="{y + 4}" font-size="11">Net names: L1G / L2G gates of Q1 / Q2; L1- / L2- light '
               f'"-" (switched); L2D drain of Q2 (after R10); FAN_PWM fan PWM after R5; TACH fan tach before R15; D2, D3, D5, D6 Nano pins; '
               f'NTCk divider node; A0-A3 analog pins (after R11-R14).</text>')
    return out


def write_links(path):
    """Cut list of the main-board links (generated: lengths from the hole positions)."""
    use(BOARD)
    rows = ['# Main-board wire links (generated by tools/board.py, do not edit)', '',
            f'Insulated solid wire on the component side; length = distance between the holes + {LINK_LEN_EXTRA} mm '
            '(3 mm into each hole). Colours: hardware-rbd-extension plugin default convention.', '',
            '| # | From | To | Net | Colour | Cut length |', '|---|---|---|---|---|---|']
    for i, (a, c, net, col) in enumerate(BOARD['links'], 1):
        name = net
        colour = col.replace('/', ', band ')
        # W, not L: "L15" would read as the column-L hole
        rows.append(f'| W{i} | {a} | {c} | {name} | {colour} | {link_length(a, c):.0f} mm |')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(rows) + '\n')


def render(boards, path):
    """Component sides on the left, copper sides (mirrored) on the right; boards side by side, rows aligned."""
    widths = [len(b['cols']) * S + 2 * M for b in boards]
    h = max(b['rows'] for b in boards) * S + 2 * M + 110
    total = sum(widths)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{2 * total + 40}" height="{h}" font-family="sans-serif">',
           '<defs><marker id="arr" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" '
           'orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="#036"/></marker></defs>',
           '<rect width="100%" height="100%" fill="#fff"/>',
           f'<text x="{M}" y="{h - 26}" font-size="13">Component side: XH panel (unfolded, outer face) | main board</text>',
           f'<text x="{total + 40 + M}" y="{h - 26}" font-size="13">Copper side, mirrored: main board | XH panel '
           f'(red X: strip cuts; net name at the start of each segment)</text>',
           f'<text x="{M}" y="{h - 8}" font-size="11">Pitch 2.54 mm; boards cut half a pitch beyond the outer holes. Panel position k = main-board row k. Panel column A: header legs '
           f'(its bottom row), column C: XH pins (its 3rd row). Link lengths: renders/board_links.md.</text>']
    out += legend(M, h - 92)
    x0 = 0
    for b, w in zip(boards[::-1], widths[::-1]):  # panel on the left of the main board, as mounted
        use(b)
        out.append(f'<g transform="translate({x0},{(max(bb["rows"] for bb in boards) - b["rows"]) * S})">')
        out += panel(b, False)
        out.append('</g>')
        x0 += w
    x0 = total + 40
    for b, w in zip(boards, widths):  # mirrored: the panel ends up on the right
        use(b)
        out.append(f'<g transform="translate({x0},{(max(bb["rows"] for bb in boards) - b["rows"]) * S})">')
        out += panel(b, True)
        out.append('</g>')
        x0 += w
    out.append('</svg>')
    use(BOARD)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')


def self_test():
    """A bad board must be caught: a short, a split net, a shared hole, a link under the MCU."""
    bad = dict(parts=[part('X1', 'res', '1k', {'1': ('A1', 'N1'), '2': ('C1', 'N2')}),
                      part('X2', 'res', '1k', {'1': ('A1', 'N1'), '2': ('A3', 'N1')}),
                      part('U9', 'mcu', 'mcu', {}, body={'B2'})],
               cuts=[], links=[('A2', 'C2', 'N3', 'black')])
    use(dict(cols='ABC', rows=3))
    errs = check(bad)
    use(BOARD)
    assert any('short' in e for e in errs), errs
    assert any('split' in e for e in errs), errs
    assert any('already taken' in e for e in errs), errs
    assert any('runs under U9' in e for e in errs), errs


def main():
    self_test()
    errs = []
    for b in BOARDS:
        use(b)
        errs += [f"{b['name']}: {e}" for e in check(b)]
    errs += crosscheck()
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    render(BOARDS, 'renders/board.svg')
    xml.dom.minidom.parse('renders/board.svg')  # a malformed SVG fails here, not in the viewer
    write_links('renders/board_links.md')
    print('main board and XH panel OK, renders/board.svg and renders/board_links.md written')


if __name__ == '__main__':
    main()
