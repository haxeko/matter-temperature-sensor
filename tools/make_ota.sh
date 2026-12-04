#!/bin/sh
# Build a Matter OTA image (.ota) from a firmware build directory.
#   tools/make_ota.sh firmware/build_battery out.ota
# VID/PID from the build's sdkconfig, version string/number from the app
# (PROJECT_VER / PROJECT_VER_NUMBER in firmware/CMakeLists.txt). The image's
# version number must be higher than the one running on the device.
set -e
B=$1; OUT=$2
[ -f "$B/th_sensor.bin" ] && [ -n "$OUT" ] || { echo "usage: $0 <build dir> <out.ota>"; exit 1; }
HERE=$(cd "$(dirname "$0")/.." && pwd)
TOOL=$HERE/firmware/managed_components/espressif__esp_matter/connectedhomeip/connectedhomeip/src/app/ota_image_tool.py
VID=$(sed -n 's/^CONFIG_DEVICE_VENDOR_ID=//p' "$B/sdkconfig")
PID=$(sed -n 's/^CONFIG_DEVICE_PRODUCT_ID=//p' "$B/sdkconfig")
VS=$(sed -n 's/^set(PROJECT_VER "\(.*\)")/\1/p' "$HERE/firmware/CMakeLists.txt")
VN=$(sed -n 's/^set(PROJECT_VER_NUMBER \([0-9]*\))/\1/p' "$HERE/firmware/CMakeLists.txt")
grep -q "$VS" "$B/th_sensor.bin" || { echo "build in $B is not version $VS"; exit 1; }
python3 "$TOOL" create -v "$VID" -p "$PID" -vn "$VN" -vs "$VS" -da sha256 "$B/th_sensor.bin" "$OUT"
python3 "$TOOL" show "$OUT"
