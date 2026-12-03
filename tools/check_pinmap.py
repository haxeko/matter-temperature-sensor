#!/usr/bin/env python3
"""Cross-check firmware/components/board/include/board_pins.h against the KiCad schematic of the board
(TH-SENSOR-H2W-123, ESP32-H2-WROOM-02C module, hardware/wroom123/kicad).

Every `#define BOARD_GPIO_* <gpio>  /* module pin <n>, net <NET> ... */` must satisfy:
  - GPIO <gpio> is module pin <n> of the ESP32-H2-WROOM-02C (datasheet v1.2, table 2 "Pin Definitions"),
  - the schematic connects U4 pin <n> to net <NET>.
The ADC channel define must match the ESP32-H2 ADC1 mapping, every GPIO in BOARD_UNUSED_GPIO_LIST must sit
on a module pin the schematic leaves unconnected, and no connected GPIO pin may be missing from the header.

Usage:
    tools/check_pinmap.py                       # exports the netlist with kicad-cli; exit 1 on any mismatch
    tools/check_pinmap.py --netlist board.net   # use a netlist exported beforehand (KiCad s-expression format)
    tools/check_pinmap.py --markdown            # also print the pin table used in docs/pinmap.md
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PINS_H = os.path.join(ROOT, "firmware", "components", "board", "include", "board_pins.h")
SCH = os.path.join(ROOT, "hardware", "wroom123", "kicad", "th_sensor_h2w123.kicad_sch")

# ESP32-H2-WROOM-02C datasheet v1.2, table 2 "Pin Definitions": GPIO -> module pin (RXD0 = GPIO23,
# TXD0 = GPIO24, IO26/IO27 = USB D-/D+)
WROOM_GPIO_PIN = {0: 28, 1: 27, 2: 26, 3: 25, 4: 3, 5: 4, 8: 7, 9: 8, 10: 5, 11: 6, 12: 10, 13: 11, 14: 12,
                  22: 15, 23: 21, 24: 22, 25: 20, 26: 23, 27: 24}
# ESP32-H2 ADC1 channels: GPIO -> channel
ADC1 = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4}


def netlist_text(netlist=None):
    if netlist:
        return open(netlist).read()
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "n.net")
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", out, SCH],
                       check=True, capture_output=True)
        return open(out).read()


def u4_pins(text):
    pins = {}
    for ch in re.split(r'\(net \(code "\d+"\) ', text[text.index("(nets"):])[1:]:
        name = re.match(r'\(name "([^"]+)"\)', ch).group(1)
        for m in re.finditer(r'\(node \(ref "U4"\) \(pin "(\d+)"\)', ch):
            pins[int(m.group(1))] = name.lstrip("/")
    return pins


def parse_header():
    defs = {}
    for line in open(PINS_H):
        m = re.match(r"#define\s+(BOARD_\w+)\s+(.+?)\s*(?:/\*(.*)\*/)?\s*$", line)
        if m:
            defs[m.group(1)] = (m.group(2).strip(), (m.group(3) or "").strip())
    return defs


def check(defs, u4, markdown):
    errors, rows = [], []
    gpio_of = {}
    for name, (val, comment) in defs.items():
        if not name.startswith("BOARD_GPIO_"):
            continue
        gpio = int(val)
        gpio_of[name] = gpio
        pin = WROOM_GPIO_PIN.get(gpio)
        if pin is None:
            errors.append("%s = GPIO%d: not a GPIO pin of the ESP32-H2-WROOM-02C" % (name, gpio))
            continue
        mp = re.search(r"module pin (\d+)", comment)
        if not mp:
            errors.append("%s: no 'module pin N' in the comment" % name)
        elif int(mp.group(1)) != pin:
            errors.append("%s = GPIO%d is module pin %d, the comment says %s" % (name, gpio, pin, mp.group(1)))
        net = u4.get(pin, "")
        mn = re.search(r"net (\w+)", comment)
        if mn and net != mn.group(1):
            errors.append("%s: header says net %s, the schematic has %s on U4 pin %d" % (name, mn.group(1), net, pin))
        rows.append((pin, gpio, name, net or "-"))
    g = gpio_of.get("BOARD_GPIO_VBAT_SENSE")
    ch = int(defs["BOARD_VBAT_ADC_CHANNEL"][0]) if "BOARD_VBAT_ADC_CHANNEL" in defs else None
    if ADC1.get(g) != ch:
        errors.append("BOARD_VBAT_ADC_CHANNEL = %s but GPIO%s is ADC1 channel %s" % (ch, g, ADC1.get(g)))
    unused = [int(x) for x in re.findall(r"\d+", defs.get("BOARD_UNUSED_GPIO_LIST", ("", ""))[0])]
    for gpio in unused:
        pin = WROOM_GPIO_PIN.get(gpio)
        net = u4.get(pin, "")
        if pin is None:
            errors.append("unused GPIO%d is not a module GPIO pin" % gpio)
        elif net and not net.startswith("unconnected-"):
            errors.append("unused GPIO%d (pin %d) is connected to %s" % (gpio, pin, net))
        rows.append((pin, gpio, "unused (input off, pull-down)", "-"))
    used = {r[0] for r in rows}
    for gpio, pin in WROOM_GPIO_PIN.items():
        net = u4.get(pin, "")
        if pin not in used and net and not net.startswith("unconnected-"):
            errors.append("U4 pin %d (GPIO%d) carries %s but board_pins.h does not mention it" % (pin, gpio, net))
    if markdown:
        print("| Module pin | GPIO | board_pins.h | Net |")
        print("|---|---|---|---|")
        for pin, gpio, name, net in sorted(rows):
            print("| %s | GPIO%d | `%s` | %s |" % (pin, gpio, name, "- (open)" if net.startswith("unconnected-") else net))
    if errors:
        print("\n".join("MISMATCH: " + e for e in errors), file=sys.stderr)
        return 1
    print("pin map OK: %d defines, %d unused GPIOs checked against the schematic" % (len(gpio_of), len(unused)),
          file=sys.stderr)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--netlist", help="KiCad s-expression netlist exported beforehand (default: run kicad-cli)")
    a = ap.parse_args()
    return check(parse_header(), u4_pins(netlist_text(a.netlist)), a.markdown)


if __name__ == "__main__":
    sys.exit(main())
