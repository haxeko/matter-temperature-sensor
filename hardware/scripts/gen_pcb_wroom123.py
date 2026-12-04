#!/usr/bin/env python3
"""
Build hardware/wroom123/kicad/th_sensor_h2w123.kicad_pcb: TH-SENSOR-H2W-123 Rev C, the ESP32-H2-WROOM-02C board
for one CR123A cell that sits BESIDE the board (docs/hardware.md).

Rev C (user, 2026-12-03): the board and the cell make a 42 x 42 mm square. The cell (17 mm across, held by the
enclosure's own contacts, wired to BT1) lies along the right edge; the board is 25.5 mm wide including the module
antenna. Changes of 2026-12-04 (user): no board at all below the antenna (the strip of bare FR-4 there is cut
away: the left 6 mm are open from the top edge down to the SHT40 tongue), and the board is 1 mm wider on the cell
side for the cell-current link R1 (0 Ohm after the fuse) and its test pad IBAT; in the top view the board's right
edge now lies 0.5 mm under the cell's curved side. Compared with Rev B: no R2 (CFG1 to GND directly), J1 is one
row of five pads (BOOT 3V3 GND RX TX, no USB), the test pads are VBAT VIN VOUT EN IBAT, the supervisor sits below
the converter, the crystal and LED stand in a column at the module's right pins. Rev B layout: git history (commit
efb9e81); the first Rev C layout (bare FR-4 below the antenna, no R1): commit c9b46e1.

The module is turned 90 degrees anticlockwise in the top-left corner with its antenna over the open left strip
(ESP32-H2 Hardware Design Guidelines, "Positioning a Module on a Base Board": antenna outside the base board, feed
point next to the top edge). The SHT40 tongue is in the bottom-left corner, 17 mm below the antenna, the
side-push button on the bottom edge. The cell wire pads BT1 are at the two ends of the cell (2026-12-04, user):
+ on the right edge below the fuse, - in the top-right corner (a ground pad, nothing to route); each contact of
the enclosure needs only a short wire.

Size: 25.5 x 42.0 mm with the antenna and the tongue; the board proper is x 6.0 .. 25.5 (the module body 6.0 ..
20.0 plus a column at its right pins). With the cell beside it (its side at x 25.0, 0.5 mm over the board edge
in the top view, the board lying under the curve) the device is 42 x 42 mm; the cell is 19 mm from the antenna
and 21 mm from the SHT40.

Mounting: on a wall, back to the wall, sensor and button down, antenna to the left.

All parts are on the front. The programming pads J1 and the test pads are bare pads on the BACK (nothing is fitted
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
W = 25.5                         # 42 mm square less the cell (17.0), plus 0.5 mm under the cell's curve
H = 42.0                         # the side of the square: the cell and its contacts fit beside it
# gen_pcb's helpers read these module globals
G.KDIR, G.SCH, G.PCB, G.PROJ_FP = KDIR, SCH, PCB, os.path.join(KDIR, "lib", "th_sensor.pretty")
G.W, G.H = W, H
V, mm = G.V, G.mm
CU2 = ("F.Cu", "B.Cu")
SIGNAL_W, POWER_W = 0.25, 0.4
VIA_S = (0.6, 0.3)               # JLC 2-layer standard: 0.3 mm hole, 0.6 mm pad (gen_project.py)
CORNER_R = 1.5
# open strip for the antenna: x 0..NOTCH_X from the top edge down to the tongue slot (SLOT_Y). The module body
# starts at x = NOTCH_X; its antenna end reaches y 18.85, below it there is no board (user, 2026-12-04).
NOTCH_X = 6.0

# ------------------------------------------------------------------ module, sensor tongue
# Module turned 90 degrees anticlockwise (orientation 90): footprint (lx, ly) -> board (MX + ly, MY - lx). Its
# antenna (ly -10.05 .. -3.95) lies in the notch, the body starts at x = NOTCH_X; the top row of pads (pins 20-28)
# is 0.3 mm from the top edge.
MOD = (10.0, 9.8)
MX, MY = MOD


def mod(lx, ly):
    """Module footprint coordinates -> board coordinates."""
    return (round(MX + ly, 4), round(MY - lx, 4))


ROW_Y = round(MY + 8.75 + 2.5, 4)     # 0603 row under the bottom pins (1-9 at y = 18.55)
# SHT40 tongue in the bottom-left corner: x 0..TX, y H-TY..H. A 1 mm slot runs in from the left edge above the
# tongue and turns down along its right side; it stops BY above the bottom edge, which leaves the bridge
# (x TX..TX+1, y H-BY..H) as the only connection to the board. As on Rev A/B.
TONGUE = dict(tx=6.6, ty=5.4, by=2.6, sw=1.0)
SLOT_Y = H - TONGUE["ty"] - TONGUE["sw"]          # upper wall of the slot (35.6)

PLACE = {}


def at(ref, x, y, rot=0, back=False):
    PLACE[ref] = (round(x, 4), round(y, 4), rot, back)


def low(x, y):
    """H2W tongue coordinates (top-left corner, y from the top edge) -> this board (y from the bottom edge)."""
    return (round(x, 4), round(H - y, 4))


at("U4", *MOD, 90)
# Row under the module's bottom pins (Rev B's row, 6 mm to the right with the module): the part pad that belongs
# to the pin faces it. Pins 5/6 (I2C) and 8 (button) leave through vias inside the pad ring.
at("C24", 7.1, ROW_Y, 270)              # pad 1 (+3V3) next to pin 1
at("C25", 8.65, ROW_Y, 270)             # pad 1 (EN) next to pin 2
# sense divider around its hold capacitor: the three VBAT_SENSE pads in one line next to pin 4; C31's ground pad
# sits beside C25's and is tied to it
at("C31", 10.225, ROW_Y, 270)           # pad 1 (VBAT_SENSE) towards the module, pad 2 (GND) beside C25's
at("R32", 11.8, ROW_Y, 270)             # pad 1 (VBAT_SENSE) under pin 4, pad 2 (SNS_LO) outside
at("R31", 13.375, ROW_Y, 90)            # pad 2 (VBAT_SENSE) on the module side, pad 1 (VBAT) outside
at("R24", 16.1, ROW_Y, 90)              # pad 2 (STRAP_GPIO8) next to pin 7
at("R23", 17.65, ROW_Y, 90)             # pad 2 (BTN_USER) next to pin 8
at("R35", 19.3, ROW_Y, 270)             # pad 1 (VBAT_MEAS_EN) up, towards pin 10 and the switch gate
# column at the module's right pins (10-19), x 20.8 .. 24.5: LED at pin 15, 10 uF at pin 14, the 32.768 kHz
# crystal at pins 11/12 with a load cap above and below it, the sense switch below the column
COL_X = 22.6
at("FID2", 22.3, 4.2, 0)                # below the cell's - pad in the corner, above the LED
at("D3", COL_X, 6.6, 0)                 # pad 1 (cathode, GND) left, pad 2 (LED_A) right, above R25's pad 2
at("R25", COL_X, 8.2, 0)                # pad 1 (LED) towards pin 15
at("C23", COL_X, 9.8, 0)                # pad 1 (+3V3) towards pin 14
at("C28", COL_X, 11.4, 0)               # pad 1 (XTAL_32K_N) under the crystal's pad 2
at("Y1", 22.1, 14.3, 270)               # pad 1 (XTAL_32K_P) down, next to pin 11; pad 2 next to pin 12
at("C27", COL_X, 17.2, 0)               # pad 1 (XTAL_32K_P) over the crystal's pad 1
at("Q3", 22.45, 21.4, 0)                # gate (pad 1) up-left towards R35 and pin 10, drain (pad 3) right
# converter: the Rev A block turned 180 degrees, input on the right. BLOCK_PLACE is in the block's own frame
# (input on the left, as in gen_pcb.py) and block_xy() turns it; Rev C has no R2 (CFG1 to GND at the pin).
BLOCK = dict(ux=14.5, uy=28.8)
BLOCK_PLACE = [("U1", 0.0, 0.0, 90), ("L1", 0.0, -3.15, 0), ("C1", -2.4, -0.45, 270), ("C2", -4.6, -0.275, 270),
               ("Q1", -7.65, -0.275, 180), ("C4", 2.7, -0.25, 270), ("C21", 4.75, -0.25, 270),
               ("R21", 6.9, -0.3, 270), ("R3", 1.65, 3.6, 270), ("R4", 3.3, 3.6, 270)]


def block_xy(x, y):
    return round(BLOCK["ux"] - x, 4), round(BLOCK["uy"] - y, 4)


for ref, x, y, rot in BLOCK_PLACE:
    at(ref, *block_xy(x, y), (rot + 180) % 360)
# cell input on the right edge, below the reverse-polarity FET: wire pads, fuse, then the cell-current link R1
# between the fuse and Q1's drain (R1 to the left of the fuse, its VBAT pad up towards the drain)
at("R1", 21.9, 32.6, 90)                # pad 2 (VBAT) up, pad 1 (VCELL_F) down, next to the fuse's pad 2
at("F1", 24.1, 34.35, 90)               # pad 2 (VCELL_F) up, pad 1 (VCELL) down
at("BT1", 24.1, 38.0, 0)                # pad 1 (+, square) here; pad 2 (-) 36.5 mm up, in the top-right corner
                                        # (0.4 mm from the corner arc and the right edge, 0.5 mm from the top)
# supervisor below the converter output (R21 is the start of the +3V3 rail): EN leaves its series resistor on the
# left through a via and runs up on the back to the escape via of module pin 2
at("U3", 9.6, 32.6, 0)                  # pins 1 (GND) / 2 (nRST) left, 3 (+3V3) right
at("R22", 6.8, 32.6, 90)                # pad 1 (nRST) down, next to U3's pin 2; pad 2 (EN) up
at("C26", 10.6, 35.3, 180)              # pad 1 (+3V3) right, below U3's pin 3
# tongue: SHT40 with SDA/SCL facing the bridge, C29 on the far side between VDD and GND (as Rev A/B)
at("U5", *low(3.4, 2.4), 180)
at("C29", *low(1.4, 2.4), 270)          # pad 1 (+3V3) up, pad 2 (GND) at the bottom edge
at("R27", *low(9.0, 4.0), 270)          # I2C pull-ups past the bridge: pad 1 (+3V3) up, signal down
at("R26", *low(10.6, 4.0), 270)
# USER/BOOT: side-push switch on the bottom edge, actuator 0.5 mm over the edge (pads 0.35 mm inside)
at("SW1", 16.8, H - 1.6, 0)
at("FID1", 19.0, 33.0, 0)
# back: programming pads in one column under the module, between the vias of the UART pins (top) and of the
# button pin (bottom): pad 1 TX at the top .. pad 5 BOOT at the bottom. Test pads next to their nets: EN and VOUT
# left of the I2C lines on the back, VIN, VBAT and IBAT right of them (IBAT next to VBAT: the ammeter goes across
# the two when R1 is out).
J1_XY = (16.0, 4.4)
at("J1", *J1_XY, 0, back=True)
for ref, (x, y) in {"TP1": (18.1, 35.2), "TP2": (15.3, 35.2), "TP3": (10.6, 34.4), "TP4": (7.4, 33.0),
                    "TP5": (20.9, 35.2)}.items():
    at(ref, x, y, 0, back=True)


# ------------------------------------------------------------------ outline and rule areas
def outline_path():
    """Edge.Cuts as (kind, points): lines and arcs (start, mid, end). Square corner at the top-left of the board
    proper (module pad 28 is 0.3 mm from the top edge there and the antenna lies over the open strip), rounded
    elsewhere; the left edge of the board proper runs down to the tongue slot, which ends in a half circle."""
    r = CORNER_R
    t = TONGUE
    tx, by, sw = t["tx"], t["by"], t["sw"]
    ys = SLOT_Y

    def arc(cx, cy, rad, a0, a1):
        am = math.radians((a0 + a1) / 2)
        return ("arc", [(cx + rad * math.cos(math.radians(a0)), cy + rad * math.sin(math.radians(a0))),
                        (cx + rad * math.cos(am), cy + rad * math.sin(am)),
                        (cx + rad * math.cos(math.radians(a1)), cy + rad * math.sin(math.radians(a1)))])

    return [("line", [(NOTCH_X, 0), (W - r, 0)]), arc(W - r, r, r, -90, 0),
            ("line", [(W, r), (W, H - r)]), arc(W - r, H - r, r, 0, 90),
            ("line", [(W - r, H), (r, H)]), arc(r, H - r, r, 90, 180),
            ("line", [(0, H - r), (0, ys + sw)]),
            ("line", [(0, ys + sw), (tx, ys + sw)]),
            ("line", [(tx, ys + sw), (tx, H - by - sw / 2)]),
            arc(tx + sw / 2, H - by - sw / 2, sw / 2, 180, 0),                       # slot end (router bit)
            ("line", [(tx + sw, H - by - sw / 2), (tx + sw, ys)]),
            ("line", [(tx + sw, ys), (NOTCH_X, ys)]),
            ("line", [(NOTCH_X, ys), (NOTCH_X, 0)])]


def outline(board):
    L = pcbnew.Edge_Cuts
    for kind, pts in outline_path():
        if kind == "line":
            G.add_line(board, L, *pts)
        else:
            G.add_arc(board, L, *pts)


def outline_polygon():
    pts = []
    for kind, q in outline_path():
        if kind == "line":
            pts.append(q[0])
        else:
            (x0, y0), (xm, ym), (x1, y1) = q
            # centre from the three points, then 15-degree steps from start to end through mid
            ax, ay, bx, by_, cx, cy = x0, y0, xm, ym, x1, y1
            d = 2 * (ax * (by_ - cy) + bx * (cy - ay) + cx * (ay - by_))
            ux = ((ax * ax + ay * ay) * (by_ - cy) + (bx * bx + by_ * by_) * (cy - ay) + (cx * cx + cy * cy) * (ay - by_)) / d
            uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by_ * by_) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
            rad = math.hypot(ax - ux, ay - uy)
            a0 = math.atan2(ay - uy, ax - ux)
            am = math.atan2(by_ - uy, bx - ux)
            a1 = math.atan2(cy - uy, cx - ux)
            sweep = (a1 - a0) % (2 * math.pi)
            if (am - a0) % (2 * math.pi) > sweep:
                sweep -= 2 * math.pi
            n = max(2, int(abs(sweep) / math.radians(15)) + 1)
            for k in range(n):
                a = a0 + sweep * k / n
                pts.append((ux + rad * math.cos(a), uy + rad * math.sin(a)))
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
    tb.SetComment(2, "Rev C: 42 x 42 mm with the cell, no board below the antenna, R1 cell link, J1 BOOT 3V3 GND RX TX")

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

# converter block (block frame, see BLOCK_PLACE): gen_pcb.py's Rev A hand routes without C3, R2 and the test-pad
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
    ("GND", 0.25, [("U1", "3"), (0.0, 0.0)]),                                      # CFG1 = GND (RCFG1 = 0)
    ("CFG2", 0.25, [("U1", "4"), (0.5, 1.95), (1.25, 2.7), ("R3", "1")]),
    ("CFG3", 0.25, [("U1", "5"), (1.0, 1.75), (1.25, 2.0), (3.0, 2.0), (3.3, 2.3), ("R4", "1")]),
    ("GND", 0.3, [("R4", "2"), ("R3", "2"), (0.55, 4.425)]),
]
BLOCK_VIAS = [("GND", (3.9, 1.7)), ("GND", (-5.4, 2.0)), ("GND", (0.55, 4.425))]
# drain of the reverse-polarity FET down to the cell link R1, R1 across to the fuse (board coordinates)
INPUT_ROUTES = [("VBAT", 0.5, [("Q1", "3"), ("R1", "2")]), ("VCELL_F", 0.5, [("R1", "1"), ("F1", "2")])]

# module thermal pad: the datasheet's via pattern (3 in the 2.8 x 0.55 strip, the 4 corners of the 2.8 x 1.6 area;
# the centre of that area is the 0.8 mm hand-soldering hole of the footprint)
EPAD_VIAS = [mod(-0.47 + dx, 2.01) for dx in (-1.05, 0.0, 1.05)] + \
            [mod(-0.47 + dx, 3.73 + dy) for dx in (-1.05, 1.05) for dy in (-0.5, 0.5)]
# module escapes, 0.25 mm between the via hole and the module pad of its pin, as for any hole near an SMD pad:
# pin 1 (+3V3) to C24 and a via inside the pad ring, pin 14 to C23 and a via for J1's 3V3 pad; the UART pins of
# the top row (board edge) down to vias, from where they run on the back to J1; EN, SDA, SCL and the button
# inwards to vias (see BACK_ROUTES)
TOP_ESCAPES = (("21", "U0RXD"), ("22", "U0TXD"))
_PIN_X = {str(k): round(MX - 2.9 + 1.5 * (k - 1), 4) for k in range(1, 10)}            # bottom row, pins 1-9
_PIN_X.update({str(k): round(MX - 2.9 + 1.5 * (28 - k), 4) for k in range(20, 29)})    # top row, pins 20-28
VIA_IN_BOTTOM = round(MY + 7.1, 4)      # 16.9: inside the pad ring, above the bottom row
VIA_IN_TOP = round(MY - 7.1, 4)         # 2.7: inside the pad ring, below the top row
SCL_VIA = (_PIN_X["6"], VIA_IN_BOTTOM)
P14_VIA = (round(MX + 8.35, 4), round(MY + 0.75, 4))      # (18.35, 10.55): inside the ring, level with pin 14
# the supervisor's EN line leaves R22 through this via (board coordinates)
EN_VIA = (6.75, 30.85)
# +3V3 from the start of the rail (R21) to the back, where it joins the trunk under the module
RAIL_VIA = (8.65, 27.4)
MOD_VIAS = [("+3V3", (_PIN_X["1"], VIA_IN_BOTTOM)), ("+3V3", P14_VIA), ("+3V3", RAIL_VIA), ("EN", EN_VIA)] + \
    [(net, (_PIN_X[pin], VIA_IN_TOP)) for pin, net in TOP_ESCAPES] + \
    [("EN", (_PIN_X["2"], VIA_IN_BOTTOM)), ("I2C_SDA", (_PIN_X["5"], VIA_IN_BOTTOM)),
     ("BTN_USER", (_PIN_X["8"], VIA_IN_BOTTOM)), ("I2C_SCL", SCL_VIA)]
MOD_ROUTES = [
    ("+3V3", POWER_W, [("U4", "1"), ("C24", "1")]),
    ("+3V3", POWER_W, [("U4", "1"), (_PIN_X["1"], VIA_IN_BOTTOM)]),
    ("+3V3", POWER_W, [("U4", "14"), ("C23", "1")]),
    ("+3V3", POWER_W, [("U4", "14"), P14_VIA]),
    ("+3V3", POWER_W, [("R21", "2"), RAIL_VIA]),
    ("EN", SIGNAL_W, [("R22", "2"), EN_VIA]),
    ("GND", 0.3, [("C31", "2"), ("C25", "2")]),
] + [(net, SIGNAL_W, [("U4", pin), (_PIN_X[pin], VIA_IN_TOP)]) for pin, net in TOP_ESCAPES] + [
    ("EN", SIGNAL_W, [("U4", "2"), (_PIN_X["2"], VIA_IN_BOTTOM)]),
    ("I2C_SDA", SIGNAL_W, [("U4", "5"), (_PIN_X["5"], VIA_IN_BOTTOM)]),
    ("BTN_USER", SIGNAL_W, [("U4", "8"), (_PIN_X["8"], VIA_IN_BOTTOM)]),
    ("I2C_SCL", SIGNAL_W, [("U4", "6"), SCL_VIA]),
]

# Long lines on the back, laid out so that none has to cross another (B.Cu, board coordinates):
#  - J1: TX and RX from their vias under the top row, BOOT from the button pin's via, 3V3 from pin 14's via;
#  - a +3V3 trunk under the module from J1's 3V3 pad to the via of pin 1, joined by the rail from R21 at x = 10;
#  - EN from the supervisor's via up the left side (TP4 on the way) to the via of pin 2;
#  - SDA and SCL straight down to the pull-up vias at x = 12.6 / 12.0, right of the converter's output parts and
#    left of its switch pins; SCL crosses over SDA's via at the top and stays on the inside.
_SDA_X, _SCL_X = 12.6, 12.0
_TRUNK_Y = 12.6
BACK_ROUTES = [
    ("U0TXD", SIGNAL_W, [(_PIN_X["22"], VIA_IN_TOP), ("J1", "1")]),
    ("U0RXD", SIGNAL_W, [(_PIN_X["21"], VIA_IN_TOP), (_PIN_X["21"], 6.14), (16.8, 6.94), ("J1", "2")]),
    ("BTN_USER", SIGNAL_W, [(_PIN_X["8"], VIA_IN_BOTTOM), (16.0, 15.3), ("J1", "5")]),
    ("+3V3", POWER_W, [P14_VIA, (16.88, 12.02), ("J1", "4")]),
    ("+3V3", POWER_W, [("J1", "4"), (15.4, _TRUNK_Y), (7.6, _TRUNK_Y), (_PIN_X["1"], _TRUNK_Y + 0.5),
                       (_PIN_X["1"], VIA_IN_BOTTOM)]),
    ("+3V3", POWER_W, [RAIL_VIA, (10.0, RAIL_VIA[1] - 1.35), (10.0, _TRUNK_Y)]),
    ("EN", SIGNAL_W, [EN_VIA, ("TP4", "1")]),
    ("EN", SIGNAL_W, [EN_VIA, (EN_VIA[0], 18.75), (_PIN_X["2"], VIA_IN_BOTTOM)]),
    ("I2C_SDA", SIGNAL_W, [(_PIN_X["5"], VIA_IN_BOTTOM), (_SDA_X, VIA_IN_BOTTOM + 0.5),
                           (_SDA_X, I2C_VIAS["I2C_SDA"][1] - (_SDA_X - I2C_VIAS["I2C_SDA"][0])),
                           I2C_VIAS["I2C_SDA"]]),
    ("I2C_SCL", SIGNAL_W, [SCL_VIA, (SCL_VIA[0] - 0.7, VIA_IN_BOTTOM - 0.7), (_SCL_X, VIA_IN_BOTTOM - 0.7),
                           (_SCL_X, I2C_VIAS["I2C_SCL"][1] - (_SCL_X - I2C_VIAS["I2C_SCL"][0])),
                           I2C_VIAS["I2C_SCL"]]),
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
    ("VCELL_F", POWER_W, (1.0, 1.0), False),  # fuse side of R1 to its test pad IBAT on the back
    # the short connections at the module pins first: the long lines must not close them in
    ("STRAP_GPIO8", SIGNAL_W, (1.0, 2.0), True),
    ("VBAT_SENSE", SIGNAL_W, (1.0, 1.5), True),
    ("VBAT_MEAS_EN", SIGNAL_W, (1.0, 1.5), True),
    ("SNS_LO", SIGNAL_W, (1.0, 1.5), True),
    ("LED", SIGNAL_W, (1.0, 2.0), True),
    ("LED_A", SIGNAL_W, (1.0, 2.0), True),
    ("U0TXD", SIGNAL_W, (2.0, 1.0), True),       # hand-routed to J1
    ("U0RXD", SIGNAL_W, (2.0, 1.0), True),
    ("EN", SIGNAL_W, (1.0, 1.5), True),          # pin 2 - C25 on the front; the rest is hand-routed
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
    # GND pads that get their own via; the bare pad on the back (J1) joins the B.Cu pour instead
    skip = {"J1", "BT1", "U1"}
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
    """GND vias: a column along the open strip under the module (HDG: dense ground vias next to the antenna),
    then a 2.5 mm grid (sites off the board are skipped by the router)."""
    sites = [(round(NOTCH_X + 0.7, 4), round(MY - 6.8 + 1.0 * k, 4)) for k in range(15)]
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
SILK_LABELS = (("USER/BOOT", None, (14.0, 34.6, 17.5, 38.0)),)
# references that are named in the procedures, with a fallback region of text centres when no spot right next
# to the part is free (R21: the open strip under the antenna is gone from its left side)
LINK_REFS = (("R21", (7.4, 25.0, 9.6, 26.9)), ("R1", (19.0, 30.8, 22.0, 35.0)))
# back test-pad labels: offsets from the pad tried in order (IBAT above its pad: the cell marks are below)
TP_LABEL_OFFSETS = {"TP5": ((0, -1.75), (0, 1.75))}
# back: one label per bare pad, J1's beside its column (the back view is the mirror image)
J1_NAMES = {"1": "TX", "2": "RX", "3": "GND", "4": "3V3", "5": "BOOT"}
# back texts in two blocks, (text, size, bold, dy from the block's first line); each block goes to the first
# spot of its region (centres of the first line) where no line touches a bare pad, a cut or another text
BACK_BLOCKS = (
    ([("Matter temperature Sensor", 0.8, False, 0.0), ("Villa Nest", 1.8, True, 2.3), ("Made in Vietnam", 1.0, False, 4.6)],
     (14.4, 21.4, 17.2, 23.0)),
    ([("CR123A 3V ONLY", 1.0, True, 0.0), ("NO CHARGE", 1.0, True, 1.6), ("H2W-123 Rev %s" % D.REV, 0.8, False, 3.3),
      (D.DATE, 0.8, False, 4.5)],
     (12.5, 27.2, 16.0, 28.6)),
)


def text_width(text, size):
    return 0.9 * size * len(text)


class BackSilk:
    """Free-spot search for B.SilkS text: clear of the bare pads on the back (grown by 0.2 mm), of the tongue slot,
    the antenna notch and the board edge (0.4 mm), and of the texts already placed. The large texts cross signal
    vias here and there (the board is full of them); the stitching vias are placed later and keep out of all text."""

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

    def text_right_of(self, text, x_left, y, size=0.8, bold=False):
        """Text whose bounding box starts at x_left (the box is wider than the glyphs)."""
        t = G.silk_text(self.board, text, 0, 0, size, layer="B.SilkS", bold=bold)
        x1, _, x2, _ = self._box(t.GetBoundingBox(), 0.0)
        self.board.Remove(t)
        return self.text(text, x_left + (x2 - x1) / 2 + (0 - (x1 + x2) / 2), y, size, bold)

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
    # a reference must not touch its own part's outline either (KiCad DRC silk_overlap)
    sp.obst = [(x1, y1, x2, y2, None) for x1, y1, x2, y2, _ in sp.obst]
    t = TONGUE
    tx, ty, by, sw = t["tx"], t["ty"], t["by"], t["sw"]
    sp.cuts = [(0, H - ty - sw, tx + sw, H - ty), (tx, H - ty - sw, tx + sw, H - by), (0, 0, NOTCH_X, SLOT_Y)]
    hidden, missing = [], []
    order = sorted(board.GetFootprints(), key=lambda f: -f.GetCourtyard(pcbnew.F_CrtYd).Area()
                   if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else 0)

    def txt(text, size=1.0, bold=False, layer="F.SilkS"):
        return G.silk_text(board, text, 0, 0, size, bold=bold, layer=layer)

    # polarity of the cell wires, drawn as lines left of each pad (the pads are 0.4 mm from the right edge and the
    # fuse is right above the + pad); repeated on the back
    bt = board.FindFootprintByReference("BT1")
    for pd in bt.Pads():
        q = pd.GetPosition()
        plus = pd.GetNumber() == "1"
        mx, my = pcbnew.ToMM(q.x) - OX - 2.0, pcbnew.ToMM(q.y) - OY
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
    for ref, (rx1, ry1, rx2, ry2) in LINK_REFS:
        fp = board.FindFootprintByReference(ref)
        if sp.place_reference(fp):
            continue
        nx, ny = int(round((rx2 - rx1) / 0.1)) + 1, int(round((ry2 - ry1) / 0.1)) + 1
        cands = [(rx1 + 0.1 * i, ry1 + 0.1 * k, 0) for k in range(ny) for i in range(nx)]
        if sp.place_text(fp.Reference(), cands, owner=ref):
            fp.Reference().SetVisible(True)
        else:
            missing.append(ref)
    for fp in order:
        ref = fp.GetReference()
        if ref in dict(LINK_REFS):
            continue
        if fp.IsFlipped() or ref in ("U4", "BT1") or not sp.place_reference(fp):
            fp.Reference().SetVisible(False)
            hidden.append(ref)

    # ---- back: pad names, product name (user's text), cell warning, board name and date
    bs = BackSilk(board, sp.cuts)
    j1 = board.FindFootprintByReference("J1")
    for pd in j1.Pads():
        q = pd.GetPosition()
        x, y = pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY
        name = J1_NAMES[pd.GetNumber()]
        # beside the pad, towards the right edge (the left side of the column seen from the back)
        if not bs.text_right_of(name, x + pd.GetSizeX() / 2e6 + 0.2, y):
            missing.append("J1 " + name)
    for fp in board.GetFootprints():
        if fp.GetReference().startswith("TP"):
            q = fp.GetPosition()
            x, y = pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY
            dx = 1.15 + text_width(fp.GetValue(), 0.8) / 2
            offs = TP_LABEL_OFFSETS.get(fp.GetReference(), ((0, 1.75), (0, -1.75))) + ((dx, 0), (-dx, 0))
            if not any(bs.text(fp.GetValue(), x + ox, y + oy) for ox, oy in offs):
                missing.append(fp.GetReference() + " " + fp.GetValue())
    for pd in bt.Pads():
        q = pd.GetPosition()
        # "+" at or a little above the pad's level; "-" (top-right corner) a little below it: its text box would
        # reach the top-edge margin
        plus = pd.GetNumber() == "1"
        if not any(bs.text("+" if plus else "-", pcbnew.ToMM(q.x) - OX - 2.2, pcbnew.ToMM(q.y) - OY + dy, 1.2, True)
                   for dy in ((-0.3, -0.15, 0.0) if plus else (0.15, 0.3, 0.45))):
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
