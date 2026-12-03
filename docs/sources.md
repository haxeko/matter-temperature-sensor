# Nguồn tài liệu

Phiên bản tài liệu là bản đã đọc khi thiết kế (2026-10 … 2026-11). Chỉ còn các nguồn dùng cho bo TH-SENSOR-H2W-123; nguồn của các bo đã bỏ (MINI-1, chip rời, pin CR2450) nằm trong lịch sử git (`18446f7`). Đường dẫn của nhà sản xuất có thể đổi; tên và mã phiên bản là thứ cần đối chiếu.

## Espressif

| Tài liệu | Phiên bản | Dùng cho |
|---|---|---|
| ESP32-H2 Series Datasheet — https://www.espressif.com/sites/default/files/documentation/esp32-h2_datasheet_en.pdf | v1.3 | chân strap (GPIO8/9/25), GPIO25 không có pull nội (mục 3.3), ADC1 |
| ESP-Matter `examples/icd_app` — https://github.com/espressif/esp-matter/tree/main/examples/icd_app | esp_matter 1.6.0~1 | cấu hình ICD SIT, số đo dòng ngủ/poll của Espressif |
| Espressif KiCad libraries — https://github.com/espressif/kicad-libraries | git dd76561812ab300351234ba6e0ec1295641796f0 | chỉ cần khi làm mới bản sao thư viện (CC-BY-SA 4.0 với ngoại lệ cho thiết kế); footprint WROOM-02C của bo là footprint của dự án, vẽ theo datasheet |
| ESP32-H2-WROOM-02C Datasheet — https://espressif.com/sites/default/files/documentation/esp32-h2-wroom-02c_datasheet_en.pdf | v1.2, đọc 2026-11-06 | bảng 2 (định nghĩa chân), hình 6 (kích thước, ăng-ten 6 mm, feed bên phải), hình 7 (land pattern, pad tản nhiệt), chương 8 (sơ đồ module: VBAT–3V3 qua 0 Ω, EN không có RC, TXD0 499 Ω), chương 9 (sơ đồ ngoại vi: 10 µF + 0.1 µF ở 3V3), mã -H2S/-H4S, MSL 3, reflow |
| ESP32-H2 Hardware Design Guidelines, mục "Positioning a Module on a Base Board" — https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32h2/pcb-layout-design.html | bản "latest", đọc 2026-11-06 | ăng-ten module đặt ngoài bo, feed gần mép bo; hình "antenna feed point on the right" (vị trí ③ và ④ được đánh dấu ✓); via GND dày gần ăng-ten; ≥ 15 mm khoảng trống quanh ăng-ten trong vỏ; UART/USB xa ăng-ten |

## Texas Instruments

| Tài liệu | Phiên bản | Dùng cho |
|---|---|---|
| TPS63900 datasheet — https://www.ti.com/lit/ds/symlink/tps63900.pdf | SLVSET3D (10/2020), đọc lại 2026-11-27 | chân, bảng cấu hình RCFG (7-2, 7-3), UVLO, giới hạn dòng vào, ví dụ layout (hình 10-1), land pattern DSK; L = 2.2 µH, Isat ≥ 1 A ở mức ≤ 100 mA (chọn L1) |
| TPS3839 datasheet — https://www.ti.com/lit/ds/symlink/tps3839.pdf | SBVS193D (07/2015), đọc lại 2026-11-26 | ngưỡng K33 2.93 V, trễ 200 ms, 150 nA; so sánh K33 với G33 (3.08 V) cho câu hỏi thay thế: `docs/limitations.md` mục 4 |

## Pin, đế pin, cầu chì, nút

| Tài liệu | Phiên bản | Dùng cho |
|---|---|---|
| Panasonic Lithium Handbook (trang tải: https://energy.panasonic.com/eu/business/downloads/material) | 2025 | diode chặn ngược + điện trở bảo vệ khi cell có thể bị nạp, tổng điện tích nạp ≤ 3 % dung lượng với coin cell |
| Panasonic CR123A (CR Cylindrical-type Lithium Battery, Standard type) — https://energy.panasonic.com/dam/master/pdf/en/datasheet/lithium/CR123A_Datasheet_EN.pdf | July 2024, đọc 2026-11-10 | 3 V, 1550 mAh, dòng liên tục chuẩn 20 mA, Ø17.0 × 34.5 mm, ≈ 16 g, −40…+70 °C; đồ thị xả liên tục 20 mA–1 A (cơ sở của mô hình pin và bảng phần trăm) và xả xung 0.9 A ở +20 / −20 °C |
| Energizer 123 Product Datasheet — https://data.energizer.com/pdfs/123.pdf | form 123GL1018, đọc 2026-11-10 | IEC CR17345, 1500 mAh tới 2.0 V, tối đa 1500 mA liên tục / 3500 mA xung (lý do có F1), −40…+60 °C, có PTC bên trong |
| MYOUNG BH-123A-A1CJ002 — datasheet trên LCSC (C5290177) | bản vẽ MY-CP-0398 (2024-03-07), đọc 2026-11-11 | ví dụ đế CR123A đặt ngoài bo (không có trong BOM), thân 43.3 × 18.2 × 14.2 mm, hai chân dẹt cách 37.5 mm, −25…+85 °C; kích thước dùng để tính khung vuông 43.3 mm |
| BHFUSE BSMD1206-050-6V — trang linh kiện JLCPCB/LCSC C883122 | đọc 2026-11-11 | F1, PTC tự phục hồi 1206, giữ 0.5 A, ngắt 1 A, 6 V, 100 A, 0.15–0.7 Ω (số của trang linh kiện; chưa đọc datasheet đầy đủ của hãng) |
| Panasonic Light Touch Switches EVQP7/P3/9P7 — datasheet LCSC: https://www.lcsc.com/datasheet/lcsc_datasheet_2304140030_PANASONIC-EVQP7A01P_C79167.pdf | 01 Sep. 2013 | SW1 EVQP7A01P bấm cạnh, không chốt, 3.5 × 2.9 × 1.35 mm, 2.2 N, land pattern tham khảo (trùng footprint KiCad `SW_SPST_EVQP7A`) |

## Sensirion

| Tài liệu | Phiên bản | Dùng cho |
|---|---|---|
| SHT4x datasheet — trang sản phẩm https://sensirion.com/products/catalog/SHT40 | Version 7.3 (06/2026) | độ chính xác điển hình ±0.2 °C / ±1.8 %RH, dòng 0.4 µA trung bình / 80 nA idle, nhiệt trở (mục 5.5), lệnh heater, tham chiếu "Handling Instructions SHT" |

## Linh kiện khác (datasheet qua LCSC/nhà sản xuất)

AO3401A (Alpha & Omega, Vgs(th) −0.5/−0.9/−1.3 V), 2N7002 (JSCJ), Sunlord WPN201610U2R2MT (datasheet WPN series; footprint theo Murata DFE201612E), Epson FC-135 32.768 kHz (CL 12.5 pF), XKB TS-1187A. Samsung CL21A476MQYNNNE (C2, C21 từ Rev B; 47 µF 6.3 V X5R ±20 % 0805, LCSC C16780, Basic, theo trang JLC tra 2026-12-03; không tìm được đường cong DC bias của hãng cho mã này).

## Nguồn cung

- JLCPCB parts search (công cụ `tools/jlc_lookup.py`, endpoint của trang jlcpcb.com/parts, không phải API công bố chính thức) — ảnh chụp dữ liệu 2026-11-27 14:39 UTC trong `hardware/wroom123/production/jlc_parts_snapshot.jsonl` (lần trước 2026-11-11 02:15 UTC); module WROOM-02C không tra (người dùng tự mua).

## Công cụ đã dùng

| Công cụ | Phiên bản |
|---|---|
| ESP-IDF | v5.5.5 |
| espressif/esp_matter | 1.6.0~1 |
| espressif/button | 4.2.1 |
| KiCad (kicad-cli, pcbnew Python) | 9.0.9 |
| Python | 3.13; numpy cho router; mô hình năng lượng chỉ dùng thư viện chuẩn (matplotlib khi chạy `--plots`) |
