"""
TH-SENSOR-H2W-123 Rev A - single source of truth for the electrical design.

ESP32-H2-WROOM-02C-H4S module (bought and hand-soldered by the user, not in the JLC BOM), ONE CR123A
(IEC CR17345) beside the board, wired to two pads, a resettable fuse at the + pad, P-MOSFET reverse-polarity
protection, one TPS63900 (3.3 V, 100 mA input current limit), SHT40 on a thermally separated tongue,
current-measurement links. Outputs: hardware/wroom123/ (docs/hardware.md).

Every part: reference, symbol, footprint, value, sourcing fields and the net of every pin.
gen_schematic.py draws the schematic from this table and then checks the netlist exported by KiCad
against it (parity); gen_pcb_wroom123.py loads the nets from the KiCad netlist.

Sourcing fields were looked up on the JLCPCB parts API (tools/jlc_lookup.py); stock and Basic/Extended
status change daily and must be re-checked before ordering (docs/assembly.md).

History: this table once described four boards (Rev B with an ESP32-H2-MINI-1 and a CR2450, a bare-chip
board, a CR2450 WROOM board and this one). Only the CR123A board is kept (2026-11-30, docs/decisions.md
D28); the branches for the other boards below are no longer reachable (TH_VARIANT must be "wroom123")
and are left in place unchanged because the CR123A netlist is built through the same code and could not
be regenerated and re-checked without KiCad when they were retired.
"""
import os as _os

VARIANT = _os.environ.get("TH_VARIANT", "wroom123")
if VARIANT != "wroom123":
    raise SystemExit("only the CR123A board (TH_VARIANT=wroom123) is kept, not %r (docs/decisions.md D28)" % VARIANT)
WROOM = VARIANT in ("wroom", "wroom123")            # boards with the ESP32-H2-WROOM-02C module
CR123 = VARIANT == "wroom123"                       # the board with the CR123A cell
_HW = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
if VARIANT == "module":
    PROJECT = "th_sensor_h2"
    TITLE = "TH-SENSOR-H2 thermo-hygrometer"
    REV = "B"
    DATE = "2026-10-30"
    HW_DIR = _HW                                    # hardware/kicad, hardware/production, ...
    BOARD_NAME = "TH-SENSOR-H2"
elif VARIANT == "chip":
    PROJECT = "th_sensor_h2c"
    TITLE = "TH-SENSOR-H2C thermo-hygrometer (bare ESP32-H2 chip)"
    REV = "A"
    DATE = "2026-11-06"
    HW_DIR = _os.path.join(_HW, "chip")             # hardware/chip/kicad, hardware/chip/production, ...
    BOARD_NAME = "TH-SENSOR-H2C"
elif VARIANT == "wroom":
    PROJECT = "th_sensor_h2w"
    TITLE = "TH-SENSOR-H2W thermo-hygrometer (ESP32-H2-WROOM-02C module)"
    REV = "A"
    DATE = "2026-11-08"
    HW_DIR = _os.path.join(_HW, "wroom")            # hardware/wroom/kicad, hardware/wroom/production, ...
    BOARD_NAME = "TH-SENSOR-H2W"
else:
    PROJECT = "th_sensor_h2w123"
    TITLE = "TH-SENSOR-H2W-123 thermo-hygrometer (ESP32-H2-WROOM-02C module, CR123A cell)"
    REV = "C"
    DATE = "2026-12-04"
    HW_DIR = _os.path.join(_HW, "wroom123")         # hardware/wroom123/kicad, hardware/wroom123/production, ...
    BOARD_NAME = "TH-SENSOR-H2W-123"

KSYM = "/usr/share/kicad/symbols/"
# Espressif KiCad libraries (github.com/espressif/kicad-libraries, git dd76561812ab300351234ba6e0ec1295641796f0).
# Only needed to refresh the vendored copies in hardware/wroom123/kicad/lib; without it the generators use those copies.
ESPRESSIF_LIB = _os.environ.get("ESPRESSIF_KICAD_LIB", "/tmp/claude-0/ext/espressif-kicad-libraries")

# symbol sources: lib_id -> (library file, symbol name in that file, nick)
SYMBOLS = {
    "Device:R": (KSYM + "Device.kicad_sym", "R"),
    "Device:C": (KSYM + "Device.kicad_sym", "C"),
    "Device:C_Polarized": (KSYM + "Device.kicad_sym", "C_Polarized"),
    "Device:L": (KSYM + "Device.kicad_sym", "L"),
    "Device:Polyfuse": (KSYM + "Device.kicad_sym", "Polyfuse"),
    "Device:D_Schottky": (KSYM + "Device.kicad_sym", "D_Schottky"),
    "Device:LED": (KSYM + "Device.kicad_sym", "LED"),
    "Device:Battery_Cell": (KSYM + "Device.kicad_sym", "Battery_Cell"),
    "Device:Crystal": (KSYM + "Device.kicad_sym", "Crystal"),
    "Switch:SW_Push": (KSYM + "Switch.kicad_sym", "SW_Push"),
    "Connector:TestPoint": (KSYM + "Connector.kicad_sym", "TestPoint"),
    "Connector_Generic:Conn_01x06": (KSYM + "Connector_Generic.kicad_sym", "Conn_01x06"),
    "Connector_Generic:Conn_01x05": (KSYM + "Connector_Generic.kicad_sym", "Conn_01x05"),
    "Regulator_Switching:TPS63900": (KSYM + "Regulator_Switching.kicad_sym", "TPS63900"),
    "Power_Supervisor:TPS3839DBZ": (KSYM + "Power_Supervisor.kicad_sym", "TPS3839DBZ"),
    "Sensor_Humidity:SHT4x": (KSYM + "Sensor_Humidity.kicad_sym", "SHT4x"),
    "Mechanical:MountingHole": (KSYM + "Mechanical.kicad_sym", "MountingHole"),
    "Mechanical:Fiducial": (KSYM + "Mechanical.kicad_sym", "Fiducial"),
    "power:GND": (KSYM + "power.kicad_sym", "GND"),
    "power:+3V3": (KSYM + "power.kicad_sym", "+3V3"),
    "power:PWR_FLAG": (KSYM + "power.kicad_sym", "PWR_FLAG"),
    # project library (hardware/wroom123/kicad/lib/th_sensor.kicad_sym), written by gen_schematic.py
    "th_sensor:ESP32-H2-MINI-1": (ESPRESSIF_LIB + "/symbols/Espressif.kicad_sym", "ESP32-H2-MINI-1"),
    "th_sensor:ESP32-H2": (ESPRESSIF_LIB + "/symbols/Espressif.kicad_sym", "ESP32-H2"),
    "Device:Crystal_GND24": (KSYM + "Device.kicad_sym", "Crystal_GND24"),
    "Device:Antenna_Shield": (KSYM + "Device.kicad_sym", "Antenna_Shield"),
    "Connector_Generic:Conn_02x03_Odd_Even": (KSYM + "Connector_Generic.kicad_sym", "Conn_02x03_Odd_Even"),
    "th_sensor:AO3401A": (KSYM + "Transistor_FET.kicad_sym", "AO3401A"),
    "th_sensor:2N7002": (KSYM + "Transistor_FET.kicad_sym", "2N7002"),
    # no library has it: gen_schematic.py draws it from the module datasheet (path None)
    "th_sensor:ESP32-H2-WROOM-02C": (None, "ESP32-H2-WROOM-02C"),
}
_DROP = {"module": ("th_sensor:ESP32-H2", "Device:Crystal_GND24", "Device:Antenna_Shield",
                    "Connector_Generic:Conn_02x03_Odd_Even", "th_sensor:ESP32-H2-WROOM-02C", "Device:Polyfuse",
                    "Connector_Generic:Conn_01x05"),
         "chip": ("th_sensor:ESP32-H2-MINI-1", "Connector_Generic:Conn_01x06", "th_sensor:ESP32-H2-WROOM-02C",
                  "Device:Polyfuse", "Connector_Generic:Conn_01x05"),
         "wroom": ("th_sensor:ESP32-H2-MINI-1", "th_sensor:ESP32-H2", "Device:Crystal_GND24", "Device:Antenna_Shield",
                   "Connector_Generic:Conn_01x06", "Device:Polyfuse", "Connector_Generic:Conn_01x05"),
         # Rev C: J1 is one row of five pads (Conn_01x05), not 2 x 3
         "wroom123": ("th_sensor:ESP32-H2-MINI-1", "th_sensor:ESP32-H2", "Device:Crystal_GND24",
                      "Device:Antenna_Shield", "Connector_Generic:Conn_01x06",
                      "Connector_Generic:Conn_02x03_Odd_Even")}[VARIANT]
for _k in _DROP:
    del SYMBOLS[_k]

FP_R0603 = "Resistor_SMD:R_0603_1608Metric"
FP_R0805 = "Resistor_SMD:R_0805_2012Metric"
FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_C1206 = "Capacitor_SMD:C_1206_3216Metric"
FP_SOT23 = "Package_TO_SOT_SMD:SOT-23"

# sourcing shorthands: (LCSC code, manufacturer, MPN)
SRC = {
    "0R_0805": ("C17477", "UNI-ROYAL", "0805W8F0000T5E"),
    "0R_0603": ("C21189", "UNI-ROYAL", "0603WAF0000T5E"),
    "10k": ("C25804", "UNI-ROYAL", "0603WAF1002T5E"),
    "1k": ("C21190", "UNI-ROYAL", "0603WAF1001T5E"),
    "1M": ("C22935", "UNI-ROYAL", "0603WAF1004T5E"),
    "470k": ("C23178", "UNI-ROYAL", "0603WAF4703T5E"),
    "10.5k": ("C22855", "UNI-ROYAL", "0603WAF1052T5E"),
    "16.2k": ("C22885", "UNI-ROYAL", "0603WAF1622T5E"),
    "100n": ("C14663", "YAGEO", "CC0603KRX7R9BB104"),
    "1u": ("C15849", "Samsung", "CL10A105KB8NNNC"),
    "10u": ("C19702", "Samsung", "CL10A106KP8NNNC"),
    "22u_0805": ("C45783", "Samsung", "CL21A226MAQNNNE"),
    "100u_1206": ("C15008", "Samsung", "CL31A107MQHNNNE"),
    "47u_0805": ("C16780", "Samsung", "CL21A476MQYNNNE"),
    "22n": ("C21122", "Samsung", "CL10B223KB8NNNC"),
    "18p": ("C1647", "Samsung", "CL10C180JB8NNNC"),
    "AO3401A": ("C15127", "Alpha & Omega", "AO3401A"),
    "2N7002": ("C8545", "JSCJ", "2N7002"),
    "TPS63900": ("C1518762", "Texas Instruments", "TPS63900DSKR"),
    "TPS3839K33": ("C96333", "Texas Instruments", "TPS3839K33DBZR"),
    "DFE201612E": ("C337893", "Murata", "DFE201612E-2R2M=P2"),
    "WPN201610U": ("C71386", "Sunlord", "WPN201610U2R2MT"),  # CR123A board: 2.0x1.6x1.0, fits the DFE land pattern
    "BS24SMT": ("C964809", "MYOUNG", "BS-24-B4AA016"),
    "470u_elec": ("C2901342", "KNSCHA", "RVT470UF6.3V67RV0038"),
    "470u_tant": ("C7229", "Kyocera AVX", "TAJD477K006RNJ"),  # wroom variant: 470 uF tantalum, case D
    "H2MINI": ("C47967030", "Espressif", "ESP32-H2-MINI-1-H4S"),
    "SHT40": ("C2848306", "Sensirion", "SHT40-AD1B-R3"),
    "FC135": ("C32346", "Seiko Epson", "Q13FC13500004"),
    "TS1187A": ("C318884", "XKB", "TS-1187A-B-A-B"),
    "KT0603R": ("C2286", "KENTO", "KT-0603R"),
    "EVQP7A": ("C79167", "PANASONIC", "EVQP7A01P"),       # side-push tactile switch (wroom variant)
    # CR123A variant (JLC parts search 2026-11-11)
    "PTC_0A5": ("C883122", "BHFUSE", "BSMD1206-050-6V"),  # resettable fuse 1206: hold 0.5 A, trip 1 A, 6 V
    # chip variant (JLC parts search 2026-11-06)
    "H2FH4S": ("C50392664", "Espressif", "ESP32-H2FH4S"),
    "XTAL32M": ("C5210649", "YXC", "X322532MLB4SI"),
    "24nH_0603": ("C162644", "Murata", "LQW18AN24NG00D"),
    "12p": ("C38523", "Samsung", "CL10C120JB8NNNC"),
    "10n": ("C57112", "FH", "0603B103K500NT"),
    "499R": ("C23065", "UNI-ROYAL", "0603WAF4990T5E"),
    "1p5_0201": ("C161414", "Murata", "GRM0335C1H1R5BA01D"),
    "2n4_0201": ("C98042", "Murata", "LQP03TN2N4B02D"),
    "0R_0201": ("C473473", "UNI-ROYAL", "0201WMF0000TEE"),
}

PARTS = []


def part(ref, lib_id, value, footprint, pins, src=None, dnp=False, in_bom=True, on_board=True, desc="", spec="",
         **extra):
    lcsc, mfr, mpn = SRC[src] if src else ("", "", "")
    if not spec:
        if footprint.startswith("Resistor_SMD:"):
            spec = "1% " + footprint.split("_")[2]
        elif footprint.startswith("Capacitor_SMD:"):
            spec = footprint.split("_")[2]
    PARTS.append(dict(ref=ref, lib_id=lib_id, value=value, footprint=footprint, pins=pins, lcsc=lcsc, mfr=mfr,
                      mpn=mpn, dnp=dnp, in_bom=in_bom, on_board=on_board, desc=desc, spec=spec, extra=extra))


# ------------------------------------------------------------------ power path (one CR2450)
if CR123:
    # The cell is not on the board (user, 2026-11-11: the PCB covers the electronics only, the CR123A sits beside
    # it): BT1 is two plated holes for the wires from the enclosure's contacts, one at each end of the cell
    # (2026-12-04: - in the top-right corner, + at the bottom right next to the fuse; short wires). A CR123A can deliver amperes into a short
    # (Energizer 123: 1.5 A continuous, 3.5 A pulse), a coin cell cannot: F1 sits directly at the + pad, before
    # anything else. Its resistance (0.15 .. 0.7 Ohm, JLC listing) drops at most 0.07 V at the converter's
    # 100 mA input limit.
    part("BT1", "Device:Battery_Cell", "CR123A (off board)", "th_sensor:BatteryWirePads_CellEnds_P36.5mm_D1.0mm",
         {"1": "VCELL", "2": "GND"}, in_bom=False,
         desc="Off-board CR123A: two plated 1.0 mm holes, one at each end of the cell (36.5 mm apart), for "
              "the wires from the enclosure's contacts (pad 1 = +, square, bottom); not a part, nothing to place")
    part("F1", "Device:Polyfuse", "0.5A", "Fuse:Fuse_1206_3216Metric", {"1": "VCELL", "2": "VCELL_F"}, src="PTC_0A5",
         spec="PTC 6V hold 0.5A trip 1A 1206",
         desc="Resettable fuse at the cell wires: limits the current into a fault")
else:
    part("BT1", "Device:Battery_Cell", "CR2450 holder", "th_sensor:BatteryHolder_MYOUNG_BS-24-B4AA016_1x2450",
         {"1": "VBAT", "2": "GND"}, src="BS24SMT",
         desc="CR2450 SMT holder, gold-plated contacts, LCP housing (pad 1 = +)")
if CR123:
    # Rev C (user, 2026-12-04): the cell-current link is back, right after the fuse, so that the whole cell current
    # (converter and sense divider) passes it and the ammeter leads stay behind the fuse. Remove R1 and put the
    # ammeter between test pads IBAT (TP5, fuse side) and VBAT (TP1).
    part("R1", "Device:R", "0R", FP_R0805, {"1": "VCELL_F", "2": "VBAT"}, src="0R_0805",
         desc="Cell current-measurement link (remove, ammeter between TP5 IBAT and TP1 VBAT)")
else:
    part("R1", "Device:R", "0R", FP_R0805, {"1": "VBAT", "2": "VBAT_L"}, src="0R_0805",
         desc="Cell current-measurement link (remove, insert ammeter)")
part("Q1", "th_sensor:AO3401A", "AO3401A", FP_SOT23, {"1": "GND", "2": "VIN", "3": "VBAT" if CR123 else "VBAT_L"},
     src="AO3401A",
     desc="Reverse-polarity P-MOSFET (body diode forward, Vgs = -Vcell)")
part("C1", "Device:C", "10uF", FP_C0603, {"1": "VIN", "2": "GND"}, src="10u",
     spec="10V X5R 0603", desc="TPS63900 input cap, next to VIN")
if CR123:
    # Rev B (user, 2026-12-03): one 47 uF 0805 instead of 2 x 100 uF 1206. With the 100 mA input current limit the
    # converter carries the radio bursts at +5 / +8 dBm for the whole cell life without help from the buffers
    # (docs/decisions.md D36); TPS63900 SLVSET3D asks for >= 5 uF effective at the input.
    part("C2", "Device:C", "47uF", FP_C0805, {"1": "VIN", "2": "GND"}, src="47u_0805",
         spec="6.3V X5R 0805", desc="Input buffer next to the cell side of the converter")
else:
    part("C2", "Device:C", "100uF", FP_C1206, {"1": "VIN", "2": "GND"}, src="100u_1206",
         spec="6.3V X5R 1206", desc="Input buffer (coin cell pulse support)")
    part("C3", "Device:C", "100uF", FP_C1206, {"1": "VIN", "2": "GND"}, src="100u_1206",
         spec="6.3V X5R 1206", desc="Input buffer (coin cell pulse support)")
if CR123:
    pass    # no C5: the CR123A carries the radio bursts itself (power model, docs/hardware.md)
elif VARIANT == "wroom":
    # Same 470 uF in a 7.3 x 4.3 mm tantalum (MnO2) case instead of the 7.7 mm tall aluminium can, so that the
    # front stays as low as the module (docs/hardware.md). MnO2, not polymer: polymer tantalums specify
    # ~10x the leakage. The cell (3 V nominal) uses about half of the 6.3 V rating.
    part("C5", "Device:C_Polarized", "470uF", "Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D", {"1": "VIN", "2": "GND"},
         src="470u_tant", spec="6.3V 10% tantalum MnO2 case D 7343-31",
         desc="Bulk input buffer: reports survive mid-life / cold cells (power model, ESTIMATE); leakage to be "
              "measured; pad 1 = + (marked end)")
else:
    part("C5", "Device:C_Polarized", "470uF", "Capacitor_SMD:CP_Elec_6.3x7.7", {"1": "VIN", "2": "GND"},
         src="470u_elec", spec="6.3V Al electrolytic 6.3x7.7mm",
         desc="Bulk input buffer: reports survive mid-life / cold cells (power model, ESTIMATE); leakage to be measured")
part("U1", "Regulator_Switching:TPS63900", "TPS63900DSKR", "Package_SON:WSON-10-1EP_2.5x2.5mm_P0.5mm_EP1.2x2mm",
     {"10": "VIN", "1": "VIN", "2": "GND", "9": "LX1", "7": "LX2", "6": "VOUT",
      "3": "GND" if CR123 else "CFG1", "4": "CFG2", "5": "CFG3", "8": "GND", "11": "GND"},
     src="TPS63900", desc="Buck-boost, SEL=L -> VO(1) = 3.3 V, input current limit 100 mA")
if not CR123:
    part("R2", "Device:R", "0R", FP_R0603, {"1": "CFG1", "2": "GND"}, src="0R_0603",
         desc="RCFG1 (SLVSET3D table 7-2 row RCFG1 = 0 Ohm)")
# Rev C (CR123A board): RCFG1 = 0 Ohm is a short, so CFG1 goes to GND directly (SLVSET3D table 7-2, same setting)
part("R3", "Device:R", "10.5k", FP_R0603, {"1": "CFG2", "2": "GND"}, src="10.5k",
     spec="1% 100ppm 0603", desc="RCFG2: 100 mA input current limit (table 7-2; option 13.3k = 50 mA)")
part("R4", "Device:R", "16.2k", FP_R0603, {"1": "CFG3", "2": "GND"}, src="16.2k",
     spec="1% 100ppm 0603", desc="RCFG3: VO(1) = 3.3 V (table 7-3), selected by SEL = low")
if CR123:
    # User, 2026-11-27: a cheaper inductor that needs no PCB change. Sunlord WPN201610U2R2MT (datasheet
    # "Wire Wound SMD Power Inductors - WPN Series"): 2.2 uH +-20 %, DCR 0.120 max / 0.100 typ Ohm, Isat
    # 1.80 / 2.10 A, Irms 1.90 / 2.20 A, 2.0 x 1.6 x 1.0 mm, 0.6 mm terminals; recommended land 0.7 x 1.7 mm
    # pads, 0.7 mm gap, which the Murata pattern (0.8 x 1.8 mm, 0.8 mm gap) covers. TPS63900 (SLVSET3D,
    # recommended operating conditions): L = 2.2 uH, Isat >= 1 A for the <= 100 mA input current settings.
    part("L1", "Device:L", "2.2uH", "th_sensor:L_Murata_DFE201612E", {"1": "LX1", "2": "LX2"},
         src="WPN201610U", desc="2.2 uH, Isat 1.8 A (max column), 120 mOhm max; on the DFE201612E land pattern")
else:
    part("L1", "Device:L", "2.2uH", "th_sensor:L_Murata_DFE201612E", {"1": "LX1", "2": "LX2"},
         src="DFE201612E", desc="2.2 uH, Isat 2.4 A, 116 mOhm")
part("C4", "Device:C", "22uF", FP_C0805, {"1": "VOUT", "2": "GND"}, src="22u_0805",
     spec="25V X5R 0805", desc="TPS63900 output cap, next to VOUT")


# ------------------------------------------------------------------ 3V3 rail, supervisor, reset
if CR123:
    # Rev B: one 47 uF 0805 instead of 2 x 100 uF 1206 (D36): C4 + C21 ~ 25 uF effective at 3.3 V, above the
    # 10 uF minimum of SLVSET3D; the module's TX bursts are carried by the converter, not by this capacitor.
    part("C21", "Device:C", "47uF", FP_C0805, {"1": "VOUT", "2": "GND"}, src="47u_0805",
         spec="6.3V X5R 0805", desc="Rail bulk")
else:
    part("C21", "Device:C", "100uF", FP_C1206, {"1": "VOUT", "2": "GND"}, src="100u_1206",
         spec="6.3V X5R 1206", desc="Rail bulk")
    part("C22", "Device:C", "100uF", FP_C1206, {"1": "VOUT", "2": "GND"}, src="100u_1206",
         spec="6.3V X5R 1206", desc="Rail bulk")
part("R21", "Device:R", "0R", FP_R0805, {"1": "VOUT", "2": "+3V3"}, src="0R_0805",
     desc="Load current-measurement link (module, sensor, LED, supervisor)")
part("U3", "Power_Supervisor:TPS3839DBZ", "TPS3839K33DBZR", FP_SOT23, {"3": "+3V3", "1": "GND", "2": "nRST"},
     src="TPS3839K33", desc="2.93 V supervisor, push-pull, 200 ms delay")
part("C26", "Device:C", "100nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="100n", desc="U3 bypass")
part("R22", "Device:R", "10k", FP_R0603, {"1": "nRST", "2": "EN"}, src="10k",
     desc="Isolates the push-pull supervisor from the RST button / J1")
part("C25", "Device:C", "1uF", FP_C0603, {"1": "EN", "2": "GND"}, src="1u", desc="EN RC (Espressif reference)")
if not WROOM:                  # wroom: no RST button (reset = EN test pad to GND: TP4 on the CR123A board, TP6 otherwise)
    part("SW2", "Switch:SW_Push", "RST", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", {"1": "EN", "2": "GND"},
         src="TS1187A", desc="Reset")

# ------------------------------------------------------------------ radio: module or bare chip
if VARIANT == "module":
    part("U4", "th_sensor:ESP32-H2-MINI-1", "ESP32-H2-MINI-1-H4S", "th_sensor:ESP32-H2-MINI-1",
         {"3": "+3V3", "15": "+3V3", "8": "EN",
          "16": "VBAT_MEAS_EN", "19": "VBAT_SENSE", "18": None,
          "12": "XTAL_32K_P", "13": "XTAL_32K_N",
          "20": "I2C_SDA", "21": "I2C_SCL", "24": "LED", "22": "STRAP_GPIO8", "23": "BTN_USER",
          "26": "USB_DM", "27": "USB_DP", "30": "U0RXD", "31": "U0TXD",
          "5": None, "6": None, "9": None, "10": None, "25": None,
          **{str(p): "GND" for p in [1, 2, 11, 14] + list(range(36, 54))}},
         src="H2MINI", desc="4 MB flash, PCB antenna; JLC stock 0 on 2026-10-29")
    part("C23", "Device:C", "10uF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="10u", spec="10V X5R 0603", desc="Module decoupling")
    part("C24", "Device:C", "100nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="100n", desc="Module decoupling")
elif WROOM:
    # ESP32-H2-WROOM-02C datasheet v1.2: table 2 "Pin Definitions", figure 7 land pattern. The user buys and
    # hand-solders the module, so it is not in the JLC BOM/CPL (in_bom=False). VBAT (14) is tied to the module's
    # 3V3 inside it (R2 = 0R, datasheet section 8); tied to +3V3 here as well, as on Rev B. EN has no RC inside
    # the module (section 8): R22/C25 stay. TXD0 has a 499R series resistor inside the module.
    part("U4", "th_sensor:ESP32-H2-WROOM-02C", "ESP32-H2-WROOM-02C-H4S", "th_sensor:ESP32-H2-WROOM-02C",
         {"1": "+3V3", "2": "EN", "3": None, "4": "VBAT_SENSE", "5": "I2C_SDA", "6": "I2C_SCL", "7": "STRAP_GPIO8",
          "8": "BTN_USER", "9": "GND", "10": "VBAT_MEAS_EN", "11": "XTAL_32K_P", "12": "XTAL_32K_N", "13": "GND",
          "14": "+3V3", "15": "LED", "16": None, "17": None, "18": None, "19": None, "20": None, "21": "U0RXD",
          "22": "U0TXD", "23": None if CR123 else "USB_DM", "24": None if CR123 else "USB_DP", "25": None,
          "26": None, "27": None, "28": None, "29": "GND"},
         in_bom=False, desc="User-supplied, hand-soldered (not in the JLC BOM/CPL): 4 MB flash variant -H4S, PCB antenna "
                            "overhanging the board edge")
    part("C23", "Device:C", "10uF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="10u", spec="10V X5R 0603", desc="Module decoupling")
    part("C24", "Device:C", "100nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="100n", desc="Module decoupling")
else:
    # Pin numbers: ESP32-H2 QFN32 (datasheet v1.3 / Espressif KiCad symbol "ESP32-H2"). Supply pins and
    # their capacitors follow the ESP32-H2 Hardware Design Guidelines v1.6 reference schematic
    # (esp32h2-sche-core.png): VDD3P3 pins 1/2: 10 uF + 1 uF + 0.1 uF; pins 30/31: 10 nF; pin 27: 0.1 uF +
    # 1 uF; VDDPST2 (20), VDDA_PMU (19) and VDDPST1 (9): 0.1 uF each; VBAT (18) tied to 3V3 (R2 = 0 there).
    part("U4", "th_sensor:ESP32-H2", "ESP32-H2FH4S", "th_sensor:QFN-32-1EP_4x4mm_P0.4mm_EP2.9x2.9mm",
         {"1": "+3V3", "2": "+3V3", "3": None, "4": None, "5": None, "6": None, "7": None, "8": "VBAT_SENSE",
          "9": "+3V3", "10": "STRAP_GPIO8", "11": "BTN_USER", "12": "I2C_SDA", "13": "I2C_SCL", "14": "VBAT_MEAS_EN",
          "15": "XTAL_32K_P", "16": "XTAL_32K_N", "17": "EN", "18": "+3V3", "19": "+3V3", "20": "+3V3",
          "21": "LED", "22": "U0RXD", "23": "U0TXD", "24": None, "25": "USB_DM", "26": "USB_DP", "27": "+3V3",
          "28": "XTAL_N", "29": "XTAL_P_IC", "30": "+3V3", "31": "+3V3", "32": "LNA_IN", "33": "GND"},
         src="H2FH4S", desc="ESP32-H2 QFN32 4x4, 4 MB in-package flash; JLC stock 0 on 2026-11-06 (ESP32-H2FH4, "
                            "C22470214, in stock: older ordering code, check the chip revision before using it)")
    part("C40", "Device:C", "10uF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="10u", spec="10V X5R 0603",
         desc="VDD3P3 pins 1/2 (HDG: 10 uF)")
    part("C41", "Device:C", "1uF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="1u", desc="VDD3P3 pins 1/2 (HDG: 1 uF)")
    part("C42", "Device:C", "100nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="100n", desc="VDD3P3 pins 1/2 (HDG: 0.1 uF)")
    part("C43", "Device:C", "10nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="10n", desc="VDD3P3 pins 30/31 (HDG: 10 nF)")
    part("C44", "Device:C", "100nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="100n", desc="VDD3P3 pin 27 (HDG: 0.1 uF)")
    part("C45", "Device:C", "1uF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="1u", desc="VDD3P3 pin 27 (HDG: 1 uF)")
    part("C46", "Device:C", "100nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="100n", desc="VDDPST2 pin 20 (HDG: 0.1 uF)")
    part("C47", "Device:C", "100nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="100n",
         desc="VDDA_PMU pin 19 / VBAT pin 18 (HDG: 0.1 uF)")
    part("C48", "Device:C", "100nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="100n", desc="VDDPST1 pin 9 (HDG: 0.1 uF)")
    # 32 MHz main crystal: HDG requires +-10 ppm; 9 pF load like the crystal in Espressif's MINI-1 BOM.
    # C49/C50 from C_L = C49*C50/(C49+C50) + C_stray with ~3 pF stray (ESTIMATE): tune at bring-up.
    part("Y2", "Device:Crystal_GND24", "32MHz", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
         {"1": "XTAL_P", "2": "GND", "3": "XTAL_N", "4": "GND"}, src="XTAL32M",
         spec="CL 9pF, +-10ppm, 40 ohm", desc="Main crystal, 32 MHz +-10 ppm (HDG requirement)")
    part("C49", "Device:C", "12pF", FP_C0603, {"1": "XTAL_P", "2": "GND"}, src="12p", spec="50V C0G 0603",
         desc="Crystal load cap (start value, tune for +-10 ppm)")
    part("C50", "Device:C", "12pF", FP_C0603, {"1": "XTAL_N", "2": "GND"}, src="12p", spec="50V C0G 0603",
         desc="Crystal load cap (start value, tune for +-10 ppm)")
    part("L3", "Device:L", "24nH", "Inductor_SMD:L_0603_1608Metric", {"1": "XTAL_P_IC", "2": "XTAL_P"},
         src="24nH_0603", spec="2% 0603", desc="Series element on XTAL_P (HDG: 24 nH start value)")
    part("R40", "Device:R", "499R", FP_R0603, {"1": "U0TXD", "2": "U0TXD_J"}, src="499R",
         desc="U0TXD series resistor (HDG recommendation)")
    # RF: ANT -> C51 (shunt) -> L4 (series) -> C52 (shunt) -> R41 (series) -> L5 (shunt, not fitted) -> antenna.
    # HDG "CLCCL" network; positions C12/L2/C11/C3/L1 in the HDG figure. Start values from the HDG
    # recommended ranges (C 1.2-1.8 pF, L 2.0-3.0 nH), 0201 as the HDG asks; they must be tuned with a
    # network analyser (retired H2C board, git history). R41 0R: Espressif's MINI-1 feeds its PCB antenna without a
    # DC block, so the antenna-side series position starts as a link.
    part("C51", "Device:C", "1.5pF", "Capacitor_SMD:C_0201_0603Metric", {"1": "LNA_IN", "2": "GND"}, src="1p5_0201",
         spec="50V C0G 0201 +-0.1pF", desc="RF match, shunt at the chip (HDG C12), start value: TUNE")
    part("L4", "Device:L", "2.4nH", "Inductor_SMD:L_0201_0603Metric", {"1": "LNA_IN", "2": "RF_M"}, src="2n4_0201",
         spec="0201 +-0.1nH", desc="RF match, series (HDG L2), start value: TUNE")
    part("C52", "Device:C", "1.5pF", "Capacitor_SMD:C_0201_0603Metric", {"1": "RF_M", "2": "GND"}, src="1p5_0201",
         spec="50V C0G 0201 +-0.1pF", desc="RF match, shunt (HDG C11), start value: TUNE")
    part("R41", "Device:R", "0R", "Resistor_SMD:R_0201_0603Metric", {"1": "RF_M", "2": "RF_ANT"}, src="0R_0201",
         spec="0201", desc="Antenna match, series position (HDG C3): link until tuned")
    part("L5", "Device:L", "DNP", "Inductor_SMD:L_0201_0603Metric", {"1": "RF_ANT", "2": "GND"}, dnp=True,
         desc="Antenna match, shunt position (HDG L1): not fitted until tuned")
    part("AE1", "Device:Antenna_Shield", "PCB IFA", "th_sensor:Antenna_TI_DN007_IFA_2.4GHz_Mirrored",
         {"1": "RF_ANT", "2": "GND"}, in_bom=False,
         desc="2.4 GHz inverted-F PCB antenna, TI DN007 (SWRU120D) geometry as its mirror image, copper only")
part("Y1", "Device:Crystal", "32.768kHz", "Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm",
     {"1": "XTAL_32K_P", "2": "XTAL_32K_N"}, src="FC135", spec="CL 12.5pF, ESR<=70k, 20ppm", desc="Epson FC-135, ESR <= 70 kOhm")
part("C27", "Device:C", "18pF", FP_C0603, {"1": "XTAL_32K_P", "2": "GND"}, src="18p",
     spec="50V C0G 0603", desc="Load cap (CL 12.5 pF, ~3 pF stray assumed; tune at bring-up)")
part("C28", "Device:C", "18pF", FP_C0603, {"1": "XTAL_32K_N", "2": "GND"}, src="18p",
     spec="50V C0G 0603", desc="Load cap")
if WROOM:
    part("SW1", "Switch:SW_Push", "USER/BOOT", "Button_Switch_SMD:SW_SPST_EVQP7A",
         {"1": "BTN_USER", "2": "GND"}, src="EVQP7A",
         desc="GPIO9: user button, BOOT strap at reset; side-push, actuator over the %s board edge"
              % ("bottom" if CR123 else "left"))
else:
    part("SW1", "Switch:SW_Push", "USER/BOOT", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A",
         {"1": "BTN_USER", "2": "GND"}, src="TS1187A", desc="GPIO9: user button, BOOT strap at reset")
part("R23", "Device:R", "10k", FP_R0603, {"1": "+3V3", "2": "BTN_USER"}, src="10k",
     desc="GPIO9 pull-up (strap, deep-sleep wake)")
part("R24", "Device:R", "10k", FP_R0603, {"1": "+3V3", "2": "STRAP_GPIO8"}, src="10k",
     desc="GPIO8 strap high (needed for download mode)")
part("R25", "Device:R", "1k", FP_R0603, {"1": "LED", "2": "LED_A"}, src="1k", desc="LED ~1.5 mA")
part("D3", "Device:LED", "red", "LED_SMD:LED_0603_1608Metric", {"1": "GND", "2": "LED_A"}, src="KT0603R",
     desc="Status LED")
if VARIANT == "module":
    part("J1", "Connector_Generic:Conn_01x06", "DEBUG", "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
         {"1": "U0TXD", "2": "U0RXD", "3": "USB_DP", "4": "USB_DM", "5": "BTN_USER", "6": "GND"}, dnp=True,
         desc="Debug/programming pads (not fitted): 1 TX 2 RX 3 D+ 4 D- 5 BOOT 6 GND; board powered by the cell")
elif CR123:
    # Rev C (user, 2026-12-03): one row BOOT, 3V3, GND, RX, TX and no USB pads (D+/D- of the module are left open).
    # The numbers keep TX = 1, RX = 2 and BOOT = 5 of Rev A/B; 3 and 4 were D+/D- and are now GND and 3V3.
    part("J1", "Connector_Generic:Conn_01x05", "DEBUG", "th_sensor:TestPads_1x05_P2.54mm_SMD",
         {"1": "U0TXD", "2": "U0RXD", "3": "GND", "4": "+3V3", "5": "BTN_USER"}, dnp=True,
         desc="Programming SMD pads on the back (no holes), one row at 2.54 mm: 5 BOOT 4 3V3 3 GND 2 RX 1 TX; 3V3 "
              "powers the board from the USB-UART adapter, with the cell removed")
elif WROOM:
    part("J1", "Connector_Generic:Conn_02x03_Odd_Even", "DEBUG", "th_sensor:TestPads_2x03_P2.54mm_SMD",
         {"1": "U0TXD", "2": "U0RXD", "3": "USB_DP", "4": "USB_DM", "5": "BTN_USER", "6": "GND"}, dnp=True,
         desc="Debug/programming SMD pads (no holes), 2x3 at 2.54 mm: 1 TX 2 RX 3 D+ 4 D- 5 BOOT 6 GND; wires or "
              "pogo pins; board powered by the cell")
else:
    part("J1", "Connector_Generic:Conn_02x03_Odd_Even", "DEBUG",
         "Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical",
         {"1": "U0TXD_J", "2": "U0RXD", "3": "USB_DP", "4": "USB_DM", "5": "BTN_USER", "6": "GND"}, dnp=True,
         desc="Debug/programming pads (not fitted), 2x3: 1 TX 2 RX 3 D+ 4 D- 5 BOOT 6 GND; board powered by the cell")

# ------------------------------------------------------------------ sensor
part("U5", "Sensor_Humidity:SHT4x", "SHT40-AD1B-R3",
     "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad",
     {"1": "I2C_SDA", "2": "I2C_SCL", "3": "+3V3", "4": "GND"}, src="SHT40", desc="I2C address 0x44")
part("C29", "Device:C", "100nF", FP_C0603, {"1": "+3V3", "2": "GND"}, src="100n", desc="SHT40 bypass")
part("R26", "Device:R", "10k", FP_R0603, {"1": "+3V3", "2": "I2C_SDA"}, src="10k", desc="I2C pull-up")
part("R27", "Device:R", "10k", FP_R0603, {"1": "+3V3", "2": "I2C_SCL"}, src="10k", desc="I2C pull-up")

# ------------------------------------------------------------------ cell voltage sense
part("R31", "Device:R", "470k", FP_R0603, {"1": "VBAT", "2": "VBAT_SENSE"}, src="470k", desc="Divider top")
part("R32", "Device:R", "470k", FP_R0603, {"1": "VBAT_SENSE", "2": "SNS_LO"}, src="470k", desc="Divider bottom")
part("C31", "Device:C", "22nF", FP_C0603, {"1": "VBAT_SENSE", "2": "GND"}, src="22n", desc="ADC hold cap, tau 5.2 ms")
part("Q3", "th_sensor:2N7002", "2N7002", FP_SOT23, {"1": "VBAT_MEAS_EN", "2": "GND", "3": "SNS_LO"},
     src="2N7002", desc="Divider low-side switch")
part("R35", "Device:R", "1M", FP_R0603, {"1": "VBAT_MEAS_EN", "2": "GND"}, src="1M",
     desc="Keeps the sense switch off in reset/sleep")

# ------------------------------------------------------------------ test points, mechanics
# Rev C (CR123A board): +3V3 and GND are on J1, so the test pads keep the four nets J1 does not have
TEST_PADS = ["VBAT", "VIN", "VOUT", "EN"] if CR123 else ["VBAT", "VIN", "VOUT", "+3V3", "GND", "EN"]
for i, net in enumerate(TEST_PADS, 1):
    part(f"TP{i}", "Connector:TestPoint", net.replace("+", ""), "TestPoint:TestPoint_Pad_D1.5mm", {"1": net},
         in_bom=False, desc="Test pad")
if CR123:   # the fuse side of the cell-current link R1, labelled for its use
    part("TP5", "Connector:TestPoint", "IBAT", "TestPoint:TestPoint_Pad_D1.5mm", {"1": "VCELL_F"},
         in_bom=False, desc="Test pad: cell side of R1 (ammeter to TP1 with R1 removed)")
part("FID1", "Mechanical:Fiducial", "FID", "Fiducial:Fiducial_1mm_Mask2mm", {}, in_bom=False)
part("FID2", "Mechanical:Fiducial", "FID", "Fiducial:Fiducial_1mm_Mask2mm", {}, in_bom=False)


def nets():
    """net name -> sorted list of (ref, pin)"""
    out = {}
    for p in PARTS:
        for pin, net in p["pins"].items():
            if net:
                out.setdefault(net, []).append((p["ref"], pin))
    return {k: sorted(v) for k, v in sorted(out.items())}


if __name__ == "__main__":
    for net, members in nets().items():
        print(f"{net:14s} {len(members):3d}  " + " ".join(f"{r}.{p}" for r, p in members[:12]))
    print(len(PARTS), "parts")
