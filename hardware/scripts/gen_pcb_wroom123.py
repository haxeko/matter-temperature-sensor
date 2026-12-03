#!/usr/bin/env python3
"""
Build hardware/wroom123/kicad/th_sensor_h2w123.kicad_pcb: TH-SENSOR-H2W-123 Rev B, the ESP32-H2-WROOM-02C board
for one CR123A cell that sits BESIDE the board (docs/hardware.md).

Rev B (user, 2026-12-03): one 47 uF 0805 at the converter input (C2) and one on the rail (C21) instead of
2 x 100 uF 1206 each (C3 and C22 gone, docs/decisions.md D36), and the parts rearranged so that the cell sits on
the RIGHT, away from the SHT40 and the antenna. The module is turned 90 degrees anticlockwise and sits in the
top-left corner with its antenna overhanging the LEFT edge (ESP32-H2 Hardware Design Guidelines, "Positioning a
Module on a Base Board", feed point on the right: position 3 of the figure turned with the board; the feed point
is now next to the top edge). The SHT40 tongue stays in the bottom-left corner, below the antenna side; the
side-push button stays on the bottom edge; the cell wire pads BT1 are on the right edge, next to the converter
input. The converter block is the Rev A block turned 180 degrees (input on the right).

Size: 22.0 x 39.0 mm, 28.0 mm wide with the 6 mm antenna overhang. The width is the module (14.8 mm of courtyard)
plus the crystal / LED / supervisor column at its right pins; the height is the module, the row of 0603 parts at
its bottom pins, the converter and the tongue. With the CR123A holder (18.2 x 43.3 mm, e.g. MYOUNG BH-123A-A1CJ002)
0.3 mm to the right the device is 46.5 x 43.3 mm; the cell is 22 mm from the antenna and 17 mm from the SHT40.

Mounting: on a wall, back to the wall, sensor and button down, antenna to the left.

All parts are on the front. The debug pads J1 and the test pads are bare pads on the BACK (nothing is fitted
there). Two layers, 1.6 mm FR-4, JLC 2-layer standard process: 0.6 mm / 0.3 mm vias.
  F.Cu    parts, routing, GND pour (solid under the module: no tracks there)
  B.Cu    routing, J1 and test pads, GND pour
Coordinates are relative to the board's top-left corner (KiCad y down), as in gen_pcb.py.

Usage: TH_VARIANT=wroom123 python3 gen_pcb_wroom123.py [--no-route] [--silk-draft] [--place-only]
"""
import math
import os
import subprocess
import sys

if os.environ.get("TH_VARIANT", "wroom123") != "wroom123":
    raise SystemExit("gen_pcb_wroom123.py builds the CR123A board: run it with TH_VARIANT=wroom123")
os.environ["TH_VARIANT"] = "wroom123"

import pcbnew  # noqa: E402

import design as D  # noqa: E402
import gen_pcb as G  # noqa: E402  (helpers; its module-level placement is for Rev B and is not used here)

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.join(D.HW_DIR, "kicad")
PCB = os.path.join(KDIR, D.PROJECT + ".kicad_pcb")
SCH = os.path.join(KDIR, D.PROJECT + ".kicad_sch")
REPORTS = os.path.join(D.HW_DIR, "reports")
OX, OY = G.OX, G.OY
W = 22.0                         # see the size note above
H = 39.0                         # less than the 43.3 mm of the CR123A holder beside it
# gen_pcb's helpers read these module globals
G.KDIR, G.SCH, G.PCB, G.PROJ_FP = KDIR, SCH, PCB, os.path.join(KDIR, "lib", "th_sensor.pretty")
G.W, G.H = W, H
V, mm = G.V, G.mm
CU2 = ("F.Cu", "B.Cu")
SIGNAL_W, POWER_W = 0.25, 0.4
VIA_S = (0.6, 0.3)               # JLC 2-layer standard: 0.3 mm hole, 0.6 mm pad (gen_project.py, Rev B rules)
CORNER_R = 1.5

# ------------------------------------------------------------------ module, sensor tongue
# Module turned 90 degrees anticlockwise (orientation 90): footprint (lx, ly) -> board (MX + ly, MY - lx). Its
# antenna (ly -10.05 .. -3.95) overhangs the left edge, the body starts at x = 0; the top row of pads (pins
# 20-28) is 0.3 mm from the top edge as pad 28 was from the right edge on Rev A.
MOD = (4.0, 9.8)
MX, MY = MOD


def mod(lx, ly):
    """Module footprint coordinates -> board coordinates."""
    return (round(MX + ly, 4), round(MY - lx, 4))


ROW_Y = round(MY + 8.75 + 2.5, 4)     # 0603 row under the bottom pins (1-9 at y = 18.55)
# SHT40 tongue in the bottom-left corner: x 0..TX, y H-TY..H. A 1 mm slot runs in from the left edge above the
# tongue and turns down along its right side; it stops BY above the bottom edge, which leaves the bridge
# (x TX..TX+1, y H-BY..H) as the only connection to the board. As on Rev A.
TONGUE = dict(tx=6.6, ty=5.4, by=2.6, sw=1.0)

PLACE = {}


def at(ref, x, y, rot=0, back=False):
    PLACE[ref] = (round(x, 4), round(y, 4), rot, back)


def low(x, y):
    """H2W tongue coordinates (top-left corner, y from the top edge) -> this board (y from the bottom edge)."""
    return (round(x, 4), round(H - y, 4))


at("U4", *MOD, 90)
# Row under the module's bottom pins: the Rev A column turned with the module, the part pad that belongs to the pin
# faces it. Pins 5/6 (I2C) leave through a via under the module (SDA) and one between R31 and R24 (SCL).
at("C24", 1.1, ROW_Y, 270)              # pad 1 (+3V3) next to pin 1
at("C25", 2.65, ROW_Y, 270)             # pad 1 (EN) next to pin 2
# sense divider around its hold capacitor: the three VBAT_SENSE pads in one line next to pin 4
# the filter cap before the divider: its ground pad sits beside C25's and is tied to it, so SNS_LO, which leaves
# R32 outwards, does not close it off from the pour
at("C31", 4.225, ROW_Y, 270)            # pad 1 (VBAT_SENSE) towards the module, pad 2 (GND) beside C25's
at("R32", 5.8, ROW_Y, 270)              # pad 1 (VBAT_SENSE) under pin 4, pad 2 (SNS_LO) outside
at("R31", 7.375, ROW_Y, 90)             # pad 2 (VBAT_SENSE) on the module side, pad 1 (VBAT) outside
at("R24", 10.1, ROW_Y, 90)              # pad 2 (STRAP_GPIO8) next to pin 7
at("R23", 11.65, ROW_Y, 90)             # pad 2 (BTN_USER) next to pin 8
at("R35", 13.3, ROW_Y, 270)             # pad 1 (VBAT_MEAS_EN) towards pin 10
# column at the module's right pins (10-19): sense switch, 32.768 kHz crystal at pins 11/12, 10 uF at pin 14,
# LED at pin 15, supervisor at the top (Rev A's row under the module, turned with it)
at("Q3", 16.8, 19.4, 270)               # gate (pad 1) towards pin 10, drain (pad 3) down
at("Y1", 16.4, 14.3, 270)               # pad 1 (XTAL_32K_P) down, next to pin 11; pad 2 next to pin 12
at("C27", 19.1, 16.3, 0)                # load caps beyond the crystal, signal pad towards it
at("C28", 19.1, 12.3, 0)
at("C23", 16.3, 10.55, 0)               # 10 uF at pin 14, pad 1 (+3V3) towards it
at("R25", 16.4, 9.0, 180)
at("D3", 19.4, 9.0, 180)
at("U3", 16.75, 5.9, 90)
at("C26", 16.45, 2.8, 180)
at("R22", 19.5, 5.8, 90)                # pad 1 (nRST) next to the supervisor's output, pad 2 (EN) up
# converter: the Rev A block turned 180 degrees, input on the right. BLOCK_PLACE is in the block's own frame
# (input on the left, as in gen_pcb.py) and block_xy() turns it; C3 and C22 are gone, C2 and C21 are 0805.
BLOCK = dict(ux=10.0, uy=28.5)
BLOCK_PLACE = [("U1", 0.0, 0.0, 90), ("L1", 0.0, -3.15, 0), ("C1", -2.4, -0.45, 270), ("C2", -4.6, -0.275, 270),
               ("Q1", -7.65, -0.275, 180), ("C4", 2.7, -0.25, 270), ("C21", 4.75, -0.25, 270),
               ("R21", 6.9, -0.3, 270), ("R2", 0.0, 3.6, 270), ("R3", 1.65, 3.6, 270), ("R4", 3.3, 3.6, 270)]


def block_xy(x, y):
    return round(BLOCK["ux"] - x, 4), round(BLOCK["uy"] - y, 4)


for ref, x, y, rot in BLOCK_PLACE:
    at(ref, *block_xy(x, y), (rot + 180) % 360)
# cell input on the right edge: wire pads, fuse, current-measurement link beside the reverse-polarity FET
at("BT1", 20.5, 22.4, 0)                # pad 1 (+, square) up, pad 2 (-) below
at("F1", 17.6, 24.0, 270)               # pad 1 (VCELL) up, next to the + pad; pad 2 (VBAT) down
at("R1", 20.85, 28.8, 270)              # pad 1 (VBAT) up, pad 2 (VBAT_L) down, next to Q1's drain
# tongue: SHT40 with SDA/SCL facing the bridge, C29 on the far side between VDD and GND (as Rev A)
at("U5", *low(3.4, 2.4), 180)
at("C29", *low(1.4, 2.4), 270)          # pad 1 (+3V3) up, pad 2 (GND) at the bottom edge
at("R27", *low(9.0, 4.0), 270)          # I2C pull-ups past the bridge: pad 1 (+3V3) up, signal down
at("R26", *low(10.6, 4.0), 270)
# USER/BOOT: side-push switch on the bottom edge, actuator 0.5 mm over the edge (pads 0.35 mm inside)
at("SW1", 15.5, H - 1.6, 0)
at("FID1", 20.0, 36.3, 0)
at("FID2", 19.25, 1.5, 0)
# back: debug pads under the module, next to the vias of the UART/USB pins (Rev A's J1 turned with the module:
# TX RX / D+ D- / BOOT GND from x = 11.04 leftwards), the test pads near their nets
at("J1", 11.04, 6.67, 90, back=True)
for ref, (x, y) in {"TP1": (16.4, 31.8), "TP2": (13.5, 31.8), "TP3": (5.1, 25.2), "TP4": (1.9, 25.2),
                    "TP5": (19.5, 31.8), "TP6": (3.0, 14.8)}.items():
    at(ref, x, y, 0, back=True)


# ------------------------------------------------------------------ outline and rule areas
def outline(board):
    """Square top-left corner (module pad 28 is 0.3 mm from the top edge there and the antenna leaves over the left
    edge), rounded elsewhere; the tongue slot starts at the left edge and ends in a half circle (router bit)."""
    L = pcbnew.Edge_Cuts
    r = CORNER_R
    t = TONGUE
    tx, ty, by, sw = t["tx"], t["ty"], t["by"], t["sw"]
    ys = H - ty - sw                 # upper wall of the horizontal slot
    path = [((0, 0), (W - r, 0)),
            ((W, r), (W, H - r)),
            ((W - r, H), (r, H)),
            ((0, H - r), (0, ys + sw)),
            ((0, ys + sw), (tx, ys + sw)),
            ((tx, ys + sw), (tx, H - by - sw / 2)),
            ((tx + sw, H - by - sw / 2), (tx + sw, ys)),
            ((tx + sw, ys), (0, ys)),
            ((0, ys), (0, 0))]
    for a, b in path:
        G.add_line(board, L, a, b)
    G.add_arc(board, L, (tx, H - by - sw / 2), (tx + sw / 2, H - by), (tx + sw, H - by - sw / 2))     # slot end
    G.corner(board, L, W - r, r, r, -90)
    G.corner(board, L, W - r, H - r, r, 0)
    G.corner(board, L, r, H - r, r, 90)


def outline_polygon():
    r = CORNER_R
    t = TONGUE
    tx, ty, by, sw = t["tx"], t["ty"], t["by"], t["sw"]
    ys = H - ty - sw
    pts = [(0, 0)]

    def arc(cx, cy, a0):
        for k in range(0, 91, 15):
            tt = math.radians(a0 + k)
            pts.append((cx + r * math.cos(tt), cy + r * math.sin(tt)))

    arc(W - r, r, -90)
    arc(W - r, H - r, 0)
    arc(r, H - r, 90)
    pts.extend([(0, ys + sw), (tx, ys + sw), (tx, H - by), (tx + sw, H - by), (tx + sw, ys), (0, ys)])
    return pts


def rect(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def build_board(path=PCB):
    pcbnew.KIID.SeedGenerator(1)
    board = pcbnew.NewBoard(path)
    board.SetCopperLayerCount(2)
    bds = board.GetDesignSettings()
    bds.m_TrackMinWidth = mm(0.127)
    bds.m_MinClearance = mm(0.127)
    bds.m_ViasMinSize = mm(0.6)
    bds.m_MinThroughDrill = mm(0.3)
    bds.m_ViasMinAnnularWidth = mm(0.15)
    bds.m_CopperEdgeClearance = mm(0.3)
    bds.m_HoleToHoleMin = mm(0.5)
    bds.m_HoleClearance = mm(0.25)
    bds.m_TentViasFront = True
    bds.m_TentViasBack = True
    bds.SetAuxOrigin(V(0, H))
    tb = board.GetTitleBlock()
    tb.SetTitle(D.BOARD_NAME)
    tb.SetRevision(D.REV)
    tb.SetDate(D.DATE)
    tb.SetComment(0, "ESP32-H2-WROOM-02C Matter/Thread thermo-hygrometer, 1 x CR123A beside the board, TPS63900 3.3 V")
    tb.SetComment(1, "Generated by hardware/scripts/gen_pcb_wroom123.py - 2 layers, 1.6 mm FR-4")
    tb.SetComment(2, "Rev B: cell on the right, antenna over the left edge, 47 uF 0805 input and rail caps")

    paths, sch_pins = G.schematic_netlist()
    KN = G.KN
    KN.clear()
    for name, members in D.nets().items():
        kn = {sch_pins.get(m) for m in members}
        if len(kn) != 1 or None in kn:
            raise SystemExit("net %s: schematic names %s" % (name, kn))
        KN[name] = kn.pop()
    nets = {}
    for name in D.nets():
        ni = pcbnew.NETINFO_ITEM(board, KN[name])
        board.Add(ni)
        nets[name] = ni
    nc_nets = {}
    for key, kname in sorted(sch_pins.items()):
        if kname.startswith("unconnected-"):
            ni = pcbnew.NETINFO_ITEM(board, kname)
            board.Add(ni)
            nc_nets[key] = ni
    for p in D.PARTS:
        ref = p["ref"]
        if ref not in PLACE:
            raise SystemExit("no placement for " + ref)
        fp = G.load_footprint(p["footprint"])
        fp.SetReference(ref)
        fp.SetValue(p["value"])
        x, y, rot, back = PLACE[ref]
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        for k, v in (("LCSC", p["lcsc"]), ("MPN", p["mpn"]), ("Manufacturer", p["mfr"]), ("Spec", p["spec"])):
            if v:
                fp.SetField(k, v)
                f = fp.GetFieldByName(k)
                f.SetVisible(False)
                f.SetLayer(pcbnew.B_Fab if back else pcbnew.F_Fab)
        if ref in paths:
            fp.SetPath(pcbnew.KIID_PATH("/" + paths[ref]))
        fp.SetDNP(bool(p["dnp"]))
        fp.SetExcludedFromBOM(not p["in_bom"])
        if not p["in_bom"] or p["dnp"]:
            fp.SetExcludedFromPosFiles(True)
        board.Add(fp)
        if back:                    # (flipping needs the board: KiCad crashes on a free footprint)
            fp.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        for pad in fp.Pads():
            net = p["pins"].get(pad.GetNumber())
            if net:
                pad.SetNet(nets[net])
            elif (ref, pad.GetNumber()) in nc_nets:
                pad.SetNet(nc_nets[(ref, pad.GetNumber())])
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        fp.Reference().SetTextThickness(mm(0.15))
        fp.Value().SetVisible(False)

    outline(board)
    t = TONGUE
    G.rule_area(board, "SHT40_TONGUE", rect(0, H - t["ty"], t["tx"] + t["sw"], H), layers=CU2, tracks=False,
                vias=True, pour=True)
    return board, nets


# ------------------------------------------------------------------ placement check
def courtyard_overlaps(board):
    out = []
    for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
        polys = [(fp.GetReference(), fp.GetCourtyard(layer)) for fp in board.GetFootprints()]
        for i in range(len(polys)):
            for j in range(i + 1, len(polys)):
                a, pa = polys[i]
                b, pb = polys[j]
                if pa.OutlineCount() == 0 or pb.OutlineCount() == 0:
                    continue
                if not pa.BBox().Intersects(pb.BBox()):
                    continue
                c = pcbnew.SHAPE_POLY_SET(pa)
                c.BooleanIntersection(pb)
                if c.OutlineCount() and c.Area() > 1e3:
                    out.append((a, b, round(c.Area() / 1e12 * 1e6, 3)))
    return out


# ------------------------------------------------------------------ fixed copper
# SHT40 tongue (tracks only, all on F.Cu): as Rev A (the H2W tongue copper mirrored top to bottom by low()). Lanes
# through the bridge at 0.5 mm pitch, from the board edge inwards: GND, SDA, SCL, +3V3. Past the bridge SCL and SDA
# turn up into their pull-ups, +3V3 runs up to the pull-ups' other pads and GND goes on along the edge to a via.
_BRIDGE_END = TONGUE["tx"] + TONGUE["sw"] + 0.5
_GND_VIA_X = 12.0
_TONGUE = [
    ("GND", SIGNAL_W, [("U5", "4"), (2.1, 2.0), ("C29", "2")]),
    ("GND", SIGNAL_W, [("C29", "2"), (1.4, 0.55), (_GND_VIA_X, 0.55), (_GND_VIA_X + 0.35, 0.9)]),
    ("I2C_SDA", SIGNAL_W, [("U5", "1"), (4.8, 2.0), (4.8, 1.05), (10.6, 1.05), ("R26", "2")]),
    ("I2C_SCL", SIGNAL_W, [("U5", "2"), (5.3, 2.8), (5.3, 1.55), (9.0, 1.55), ("R27", "2")]),
    ("+3V3", SIGNAL_W, [("U5", "3"), (2.1, 2.8), ("C29", "1")]),
    ("+3V3", SIGNAL_W, [("C29", "1"), (1.4, 4.6), (6.1, 4.6), (6.1, 2.05), (_BRIDGE_END, 2.05), (_BRIDGE_END, 4.825),
                        ("R27", "1"), ("R26", "1")]),
]
TONGUE_ROUTES = [(net, w, [q if isinstance(q[0], str) else low(*q) for q in pts]) for net, w, pts in _TONGUE]
# SCL and SDA change to the back on the way up to the module
I2C_VIAS = {"I2C_SCL": low(9.0, 2.1), "I2C_SDA": low(10.6, 2.0)}
TONGUE_VIAS = [("GND", low(_GND_VIA_X + 0.35, 0.9))] + sorted(I2C_VIAS.items())     # 0.6 mm via: 0.3 mm from the edge

# converter block (block frame, see BLOCK_PLACE): gen_pcb.py's Rev A hand routes without C3 and the test-pad
# branches; C2 sits where C3 was, so the EN = VIN link at x = -3.5 passes between C2 and C1 as before
BLOCK_ROUTES = [
    ("VIN", 0.5, [("Q1", "2"), ("C2", "1"), (-3.5, -1.225), ("C1", "1"), (-1.6, -1.225)]),
    ("VIN", 0.25, [(-1.6, -1.225), ("U1", "10")]),
    ("VIN", 0.25, [("U1", "1"), (-1.0, 1.75), (-3.5, 1.75), (-3.5, -1.225)]),     # EN = VIN
    ("GND", 0.25, [("U1", "2"), (-0.5, 0.0)]),                                     # SEL = GND: VO(1)
    ("LX1", 0.25, [("U1", "9"), (-0.5, -2.45), ("L1", "1")]),
    ("LX2", 0.25, [("U1", "7"), (0.5, -2.45), ("L1", "2")]),
    ("GND", 0.25, [("U1", "8"), (0.0, -0.3)]),
    ("VOUT", 0.25, [("U1", "6"), (1.6, -1.21)]),
    ("VOUT", 0.5, [(1.6, -1.21), ("C4", "1"), ("C21", "1"), ("R21", "1")]),
    ("GND", 0.3, [("C1", "2"), (-1.95, 0.2), (-0.6, 0.2)]),
    ("GND", 0.3, [(0.6, 0.35), (2.7, 0.35)]),
    ("GND", 0.4, [("C4", "2"), ("C21", "2")]),
    ("GND", 0.4, [(3.9, 0.7), (3.9, 1.7)]),
    ("GND", 0.4, [("Q1", "1"), ("C2", "2")]),
    ("GND", 0.4, [(-5.4, 0.675), (-5.4, 2.0)]),
    ("CFG1", 0.25, [("U1", "3"), ("R2", "1")]),
    ("CFG2", 0.25, [("U1", "4"), (0.5, 1.95), (1.25, 2.7), ("R3", "1")]),
    ("CFG3", 0.25, [("U1", "5"), (1.0, 1.75), (1.25, 2.0), (3.0, 2.0), (3.3, 2.3), ("R4", "1")]),
    ("GND", 0.3, [("R2", "2"), ("R3", "2"), ("R4", "2")]),
    ("GND", 0.3, [(-1.1, 4.375), ("R2", "2")]),
]
BLOCK_VIAS = [("GND", (3.9, 1.7)), ("GND", (-5.4, 2.0)), ("GND", (-1.1, 4.375))]
# drain of the reverse-polarity FET to the measurement link beside it (board coordinates)
INPUT_ROUTES = [("VBAT_L", 0.5, [("Q1", "3"), (19.5, 28.775), (20.4, 29.675), ("R1", "2")])]

# module thermal pad: the datasheet's via pattern (3 in the 2.8 x 0.55 strip, the 4 corners of the 2.8 x 1.6 area;
# the centre of that area is the 0.8 mm hand-soldering hole of the footprint)
EPAD_VIAS = [mod(-0.47 + dx, 2.01) for dx in (-1.05, 0.0, 1.05)] + \
            [mod(-0.47 + dx, 3.73 + dy) for dx in (-1.05, 1.05) for dy in (-0.5, 0.5)]
# module escapes, 0.25 mm between the via hole and the module pad of its pin, as for any hole near an SMD pad:
# pin 1 (+3V3) to C24 and a via inside the pad ring, pin 14 to C23; the UART/USB pins of the top row (board
# edge) down to vias, from where they run on the back to J1; SDA and the button inwards to vias; SCL down between
# R31 and R24 to a via (see BACK_ROUTES)
TOP_ESCAPES = (("21", "U0RXD"), ("22", "U0TXD"), ("23", "USB_DM"), ("24", "USB_DP"))
_PIN_X = {str(k): round(MX - 2.9 + 1.5 * (k - 1), 4) for k in range(1, 10)}            # bottom row, pins 1-9
_PIN_X.update({str(k): round(MX - 2.9 + 1.5 * (28 - k), 4) for k in range(20, 29)})    # top row, pins 20-28
VIA_IN_BOTTOM = round(MY + 7.1, 4)      # 16.9: inside the pad ring, above the bottom row
VIA_IN_TOP = round(MY - 7.1, 4)         # 2.7: inside the pad ring, below the top row
SCL_VIA = (_PIN_X["6"], round(ROW_Y - 0.15, 4))
MOD_VIAS = [("+3V3", (_PIN_X["1"], VIA_IN_BOTTOM))] + \
    [(net, (_PIN_X[pin], VIA_IN_TOP)) for pin, net in TOP_ESCAPES] + \
    [("I2C_SDA", (_PIN_X["5"], VIA_IN_BOTTOM)), ("BTN_USER", (_PIN_X["8"], VIA_IN_BOTTOM)), ("I2C_SCL", SCL_VIA)]
MOD_ROUTES = [
    ("+3V3", POWER_W, [("U4", "1"), ("C24", "1")]),
    ("+3V3", POWER_W, [("U4", "1"), (_PIN_X["1"], VIA_IN_BOTTOM)]),
    ("+3V3", POWER_W, [("U4", "14"), ("C23", "1")]),
    ("GND", 0.3, [("C31", "2"), ("C25", "2")]),
] + [(net, SIGNAL_W, [("U4", pin), (_PIN_X[pin], VIA_IN_TOP)]) for pin, net in TOP_ESCAPES] + [
    ("I2C_SDA", SIGNAL_W, [("U4", "5"), (_PIN_X["5"], VIA_IN_BOTTOM)]),
    ("BTN_USER", SIGNAL_W, [("U4", "8"), (_PIN_X["8"], VIA_IN_BOTTOM)]),
    ("I2C_SCL", SIGNAL_W, [("U4", "6"), SCL_VIA]),
]

# Long lines on the back, laid out so that none has to cross another: the button line runs from its via under the
# module to its debug pad (J1 pin 5, BOOT) below the thermal-pad vias (Rev A's route turned with the module). SDA
# and SCL come down at x = 12.4 / 11.8, right of the converter's inductor and switch pins, so that they reach the
# pull-ups without crossing: SDA leaves its via eastwards under the bottom pins, SCL from its via in the row; at the
# bottom they turn into the pull-up vias, SCL inside. EN, the supply and everything else are left to the router.
_SDA_X, _SCL_X = 12.4, 11.8
BACK_ROUTES = [
    ("BTN_USER", SIGNAL_W, [(_PIN_X["8"], VIA_IN_BOTTOM), mod(-4.0, 7.6), mod(-1.4, 5.0), mod(1.4, 5.0),
                            mod(1.4, 2.4), mod(1.84, 1.96), ("J1", "5")]),
    ("I2C_SDA", SIGNAL_W, [(_PIN_X["5"], VIA_IN_BOTTOM), (_PIN_X["5"] + 0.7, VIA_IN_BOTTOM + 0.7),
                           (_SDA_X, VIA_IN_BOTTOM + 0.7), (_SDA_X, I2C_VIAS["I2C_SDA"][1] - (_SDA_X - I2C_VIAS["I2C_SDA"][0])),
                           I2C_VIAS["I2C_SDA"]]),
    ("I2C_SCL", SIGNAL_W, [SCL_VIA, (_SCL_X, SCL_VIA[1]),
                           (_SCL_X, I2C_VIAS["I2C_SCL"][1] - (_SCL_X - I2C_VIAS["I2C_SCL"][0])), I2C_VIAS["I2C_SCL"]]),
]


def hand_copper(board, nets):
    def point(p):
        return G.pad_xy(board, *p) if isinstance(p[0], str) else p

    def bpoint(p):
        return G.pad_xy(board, *p) if isinstance(p[0], str) else block_xy(*p)

    for net, w, pts in BACK_ROUTES:
        ps = [point(q) for q in pts]
        for a, c in zip(ps[:-1], ps[1:]):
            G.add_track(board, nets[net], a, c, w, layer=pcbnew.B_Cu)
    for net, w, pts in TONGUE_ROUTES:
        ps = [point(p) for p in pts]
        for a, c in zip(ps[:-1], ps[1:]):
            G.add_track(board, nets[net], a, c, w)
    for net, p in TONGUE_VIAS:
        G.add_via(board, nets[net], p, *VIA_S)
    for net, w, pts in BLOCK_ROUTES:
        ps = [bpoint(q) for q in pts]
        for a, c in zip(ps[:-1], ps[1:]):
            G.add_track(board, nets[net], a, c, w)
    for net, q in BLOCK_VIAS:
        G.add_via(board, nets[net], block_xy(*q), *VIA_S)
    for net, w, pts in INPUT_ROUTES:
        ps = [point(p) for p in pts]
        for a, c in zip(ps[:-1], ps[1:]):
            G.add_track(board, nets[net], a, c, w)
    for q in EPAD_VIAS:
        G.add_via(board, nets["GND"], q, *VIA_S)
    for net, w, pts in MOD_ROUTES:
        ps = [point(p) for p in pts]
        for a, c in zip(ps[:-1], ps[1:]):
            G.add_track(board, nets[net], a, c, w)
    for net, q in MOD_VIAS:
        G.add_via(board, nets[net], q, *VIA_S)


# ------------------------------------------------------------------ routing
ROUTE_PLAN = [
    # (net, width, layer costs F.Cu / B.Cu, small vias)
    ("XTAL_32K_P", SIGNAL_W, (1.0, 50.0), True),
    ("XTAL_32K_N", SIGNAL_W, (1.0, 50.0), True),
    ("VCELL", 0.5, (1.0, 5.0), False),       # + wire pad to the fuse
    # the short connections at the module pins first: the long lines must not close them in
    ("STRAP_GPIO8", SIGNAL_W, (1.0, 2.0), True),
    ("VBAT_SENSE", SIGNAL_W, (1.0, 1.5), True),
    ("VBAT_MEAS_EN", SIGNAL_W, (1.0, 1.5), True),
    ("SNS_LO", SIGNAL_W, (1.0, 1.5), True),
    ("LED", SIGNAL_W, (1.0, 2.0), True),
    ("LED_A", SIGNAL_W, (1.0, 2.0), True),
    ("U0TXD", SIGNAL_W, (2.0, 1.0), True),
    ("U0RXD", SIGNAL_W, (2.0, 1.0), True),
    ("USB_DP", SIGNAL_W, (2.0, 1.0), True),
    ("USB_DM", SIGNAL_W, (2.0, 1.0), True),
    # EN runs from the supervisor in the top right corner to pin 2 in the bottom left: after the J1 lines, so it
    # does not take the gap between J1's rows and send D+ and TX the long way round the supervisor
    ("EN", SIGNAL_W, (1.0, 1.5), True),
    ("VIN", POWER_W, (1.0, 1.5), False),
    ("VOUT", POWER_W, (1.0, 1.5), False),
    ("VBAT", POWER_W, (1.0, 1.0), False),
    ("+3V3", POWER_W, (1.0, 1.0), False),
    ("nRST", SIGNAL_W, (1.0, 1.0), True),
    ("BTN_USER", SIGNAL_W, (1.0, 1.0), True),
    ("I2C_SDA", SIGNAL_W, (1.0, 1.0), True),      # hand-routed: nothing left unless that changes
    ("I2C_SCL", SIGNAL_W, (1.0, 1.0), True),
]


def router_keepouts(R):
    t = TONGUE
    # the tongue carries only its four hand-routed tracks
    R.keepout_polygon(rect(0, H - t["ty"] - t["sw"], t["tx"] + t["sw"], H), layers=(0, 1), tracks=True, vias=True)
    # module underside on F.Cu: only escapes within 1 mm of the pad ring (vias allowed there); footprint
    # lx -7..7, ly from the board edge to 7.9, as on Rev A
    (x0, y1), (x1, y0) = mod(-7.0, -4.0), mod(7.0, 7.9)
    R.keepout_polygon(rect(x0, y0, x1, y1), layers=(0,), tracks=True, vias=False)
    # 32.768 kHz crystal: nothing under it on the front, no vias (HDG crystal guidelines)
    x, y = PLACE["Y1"][:2]
    R.keepout_polygon(rect(x - 0.9, y - 1.0, x + 0.9, y + 1.0), layers=(0,), tracks=True, vias=True)
    for ref in ("FID1", "FID2"):
        fx, fy = PLACE[ref][:2]
        R.keepout_polygon(G.circle_pts(fx, fy, 1.35, 24), layers=(0,), tracks=True, vias=True)


def route(board, nets):
    import router as RT
    R = RT.Router(board, OX, OY, W, H, grid=0.1, clearance=0.2, edge_clearance=0.3,
                  classes={"w25": 0.125, "w30": 0.15, "w40": 0.20, "w50": 0.25, "via": 0.30})
    R.build()
    router_keepouts(R)
    R.block_vias_in_smd_pads(0.6)
    # GND pads that get their own via; the bare pads on the back (J1, TP5) join the B.Cu pour instead
    skip = {"J1", "BT1", "TP5", "U1"}
    gnd_pads = [p for fp in board.GetFootprints() if fp.GetReference() not in skip
                for p in fp.Pads() if p.GetNetname() == "GND" and not (fp.GetReference() == "U4" and p.GetNumber() == "29")]
    tied = set()
    for cl in R.clusters("GND"):
        if any(t.GetClass() == "PCB_VIA" for t in cl["tracks"]):
            tied |= {RT.pad_name(p) for p in cl["pads"]}
    gnd_pads = [p for p in gnd_pads if RT.pad_name(p) not in tied]
    R.gnd_fanout(gnd_pads, via_dia=VIA_S[0], via_drill=VIA_S[1])
    for net, w, lc, small in ROUTE_PLAN:
        dia, drill = VIA_S if small else (0.6, 0.3)
        R.route_net(G.KN[net], width=w, layer_cost=lc, via_dia=dia, via_drill=drill)
    return R


def drop_one_sided_vias(board):
    """Signal vias the router did not continue carry copper on one layer only: remove them."""
    planes = {"GND", "+3V3"}
    tracks, pads = {}, {}
    for t in board.GetTracks():
        if t.GetClass() != "PCB_VIA":
            tracks.setdefault(t.GetNetCode(), []).append(t)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            pads.setdefault(p.GetNetCode(), []).append(p)
    keep = {q for _, q in TONGUE_VIAS + MOD_VIAS}
    removed = 0
    for v in [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]:
        if v.GetNetname() in planes:
            continue
        q = v.GetPosition()
        if (round(pcbnew.ToMM(q.x) - OX, 4), round(pcbnew.ToMM(q.y) - OY, 4)) in keep:
            continue
        # a track counts when it passes through the via centre, not only when it ends there: the router may
        # land a via in the middle of a hand-routed segment
        layers = {t.GetLayer() for t in tracks.get(v.GetNetCode(), []) if t.HitTest(q)}
        layers |= {L for p in pads.get(v.GetNetCode(), []) for L in (pcbnew.F_Cu, pcbnew.B_Cu)
                   if p.IsOnLayer(L) and p.HitTest(q)}
        if len(layers) < 2:
            board.Remove(v)
            removed += 1
    return removed


def stitch(board, R):
    """GND vias: a column along the left edge under the module (HDG: dense ground vias next to the antenna), then a
    2.5 mm grid."""
    sites = [(0.7, round(MY - 6.8 + 1.0 * k, 4)) for k in range(15)]
    y = 1.2
    while y < H - 0.8:
        x = 1.0
        while x < W - 0.8:
            sites.append((x, y))
            x += 2.5
        y += 2.5
    return R.stitch(sites, via_dia=VIA_S[0], via_drill=VIA_S[1])


def add_zones(board, nets):
    poly = outline_polygon()
    for layer, name in (("F.Cu", "GND_TOP"), ("B.Cu", "GND_BOTTOM")):
        G.copper_zone(board, layer, nets["GND"], poly, name=name)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def remove_fill_slivers(board, neck=0.13):
    """Small pieces of ground fill that hang on the rest through a neck narrower than `neck` (KiCad DRC
    connection_width; with only two layers the fill squeezes into pockets between tracks): keep the pour out of
    each such piece with a small rule area. Returns the number of pockets closed."""
    added = 0
    for z in [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND"]:
        for L in z.GetLayerSet().Seq():
            f = pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(L))
            g = pcbnew.SHAPE_POLY_SET(f)
            g.Deflate(mm(neck / 2 - 0.015), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.002))
            for i in range(f.OutlineCount()):
                ol = f.Outline(i)
                pieces = [g.Outline(k) for k in range(g.OutlineCount()) if ol.PointInside(g.Outline(k).CPoint(0))]
                if len(pieces) < 2:
                    continue
                pieces.sort(key=lambda q: -abs(q.Area()))
                for q in pieces[1:]:
                    bb = q.BBox()
                    x1, y1 = pcbnew.ToMM(bb.GetX()) - OX - 0.15, pcbnew.ToMM(bb.GetY()) - OY - 0.15
                    x2, y2 = pcbnew.ToMM(bb.GetRight()) - OX + 0.15, pcbnew.ToMM(bb.GetBottom()) - OY + 0.15
                    G.rule_area(board, "FILL_POCKET_%d" % added, rect(round(x1, 2), round(y1, 2), round(x2, 2),
                                round(y2, 2)), layers=(board.GetLayerName(L),), tracks=False, vias=False, pour=True)
                    added += 1
    if added:
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    return added


def prune_stitching(board, vias):
    """Stitching vias without GND fill on both layers around them are removed."""
    zones = [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND"]
    removed = 0
    for v in vias:
        p = v.GetPosition()
        hits = sum(1 for z in zones for L in z.GetLayerSet().Seq() if z.HitTestFilledArea(L, p))
        if hits < 2:
            board.Remove(v)
            removed += 1
    return removed


def gnd_components(board):
    """GND connectivity by geometry: zone islands, vias, tracks and pads joined by union-find. Returns the
    components (lists of keys) and the islands {key: (layer, SHAPE_POLY_SET)}."""
    gnd = board.GetNetcodeFromNetname("GND")
    par = {}

    def find(a):
        par.setdefault(a, a)
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    def union(a, c):
        par[find(a)] = find(c)

    islands = {}
    for z in board.Zones():
        if z.GetIsRuleArea() or z.GetNetCode() != gnd:
            continue
        for L in z.GetLayerSet().Seq():
            fp = z.GetFilledPolysList(L)
            for i in range(fp.OutlineCount()):
                sp = pcbnew.SHAPE_POLY_SET()
                sp.AddOutline(fp.Outline(i))
                for h in range(fp.HoleCount(i)):
                    sp.AddHole(fp.Hole(i, h))
                key = ("isl", z.GetZoneName(), L, i)
                islands[key] = (L, sp)
                find(key)

    def touching(L, shape):
        for key, (LL, sp) in islands.items():
            if LL != L:
                continue
            c = pcbnew.SHAPE_POLY_SET(sp)
            c.BooleanIntersection(shape)
            if c.OutlineCount():
                yield key

    def disc(p, r):
        d = pcbnew.SHAPE_POLY_SET()
        d.NewOutline()
        for k in range(16):
            a = 2 * math.pi * k / 16
            d.Append(int(p.x + r * math.cos(a)), int(p.y + r * math.sin(a)))
        return d

    vias, tracks, pads = [], [], []
    for t in board.GetTracks():
        if t.GetNetCode() != gnd:
            continue
        (vias if t.GetClass() == "PCB_VIA" else tracks).append(t)
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetCode() == gnd:
                pads.append((fp.GetReference() + "." + pd.GetNumber(), pd))
    for v in vias:
        k = ("via", v.GetPosition().x, v.GetPosition().y)
        find(k)
        for L in (pcbnew.F_Cu, pcbnew.B_Cu):
            for isl in touching(L, disc(v.GetPosition(), v.GetWidth(L) // 2)):
                union(k, isl)
    for name, pd in pads:
        k = ("pad", name)
        find(k)
        for L in (pcbnew.F_Cu, pcbnew.B_Cu):
            if not pd.IsOnLayer(L):
                continue
            sh = pcbnew.SHAPE_POLY_SET(pd.GetEffectivePolygon(L, pcbnew.ERROR_OUTSIDE))
            sh.Inflate(mm(0.4), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))   # thermal spokes cross the gap
            for isl in touching(L, sh):
                union(k, isl)
    for t in tracks:
        k = ("trk", t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer())
        find(k)
        for q in (t.GetStart(), t.GetEnd()):
            union(k, ("pt", t.GetLayer(), q.x, q.y))
            for isl in touching(t.GetLayer(), disc(q, t.GetWidth() // 2)):
                union(k, isl)
            for v in vias:
                if v.HitTest(q):
                    union(k, ("via", v.GetPosition().x, v.GetPosition().y))
            for name, pd in pads:
                if pd.IsOnLayer(t.GetLayer()) and pd.HitTest(q):
                    union(k, ("pad", name))
    comps = {}
    for k in list(par):
        comps.setdefault(find(k), []).append(k)
    return sorted(comps.values(), key=len, reverse=True), islands


def join_gnd_islands(board, R, rounds=4):
    """Pads whose GND fanout via landed in a pocket of the pour closed in by other nets: a stitching via where a
    pocket of that component on one layer lies over the main pour on the other. Returns the vias added."""
    added = []
    keepoff = R.pad_keepoff(via_dia=VIA_S[0])
    code = R.netcode["GND"]
    r_in = mm(0.1)            # via centre inside both pours; via_site_ok keeps the clearance to other nets
    for _ in range(rounds):
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        comps, islands = gnd_components(board)
        if len(comps) < 2:
            break
        main = set(comps[0])
        main_isl = {L: [] for L in (pcbnew.F_Cu, pcbnew.B_Cu)}
        for k in main:
            if k[0] == "isl":
                L, sp = islands[k]
                inner = pcbnew.SHAPE_POLY_SET(sp)
                inner.Deflate(r_in, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
                main_isl[L].append(inner)
        progress = False
        for comp in comps[1:]:
            done = False
            for k in comp:
                if k[0] != "isl" or done:
                    continue
                L, sp = islands[k]
                other = pcbnew.B_Cu if L == pcbnew.F_Cu else pcbnew.F_Cu
                inner = pcbnew.SHAPE_POLY_SET(sp)
                inner.Deflate(r_in, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
                bb = sp.BBox()
                x0, y0 = pcbnew.ToMM(bb.GetX()) - OX, pcbnew.ToMM(bb.GetY()) - OY
                x1, y1 = pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY
                y = round(y0, 1)
                while y <= y1 and not done:
                    x = round(x0, 1)
                    while x <= x1 and not done:
                        q = V(x, y)
                        i, j = int(round(x / R.g)), int(round(y / R.g))
                        if (inner.Contains(q) and any(m.Contains(q) for m in main_isl[other])
                                and 0 <= i < R.nx and 0 <= j < R.ny and not keepoff[j, i]
                                and R.via_site_ok(code, (x, y))):
                            added.append(R.place_via("GND", (x, y), *VIA_S))
                            done = progress = True
                        x = round(x + 0.1, 1)
                    y = round(y + 0.1, 1)
        if not progress:
            break
    return added


# ------------------------------------------------------------------ silkscreen
# (label, part it names, region of text centres)
SILK_LABELS = (("USER/BOOT", None, (13.0, 33.4, 18.0, 35.0)),)
# back: one label per bare pad. J1 pads in board coordinates (the back view is the mirror image).
J1_NAMES = {"1": "TX", "2": "RX", "3": "D+", "4": "D-", "5": "BOOT", "6": "GND"}
# back texts in two blocks, (text, size, bold, dy from the block's first line); each block goes to the first
# spot of its region (centres of the first line) where no line touches a bare pad, a cut or another text
BACK_BLOCKS = (
    ([("CR123A 3V ONLY", 1.0, True, 0.0), ("NO CHARGE", 1.0, True, 1.6), ("H2W-123 Rev %s" % D.REV, 0.8, False, 3.3),
      (D.DATE, 0.8, False, 4.5)],
     (12.0, 12.2, 15.0, 13.5)),
    ([("Matter temperature Sensor", 0.8, False, 0.0), ("Villa Nest", 1.8, True, 2.3), ("Made in Vietnam", 1.0, False, 4.6)],
     (10.0, 18.0, 12.0, 26.0)),
)


def text_width(text, size):
    return 0.9 * size * len(text)


class BackSilk:
    """Free-spot search for B.SilkS text: clear of the bare pads on the back (grown by 0.2 mm), of the tongue slot
    and the board edge (0.4 mm), and of the texts already placed."""

    def __init__(self, board, cuts):
        self.board = board
        self.cuts = cuts
        self.obst = []
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                if pad.IsOnLayer(pcbnew.B_Cu) or pad.IsOnLayer(pcbnew.B_Mask):
                    self.obst.append(self._box(pad.GetBoundingBox(), 0.2))

    @staticmethod
    def _box(bb, grow):
        return (pcbnew.ToMM(bb.GetX()) - OX - grow, pcbnew.ToMM(bb.GetY()) - OY - grow,
                pcbnew.ToMM(bb.GetRight()) - OX + grow, pcbnew.ToMM(bb.GetBottom()) - OY + grow)

    def free(self, t, edge=0.4):
        x1, y1, x2, y2 = self._box(t.GetBoundingBox(), 0.0)
        if x1 < edge or y1 < edge or x2 > W - edge or y2 > H - edge:
            return False
        for cx1, cy1, cx2, cy2 in self.cuts:
            if x1 < cx2 + edge and x2 > cx1 - edge and y1 < cy2 + edge and y2 > cy1 - edge:
                return False
        return not any(x1 < b2 and x2 > b1 and y1 < c2 and y2 > c1 for b1, c1, b2, c2 in self.obst)

    def claim(self, t):
        self.obst.append(self._box(t.GetBoundingBox(), 0.15))

    def text(self, text, x, y, size=0.8, bold=False):
        """Fixed spot; returns False (and removes the text) when it is not free."""
        t = G.silk_text(self.board, text, x, y, size, layer="B.SilkS", bold=bold)
        if not self.free(t):
            self.board.Remove(t)
            return False
        self.claim(t)
        return True

    def block(self, lines, region, step=0.1):
        rx1, ry1, rx2, ry2 = region
        ts = [(G.silk_text(self.board, text, 0, 0, size, layer="B.SilkS", bold=bold), dy)
              for text, size, bold, dy in lines]
        y = ry1
        while y <= ry2 + 1e-9:
            x = rx1
            while x <= rx2 + 1e-9:
                for t, dy in ts:
                    t.SetPosition(V(x, y + dy))
                if all(self.free(t) for t, _ in ts):
                    for t, _ in ts:
                        self.claim(t)
                    return True
                x += step
            y += step
        for t, _ in ts:
            self.board.Remove(t)
        return False


def silkscreen(board):
    sp = G.SilkPlacer(board)
    t = TONGUE
    tx, ty, by, sw = t["tx"], t["ty"], t["by"], t["sw"]
    sp.cuts = [(0, H - ty - sw, tx + sw, H - ty), (tx, H - ty - sw, tx + sw, H - by)]
    hidden, missing = [], []
    order = sorted(board.GetFootprints(), key=lambda f: -f.GetCourtyard(pcbnew.F_CrtYd).Area()
                   if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else 0)

    def txt(text, size=1.0, bold=False, layer="F.SilkS"):
        return G.silk_text(board, text, 0, 0, size, bold=bold, layer=layer)

    # polarity of the cell wires, drawn as lines: "+" above the + pad, "-" below the - pad (the pads are 0.5 mm from
    # the right edge and the fuse is left of them); repeated on the back
    bt = board.FindFootprintByReference("BT1")
    for pd in bt.Pads():
        q = pd.GetPosition()
        plus = pd.GetNumber() == "1"
        mx, my = pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY + (-1.8 if plus else 1.6)
        G.add_line(board, pcbnew.F_SilkS, (mx - 0.45, my), (mx + 0.45, my), 0.15)
        if plus:
            G.add_line(board, pcbnew.F_SilkS, (mx, my - 0.45), (mx, my + 0.45), 0.15)
        sp.obst.append((mx - 0.6, my - 0.6, mx + 0.6, my + 0.6, None))
    for label, owner, (rx1, ry1, rx2, ry2) in SILK_LABELS:
        tl = txt(label, 0.8)
        nx, ny = int(round((rx2 - rx1) / 0.1)) + 1, int(round((ry2 - ry1) / 0.1)) + 1
        cands = [(rx1 + 0.1 * i, ry1 + 0.1 * k, 0) for k in range(ny) for i in range(nx)]
        if not sp.place_text(tl, cands, owner=owner):
            missing.append(label)
    # the current-measurement links first: the bring-up procedure refers to them by name
    for ref in ("R1", "R21"):
        if not sp.place_reference(board.FindFootprintByReference(ref)):
            missing.append(ref)
    for fp in order:
        ref = fp.GetReference()
        if ref in ("R1", "R21"):
            continue
        if fp.IsFlipped() or ref in ("U4", "BT1") or not sp.place_reference(fp):
            fp.Reference().SetVisible(False)
            hidden.append(ref)

    # ---- back: pad names, product name (user's text), cell warning, board name and date
    bs = BackSilk(board, sp.cuts)
    j1 = board.FindFootprintByReference("J1")
    ys = sorted({round(pcbnew.ToMM(pd.GetPosition().y) - OY, 3) for pd in j1.Pads()})
    xs = sorted({round(pcbnew.ToMM(pd.GetPosition().x) - OX, 3) for pd in j1.Pads()})
    for pd in j1.Pads():
        q = pd.GetPosition()
        x, y = pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY
        side = -1 if abs(y - ys[0]) < 0.01 else 1          # label on the outer side of its row
        # the labels are wider than the 2.54 mm pitch: the left column's move 0.7 mm outwards
        dx = -0.7 if abs(x - min(xs)) < 0.01 else 0.0
        if not bs.text(J1_NAMES[pd.GetNumber()], x + dx, y + side * 1.8):
            missing.append("J1 " + J1_NAMES[pd.GetNumber()])
    for fp in board.GetFootprints():
        if fp.GetReference().startswith("TP"):
            q = fp.GetPosition()
            if not bs.text(fp.GetValue(), pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY + 1.75):
                missing.append(fp.GetReference() + " " + fp.GetValue())
    for pd in bt.Pads():
        q = pd.GetPosition()
        if not bs.text("+" if pd.GetNumber() == "1" else "-", pcbnew.ToMM(q.x) - OX - 2.2,
                       pcbnew.ToMM(q.y) - OY, 1.2, True):
            missing.append("BT1 back mark")
    for lines, region in BACK_BLOCKS:
        if not bs.block(lines, region):
            missing.append(lines[0][0])
    if not bs.text("SHT40", 3.3, H - 2.7):
        missing.append("SHT40 (back)")
    if missing and "--silk-draft" not in sys.argv:
        raise RuntimeError("silkscreen: no room for " + ", ".join(missing))
    if missing:
        print("silkscreen: no room for " + ", ".join(missing))
    return hidden


if __name__ == "__main__":
    board, nets = build_board()
    overlaps = courtyard_overlaps(board)
    if overlaps:
        print("courtyards overlap: %s" % overlaps)
        if "--place-only" not in sys.argv:
            raise SystemExit(1)
    if "--place-only" not in sys.argv:
        hand_copper(board, nets)
        report = []
        if "--no-route" not in sys.argv:
            R = route(board, nets)
            one_sided = drop_one_sided_vias(board)
            trimmed = G.remove_dangling(board)
            report += R.log
            report.append("one-sided signal vias removed: %d; dangling stub segments trimmed or removed: %d"
                          % (one_sided, trimmed))
            hidden = silkscreen(board)              # before the stitching vias, which then keep out of the texts
            report.append("references hidden (back side, module, or no room): %s" % ", ".join(sorted(hidden)))
            vias = stitch(board, R)
            add_zones(board, nets)
            removed = prune_stitching(board, vias)
            report.append("stitching vias: %d placed, %d removed (fill on one side only)" % (len(vias), removed))
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
            report.append("ground fill pockets closed (narrow necks): %d" % remove_fill_slivers(board))
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
            joined = join_gnd_islands(board, R)
            report.append("vias joining enclosed ground pockets to the main pour: %d at %s" % (
                len(joined), ", ".join("(%.1f, %.1f)" % (pcbnew.ToMM(v.GetPosition().x) - OX,
                                                         pcbnew.ToMM(v.GetPosition().y) - OY) for v in joined)))
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
            report.append("ground fill pockets closed (narrow necks, after the joining vias): %d"
                          % remove_fill_slivers(board))
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
            report.append("ground components after the fill: %d" % len(gnd_components(board)[0]))
            os.makedirs(REPORTS, exist_ok=True)
            with open(os.path.join(REPORTS, "routing_log.txt"), "w") as f:
                f.write("\n".join(report) + "\n")
                f.write("unrouted: %d\n" % len(R.unrouted))
                for u in R.unrouted:
                    f.write("  " + u + "\n")
            print("\n".join(report[-3:]))
            print("unrouted:", len(R.unrouted), R.unrouted[:30])
    pcbnew.SaveBoard(PCB, board)
    subprocess.run([sys.executable, os.path.join(HERE, "gen_project.py")], check=True)
    board = pcbnew.LoadBoard(PCB)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    print("saved", PCB)
