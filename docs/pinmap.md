# Pin map — ESP32-H2-WROOM-02C-H4S trên TH-SENSOR-H2W-123

Nguồn sự thật duy nhất cho firmware: `firmware/components/board/include/board_pins.h`. Phía phần cứng: `hardware/scripts/design.py` → schematic KiCad (`hardware/wroom123/kicad/th_sensor_h2w123.kicad_sch`). Hai phía được kiểm chéo bằng:

```
python3 tools/check_pinmap.py                      # xuất netlist bằng kicad-cli; thoát mã 1 nếu lệch
python3 tools/check_pinmap.py --netlist board.net  # dùng netlist đã xuất sẵn
python3 tools/check_pinmap.py --markdown           # in lại bảng dưới đây
```

Công cụ kiểm: số GPIO trong `board_pins.h` nằm đúng chân module ghi trong chú thích (`module pin N`), chân đó mang đúng net ghi trong chú thích, kênh ADC đúng, các GPIO không dùng không nối gì, và không có chân GPIO nào nối mà header không nhắc. Lần chạy cuối (2026-12-03, Rev C, netlist xuất từ schematic bằng kicad-cli): `pin map OK: 13 defines, 6 unused GPIOs checked against the schematic` (**ĐÃ XÁC MINH**).

Ánh xạ chân module → GPIO lấy từ *ESP32-H2-WROOM-02C Datasheet* v1.2, bảng 2 "Pin Definitions" (RXD0 = GPIO23, TXD0 = GPIO24, IO26/IO27 = USB D−/D+); kênh ADC từ ESP32-H2 datasheet.

## GPIO

| Module pin | GPIO | board_pins.h | Net |
|---|---|---|---|
| 3 | GPIO4 | `unused (input off, pull-down)` | - |
| 4 | GPIO5 | `BOARD_GPIO_VBAT_SENSE` | VBAT_SENSE |
| 5 | GPIO10 | `BOARD_GPIO_I2C_SDA` | I2C_SDA |
| 6 | GPIO11 | `BOARD_GPIO_I2C_SCL` | I2C_SCL |
| 7 | GPIO8 | `BOARD_GPIO_STRAP8` | STRAP_GPIO8 |
| 8 | GPIO9 | `BOARD_GPIO_USER_BUTTON` | BTN_USER |
| 10 | GPIO12 | `BOARD_GPIO_VBAT_MEAS_EN` | VBAT_MEAS_EN |
| 11 | GPIO13 | `BOARD_GPIO_XTAL32K_P` | XTAL_32K_P |
| 12 | GPIO14 | `BOARD_GPIO_XTAL32K_N` | XTAL_32K_N |
| 15 | GPIO22 | `BOARD_GPIO_LED` | LED |
| 20 | GPIO25 | `unused (input off, pull-down)` | - |
| 21 | GPIO23 | `BOARD_GPIO_UART0_RX` | U0RXD |
| 22 | GPIO24 | `BOARD_GPIO_UART0_TX` | U0TXD |
| 23 | GPIO26 | `BOARD_GPIO_USB_DM` | - (open) |
| 24 | GPIO27 | `BOARD_GPIO_USB_DP` | - (open) |
| 25 | GPIO3 | `unused (input off, pull-down)` | - |
| 26 | GPIO2 | `unused (input off, pull-down)` | - |
| 27 | GPIO1 | `unused (input off, pull-down)` | - |
| 28 | GPIO0 | `unused (input off, pull-down)` | - |

## Nguồn, EN và GND

| Chân module | Tên | Net | Ghi chú |
|---|---|---|---|
| 1 | 3V3 | +3V3 | C24 100 nF sát chân |
| 14 | VBAT (tên chân của module) | +3V3 | nối 3V3 bên trong module qua 0 Ω; nối thêm ở ngoài, C23 10 µF sát chân; không liên quan tới net VBAT của pin |
| 2 | EN | EN | R22 10 kΩ từ TPS3839 (nRST), C25 1 µF, test pad TP4 (không có nút RST) |
| 9, 13, 29 (EPAD) | GND | GND | EPAD hàn qua lỗ 0.8 mm từ mặt sau (`docs/hardware.md` mục 3) |
| 16–19 | NC | — | không nối |

## Ghi chú

- **GPIO8, GPIO9, GPIO25 là chân strap** (ESP32-H2 datasheet mục "Boot Configurations"). GPIO9 = nút USER/BOOT (R23 10 kΩ kéo lên): thấp khi reset (với GPIO8 cao) ⇒ chế độ download (Joint Download Boot: USB-Serial/JTAG và UART0). GPIO8 kéo lên bằng R24 10 kΩ. GPIO25 không có điện trở kéo nội và chỉ có tác dụng strap khi eFuse `EFUSE_STRAP_JTAG_SEL_ENABLE` được đốt (mặc định không) — để hở, firmware tắt bộ đệm vào.
- Chân không dùng (GPIO0, 1, 2, 3, 4, 25): firmware cấu hình tắt input, bật pull-down (GPIO25 không có pull nội, chỉ tắt input).
- I2C: SDA GPIO10, SCL GPIO11, 100 kHz, kéo lên 10 kΩ (R26/R27) ngay sau cầu nối sang lưỡi cảm biến; SHT40 địa chỉ 0x44.
- GPIO9 là chân LP IO của ESP32-H2 (GPIO7…14), nên đánh thức được chip cả từ light sleep (khi đã tắt nguồn ngoại vi) lẫn deep sleep (ext1).
- USB D−/D+ (GPIO26/27): **để hở trên Rev C** (người dùng không cần pad USB; Rev A/B đưa ra J1). `board_pins.h` vẫn ghi hai chân này vì firmware dùng chung; bản `battery` vẫn để console mặc định ở USB-Serial/JTAG, nên trên Rev C cần bản `uartlog` để có log. UART0 TX/RX (GPIO24/23) tới J1 chân 1/2; TXD0 đã có 499 Ω nối tiếp trong module.

## J1 (debug/nạp, không lắp; 1 × 5 pad trần ở mặt sau, bước 2.54 mm)

| Chân | Tín hiệu |
|---|---|
| 1 (pad vuông) | TX = U0TXD (GPIO24) |
| 2 | RX = U0RXD (GPIO23) |
| 3 | GND |
| 4 | 3V3 = rail +3V3 (sau R21) |
| 5 | BOOT = BTN_USER (GPIO9) |

Rev C: một cột sau module, nhìn từ mặt trước từ mép trên xuống TX, RX, GND, 3V3, BOOT (thứ tự người dùng yêu cầu "boot 3.3v gnd rx tx", đọc từ dưới lên); tên in cạnh từng pad ở mặt sau. (Rev B: 2 × 3 pad TX RX D+ D− BOOT GND; Rev A: ba hàng.)

**Pad 3V3** nối thẳng rail +3V3: mạch USB-TTL 3.3 V cấp nguồn cho bo qua đây **chỉ khi đã tháo pin**. Khi đó rail đẩy ngược qua R21 vào đầu ra của TPS63900 đang tắt (ƯỚC TÍNH không hại, CHƯA KIỂM THỬ: `docs/hardware.md` K-10). Khi bo chạy bằng pin, chỉ nối TX, RX, GND (và BOOT nếu cần), để hở 3V3.
