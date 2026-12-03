# TH-SENSOR-H2W-123 Rev B — phần cứng

Nhiệt ẩm kế Matter over Thread dùng **module ESP32-H2-WROOM-02C-H4S** (người dùng tự mua và hàn, không có trong BOM của JLC) và **một pin CR123A** (IEC CR17345, Li-MnO2 3 V, 1550 mAh). **Pin không nằm trên bo**: bo chỉ mang phần mạch, **22.0 × 39.0 mm** (28.0 mm bề ngang tính cả ăng-ten nhô khỏi mép trái), 2 lớp; pin đặt bên phải bo trong đế riêng và nối bằng hai dây hàn vào hai lỗ ở mép phải. Đường nguồn: cầu chì tự phục hồi F1 ngay sau lỗ +, P-MOSFET AO3401A chống ngược cực, TPS63900 3.3 V (giới hạn dòng vào 100 mA), giám sát áp TPS3839 → EN; SHT40 trên lưỡi tách nhiệt ở góc dưới trái; LED; cầu đo pin có công tắc; một nút USER/BOOT bấm cạnh ở mép dưới; J1 (nạp/debug) và test pad là pad trần ở mặt sau. File: `hardware/wroom123/`.

**Rev B** (2026-12-03, `docs/decisions.md` D36) thay Rev A: tụ đầu vào và tụ rail mỗi bên còn một tụ 47 µF 0805 (C2, C21; bỏ C3, C22), module xoay 90° với ăng-ten nhô khỏi mép trái, pin chuyển sang bên phải, xa ăng-ten và cảm biến. Sơ đồ nguyên lý (trừ hai tụ bỏ đi), chân module và firmware không đổi. **Mọi kết quả trên bo thật trong tài liệu này là của bo Rev A**; Rev B chưa được đặt làm. File của Rev A: lịch sử git, commit `eeb2ddb`.

## 1. Trạng thái

| Hạng mục | Trạng thái | Bằng chứng |
|---|---|---|
| Schematic: ERC | ĐÃ XÁC MINH: 0 lỗi, 0 cảnh báo | `hardware/wroom123/reports/erc_report.txt` |
| PCB: DRC + schematic parity | ĐÃ XÁC MINH: 0 vi phạm, 0 pad chưa nối, 0 lỗi parity (mọi mức) | `hardware/wroom123/reports/drc_report.txt` |
| Pin map firmware ↔ module | ĐÃ XÁC MINH | `python3 tools/check_pinmap.py` |
| Kích thước bo 22.0 × 39.0 mm, ăng-ten nhô 6.0 mm khỏi mép trái ⇒ 28.0 × 39.0 mm | ĐÃ XÁC MINH trên file board | mục 4 |
| Gerber 2 lớp, drill, BOM (25 dòng), CPL (36 linh kiện, tất cả mặt trên) | ĐÃ XÁC MINH là sinh được; **chưa gửi nhà máy** | `hardware/wroom123/production/` |
| Bo Rev B | **chưa đặt làm, chưa lắp** | `docs/decisions.md` D36 |
| Tái tạo giống từng byte (schematic, board, project) | ĐÃ XÁC MINH (chạy hai lần) | mục 10 |
| Firmware: build | ĐÃ XÁC MINH (battery, debug, prod; firmware 0.5.0) | `docs/reports/firmware_review.md` mục 6.1 |
| Firmware chạy trên bo thật | một bo **Rev A**, 2026-11-30, firmware 0.2.0/0.3.0: ghép Apple Home, nhiệt độ/độ ẩm, nút, LED, phần trăm pin đúng; **chưa đo dòng** | `docs/reports/firmware_review.md` mục 0 |
| Khả năng cấp xung của CR123A, tuổi thọ 2.3–2.6 năm | **ƯỚC TÍNH** (mô hình khớp theo đồ thị datasheet) | mục 2, `hardware/analysis/results/cr123a_summary.md` |
| Khung 46.5 × 43.3 mm khi đặt một đế pin 18.2 × 43.3 mm sát mép phải bo | **ƯỚC TÍNH** từ bản vẽ một loại đế; đế và vỏ do người dùng chọn | mục 4, mục 6 |
| Ăng-ten: đế pin cách vùng ăng-ten khoảng 22 mm (Espressif khuyên ≥ 15 mm), cách thân module 8 mm | **CHƯA KIỂM THỬ** (Rev A: pin cách module khoảng 7 mm, đầu đế ngang hàng vùng ăng-ten) | mục 5, K-04 |
| Bảng phần trăm pin của CR123A | **ƯỚC TÍNH** (đọc từ đồ thị 20 mA); từ 0.6.0 đoạn phẳng hiện 100 % | mục 7 |
| Điện (ngoài các điểm trên), dòng ngủ, tầm phủ, độ chính xác cảm biến | **CHƯA KIỂM THỬ** | mục 9, `docs/test_plan.md` |

Chưa có phép đo dòng hay RF nào. Không tuyên bố chứng nhận nào.

## 2. Vì sao CR123A — kết quả mô hình (ƯỚC TÍNH)

Các bo trước của dự án chạy bằng một pin đồng xu CR2450 (đã bỏ, mục 12). Mô hình nguồn (`hardware/analysis/power_model.py`) kết luận thiết kế đó **chưa đạt**: pin đồng xu không cấp nổi xung dòng, nên từ khoảng giữa đời pin thiết bị không khởi động lại được, và tuổi thọ chỉ 0.55–0.77 năm. `hardware/analysis/cr123a_study.py` chạy đúng các dạng tải và mô hình bộ chuyển đổi đó với một pin CR123A.

Mô hình pin: khớp theo năm điểm đọc từ đồ thị xả liên tục của datasheet Panasonic CR123A (20 °C: 20 mA 2.90 V, 100 mA 2.82 V, 300 mA 2.72 V, 500 mA 2.63 V, 1 A 2.52 V; sai số khớp 0.01 V). Không có số liệu công bố về điện trở theo mức đã dùng hay theo nhiệt độ, nên các trạng thái "late" (điện trở × 3) và "eol" (× 8) cùng hệ số nhiệt độ (−10 °C: × 2.5) là **giả định**, lấy khắt khe như của pin đồng xu.

| Trạng thái pin | CR2450 + 555 µF | CR123A, chỉ 85 µF (không có C5) |
|---|---|---|
| mới, 25 °C | mọi tải ổn | mọi tải ổn, VIN ≥ 2.94 V |
| giữa đời, 25 °C | khởi động và commissioning **RESET** | mọi tải ổn, VIN ≥ 2.88 V |
| late, 25 °C | report **RESET** | mọi tải ổn, VIN ≥ 2.62 V |
| eol, 25 °C | report **RESET** | mọi tải ổn, VIN ≥ 2.27 V |
| mới, −10 °C | khởi động và commissioning **RESET** | mọi tải ổn, VIN ≥ 2.77 V |
| late, −10 °C | — | mọi tải ổn, VIN ≥ 2.27 V |

Rail 3V3 giữ 3.30 V trong mọi trường hợp của CR123A (UVLO của TPS63900 ở 1.65 V). Thêm 470 µF không đổi kết quả, nên bo này bỏ C5. Mô hình không tính điện trở của dây nối pin và tiếp điểm đế; với dây ngắn chúng nhỏ hơn nhiều so với 0.15–0.7 Ω của F1.

Tuổi thọ ở tải danh nghĩa (63.1 µA lấy từ pin, tự xả 1 %/năm): CR2450 0.55 / 0.66 / 0.76 năm (dùng được 50 / 60 / 70 % dung lượng); **CR123A 2.32 / 2.45 / 2.59 năm** với giả định dùng được 85 / 90 / 95 % của 1550 mAh. Không phải số đo.

## 3. Module ESP32-H2-WROOM-02C-H4S

Nguồn: *ESP32-H2-WROOM-02C Datasheet* v1.2 — bảng 2 "Pin Definitions", hình 6 "Physical Dimensions", hình 7 "Recommended PCB Land Pattern", chương 8 "Module Schematics", chương 9 "Peripheral Schematics". Thư viện KiCad của Espressif không có module này, nên symbol và footprint được vẽ trong `gen_schematic.py` (`wroom02c_symbol()`, `wroom02c_footprint()`). Bảng chân ↔ GPIO ↔ net: `docs/pinmap.md`.

- **Từ sơ đồ của module (chương 8)**: VBAT nối 3V3 bên trong qua R2 = 0 Ω ("Connected to internal 3V3 power supply (Default)"), nên chân 14 nối +3V3 (C23 10 µF sát chân, C24 100 nF ở chân 1). **EN không có RC trong module** ⇒ R22 10 kΩ + C25 1 µF và giám sát áp TPS3839 ở ngoài. TXD0 đã có 499 Ω nối tiếp trong module. GPIO8/9 không có điện trở kéo trong module ⇒ R24/R23 ở ngoài. GPIO25 chỉ là chân strap nguồn JTAG khi eFuse `STRAP_JTAG_SEL` bật (mặc định tắt) — để trống.
- **Footprint** (gốc = tâm module): pad cạnh 1.5 × 0.9 mm, tâm cách mép module 0.25 mm vào trong (ló ra 0.5 mm), bước 1.5 mm; pad đáy 0.9 × 1.5 mm; pad tản nhiệt hai miếng 2.8 × 0.55 và 2.8 × 1.6 mm. Vùng ăng-ten 6 mm ở một đầu module nằm ngoài bo (Rev B: ngoài mép trái).
- **Để hàn tay**: một **lỗ mạ 0.8 mm (vành 1.4 mm) ở giữa miếng tản nhiệt 2.8 × 1.6 mm**, hở mask cả hai mặt: hàn các chân răng cưa bằng mỏ, rồi lật bo và **mớm thiếc từ mặt dưới qua lỗ** để nối EPAD. Miếng tản nhiệt không có kem hàn. GND của module vẫn có qua chân 9 và 13.
- **Mua đúng bản -H4S** (4 MB); bản -H2S (2 MB) không chứa được bảng phân vùng của firmware. Datasheet: MSL 3, reflow một lần, đỉnh 235–250 °C nếu hàn bằng khí nóng/reflow.
- Ăng-ten: điểm feed của WROOM-02C ở **phía phải** vùng ăng-ten khi ăng-ten hướng lên (hình 6). ESP32-H2 Hardware Design Guidelines đánh dấu ✓ cho vị trí góc trên phải, ăng-ten nhô khỏi mép trên (hình "antenna feed point on the right"). Rev B là đúng vị trí đó khi xoay cả bo 90° ngược chiều kim đồng hồ: module ở góc trên trái, ăng-ten nhô khỏi **mép trái**, điểm feed sát **mép trên**. Hàng via GND dọc mép trái dưới module; UART/USB (J1) ở mặt sau, xa ăng-ten.

## 4. Kích thước

- Bo **22.0 × 39.0 mm**; phần ăng-ten của module nhô 6.0 mm khỏi mép trái ⇒ 28.0 × 39.0 mm. Diện tích bo 846 mm² (Rev A: 925 mm²; bản đầu tiên: 2521 mm²).
- **Bề rộng 22.0 mm** = module nằm ngang (14.2 mm trên bo, tính cả pad cột phải) + một cột linh kiện bên phải nó (giám sát áp, LED, thạch anh, Q3) + hai lỗ dây pin ở mép phải. Khối bộ chuyển đổi bên dưới (courtyard khoảng 20 mm) vừa trong bề rộng đó nhờ C2/C21 0805 thay cho bốn tụ 1206.
- **Chiều cao 39.0 mm** là bốn hàng: module (y 0–19.6), hàng linh kiện ở các chân dưới của module (y 20–22), khối bộ chuyển đổi (y 23.5–33), hàng lưỡi cảm biến và nút bấm (y 33.5–39).
- Với đế pin 18.2 × 43.3 mm đặt sát mép phải (khe 0.3 mm): thiết bị rộng 6.0 + 22.0 + 0.3 + 18.2 = **46.5 mm**, cao **43.3 mm** (đế dài hơn bo 4.3 mm). Không còn vuông như Rev A (43.3 × 43.3 mm): lệch 3.2 mm. Với đế hoặc kẹp pin khác, con số do người dùng quyết định.
- Góc trên trái vuông (pad chân 28 của module cách mép trên 0.3 mm), ba góc còn lại bo tròn R1.5.

## 5. Bố trí (mặt trên, gốc tọa độ góc trên trái, x sang phải, y xuống)

- **Module ở góc trên trái**, xoay 90°, tâm (4.0, 9.8): thân x −6…14 mm, y 0…19.6 mm. Vùng ăng-ten (x −6…0) nằm ngoài mép trái, điểm feed sát mép trên (mục 3). Hàng 15 via GND bước 1 mm dọc mép trái (x = 0.7) dưới module.
- **Khoảng cách pin – ăng-ten**: đế pin đặt sát mép phải cách vùng ăng-ten khoảng 22 mm và cách thân module 8 mm; ăng-ten hướng ra phía ngược với pin. Espressif khuyên chừa ≥ 15 mm quanh ăng-ten: đạt. Rev A: pin cách module khoảng 7 mm, đầu đế ngang hàng vùng ăng-ten. Ảnh hưởng tới tầm phủ: **CHƯA KIỂM THỬ** (K-04).
- **Khoảng cách pin – cảm biến**: SHT40 (góc dưới trái) cách đế pin khoảng 18 mm.
- **Hàng ở các chân dưới của module** (y = 21.05, từ trái sang): C24 (chân 1, 3V3), C25 (EN), C31, R32, R31 (cầu đo pin quanh chân 4; C31 đứng cạnh C25 để chân GND của nó nối thẳng sang chân GND của C25), R24 (GPIO8), R23 (GPIO9), R35. Chân I2C (5, 6) và chân nút (8) xuống via rồi chạy ở mặt sau.
- **Cột bên phải module** (x 15–21), từ trên xuống: C26 và giám sát áp U3, R22; R25/D3 (LED); C23 (10 µF ở chân 14); thạch anh Y1 với C27/C28 ở chân 11, 12; công tắc đo pin Q3.
- **Hai lỗ hàn dây pin BT1** ở mép phải, y = 22.4 (+, pad vuông) và 24.9 (−, pad tròn), tâm cách mép 1.5 mm; cầu chì F1 ngay bên trái lỗ +.
- **Khối bộ chuyển đổi** (y 23.5–33) là khối của Rev A quay 180°: đầu vào ở bên phải, phía dây pin (R1, Q1, C2, C1), U1 ở giữa (tâm x 10.0, y 28.5) với R2–R4 phía trên và L1 phía dưới, đầu ra ở bên trái (C4, C21, R21).
- **Lưỡi SHT40** ở góc dưới trái (6.6 × 5.4 mm), cắt bằng rãnh 1 mm hình chữ L từ mép trái; cầu nối 1 × 2.6 mm ở mép dưới mang 4 dây bước 0.5 mm (từ mép vào: GND, SDA, SCL, 3V3); không via, không đổ đồng trên lưỡi (cả hai mặt). Điện trở kéo lên R26/R27 ngay sau cầu nối. SHT40 cách U1 10.5 mm, cách L1 8.3 mm và cách tâm module 27 mm (Rev A: 14.1 mm tới U1, 33 mm tới module); khi gắn tường nó nằm dưới mọi nguồn nhiệt. Tự sưởi: CHƯA KIỂM THỬ (K-08).
- **SW1** trên mép dưới, tâm cách mép phải 6.5 mm, núm nhô 0.5 mm ra ngoài mép.
- **Mặt sau** (chỉ pad trần và chữ): J1 nằm sau phần trên của module, 2 hàng × 3 pad; nhìn từ mặt sau (mép trên ở trên), hàng trên từ trái sang là RX, D−, GND, hàng dưới là TX, D+, BOOT (pad vuông = TX), tên in cạnh từng pad. Cũng nhìn từ mặt sau: TP6 (EN) bên phải, dưới J1; TP3 (VOUT) và TP4 (3V3) bên phải, giữa bo; TP5 (GND), TP1 (VBAT), TP2 (VIN) bên trái, gần mép dưới; dấu + và − cạnh hai lỗ dây pin; tên sản phẩm, cảnh báo loại pin, tên bo và ngày.
- **Gắn tường**: mặt sau áp vào tường, mép có SW1 và lưỡi SHT40 quay xuống đất; ăng-ten khi đó nằm ngang, hướng sang trái. Không xoay bo cho ăng-ten hướng lên: SHT40 sẽ nằm trên bộ chuyển đổi.
- **Hai lớp**: dây ở cả hai mặt, phần trống của mỗi mặt đổ GND (50 % mặt trên, 67 % mặt dưới). Mặt trên dưới module không có dây (chỉ các đoạn thoát chân và via), nên đồng GND ở đó gần như liền; dưới module ở mặt sau có J1 và các đường EN, nút bấm, I2C. So với bo 4 lớp, đường hồi dòng của bộ chuyển đổi và module dài hơn. Dòng vào bị giới hạn 100 mA nên rủi ro được đánh giá là thấp, nhưng chưa đo (K-04, K-06).

## 6. Nối pin và cầu chì

**BT1** là hai lỗ mạ, khoan 1.0 mm, pad 2.0 mm, cách nhau 2.54 mm, sát mép phải: pad **vuông = +**, pad tròn = −, có dấu + / − ở cả hai mặt. Hàn được dây có lõi tới khoảng 0.8 mm, hoặc một hàng chân 2 × 1 bước 2.54 mm. Footprint do `gen_schematic.py` vẽ (`battery_wire_pads()`); BT1 không có trong BOM và CPL.

- **Vỏ in 3D** `hardware/enclosure/` (2026-12-02, chưa in thử) được vẽ cho **bo Rev A** (pin đứng bên phải trong ổ tròn, ăng-ten hướng lên): **không lắp được bo Rev B**, vì kích thước bo, vị trí lỗ dây, nút, lưỡi cảm biến và hướng ăng-ten đều khác. Cần vẽ lại cho Rev B.
- **Đế pin do người dùng chọn và tự lắp**; không có đế nào trong BOM. Một loại đã đọc bản vẽ là MYOUNG BH-123A-A1CJ002 (LCSC C5290177, bản vẽ MY-CP-0398: thân 43.3 × 18.2 × 14.2 mm, hai chân dẹt 0.8 × 0.3 mm cách nhau 37.5 mm, tiếp điểm thép không gỉ mạ nickel, −25…+85 °C): hàn dây vào hai chân của nó. Kích thước ở mục 4 lấy theo loại này. Chưa có đế thật nào được so với bản vẽ.
- Dây ngắn, đi từ hai đầu đế pin bên phải thẳng vào hai lỗ ở mép phải; vùng ăng-ten ở mép đối diện. Bo không có chỗ kẹp dây: phải cố định dây trong vỏ.
- Lắp ngược cực (đấu dây ngược hoặc đặt pin ngược): Q1 chặn, mạch không hỏng nhưng không chạy. Phải đo cực ở hai lỗ trước khi lắp pin lần đầu (K-01).
- Chỉ dùng pin CR123A 3 V sơ cấp; không dùng pin sạc 16340/RCR123A (3.7–4.2 V), không sạc.

**F1** (1206, giữ 0.5 A, ngắt 1 A, 6 V, chịu tới 100 A, 0.15–0.7 Ω theo trang JLC): một CR123A cấp được 1.5 A liên tục và 3.5 A xung (datasheet Energizer 123), đủ làm nóng đường mạch khi có chập; pin đồng xu thì không. F1 đứng ngay sau lỗ +, trước cả cầu đo pin, nên nó bảo vệ mọi thứ trên bo nhưng **không bảo vệ đoạn dây từ pin tới bo**. Sụt áp ở giới hạn 100 mA của bộ chuyển đổi: ≤ 0.07 V. Datasheet Energizer ghi pin của họ có PTC bên trong; datasheet Panasonic không nói, nên thiết kế không dựa vào điều đó.

## 7. Firmware

Firmware chỉ còn cho bo này (`firmware/`, README). Các tham số theo pin CR123A là mặc định trong `firmware/main/Kconfig.projbuild`:

| | Giá trị |
|---|---|
| Bảng điện áp → phần trăm | đọc từ đồ thị xả 20 mA của Panasonic CR123A; từ firmware 0.6.0: ≥ 2900 mV = 100 %, 2870 mV 81 %, 2820 64 %, 2750 47 %, 2650 28 %, 2500 14 %, 2250 3 %, 2000 0 % (`battery_model.c`) |
| Power Source: BatIECDesignation / BatCapacity | CR17345 / 1550 mAh |
| Ngưỡng Warning / Critical | 20 % (khoảng 2560 mV) / 8 % |
| Ngưỡng Critical theo điện áp | 2500 mV |
| Điện áp tối thiểu để bật radio | 2200 mV |
| Power guard | chỉ ngủ khi pin < 2200 mV lúc khởi động (từ firmware 0.5.1; 0.3.0–0.5.0: thêm quy tắc 5 lần reset sớm / 120 s) |
| Nhận pin mới (phần trăm được tăng lại) | ≥ 2950 mV và cao hơn lần lưu trước ≥ 50 mV |

Power guard nới cho CR123A vì mô hình không thấy reset nào do nguồn với pin này; trên bo thật đầu tiên (2026-11-30), guard chỉ phản ứng với việc tháo lắp pin và cắm rút mạch nạp khi lắp ráp, cho máy ngủ sâu (LED nháy chậm 3 lần) và làm mất kết nối HomeKit. Ngày 2026-12-02, sau khi đã lắp đủ 4 tụ 100 µF (C2, C3, C21, C22) trên bo Rev A, tháo lắp pin vẫn làm máy ngủ: firmware 0.5.1 bỏ hẳn quy tắc reset sớm, chỉ giữ quy tắc pin < 2.2 V. Giới hạn +8 dBm của công suất phát đến từ giới hạn dòng vào 100 mA của TPS63900.

**Phần trăm pin chỉ mang tính chỉ báo**: điện áp gần như phẳng (khoảng 2.92 V từ vài phần trăm tới quá nửa dung lượng), nên vài mV sai số ADC làm con số lệch hàng chục phần trăm trên đoạn phẳng; nó chỉ có ý nghĩa ở một phần ba cuối. Firmware 0.5.x vẫn dùng nguyên đồ thị và trên bo thật số tụt từ 100 % xuống 90 % chỉ sau một đêm (2026-12-02). Từ 0.6.0, mọi số đo từ 2900 mV trở lên là 100 %; dưới đó phần còn lại của đồ thị (36 % dung lượng thật) được co giãn thành 100…0 %. Nghĩa là số hiện 100 % rất lâu rồi mới giảm, và khi đã giảm thì phần trăm hiển thị cao hơn phần trăm thật (khoảng ba lần). Pin lạnh đọc thấp hơn. Để con số hiển thị không nhảy lên xuống, firmware chỉ cho nó giảm, cần nhiều lần đo xác nhận (nhiều hơn khi lạnh) và gửi theo bậc 10 % (`docs/architecture.md` mục 4.2).

## 8. Sản xuất và lắp ráp

- PCB: **2 lớp**, FR-4 1.6 mm, đồng 1 oz, quy trình tiêu chuẩn (lỗ via 0.3 mm), via phủ mask, HASL không chì hoặc ENIG; rãnh lưỡi cảm biến 1 mm phay (không V-cut). Không cần kiểm soát trở kháng: bo không có đường RF.
- **Lắp một mặt**, toàn linh kiện dán: 36 linh kiện trong CPL, tất cả ở mặt trên. Linh kiện Extended: F1, L1, R3, R4, SW1, U1, U3, U5. Tồn kho thấp lúc tra 2026-12-03: U3 245 cái (2026-11-27: 385; 2026-11-11: 733).
- **C2, C21 = Samsung CL21A476MQYNNNE** (47 µF 6.3 V X5R 0805, LCSC C16780, Basic) từ Rev B, thay bốn tụ 100 µF 1206 (C15008) của Rev A; C3, C22 bỏ. Điện dung hiệu dụng ở 3–3.3 V ước tính 17–21 µF mỗi tụ (chưa tra được đường cong DC bias của Samsung cho mã này; D36).
- **L1 = Sunlord WPN201610U2R2MT** (LCSC C71386, từ 2026-11-27, theo yêu cầu người dùng: rẻ hơn, không sửa PCB). Datasheet Sunlord WPN series: 2.2 µH ±20 %, DCR 0.120 Ω max / 0.100 Ω typ, Isat 1.80 / 2.10 A, Irms 1.90 / 2.20 A (cột Max. / Typ.), 2.0 × 1.6 × 1.0 mm, đầu tiếp xúc 0.6 mm. Pad khuyến nghị 0.7 × 1.7 mm, khe 0.7 mm; footprint (pad 0.8 × 1.8 mm, khe 0.8 mm, theo Murata DFE201612E) phủ trọn đầu tiếp xúc, nên footprint giữ tên `L_Murata_DFE201612E`. TPS63900 (SLVSET3D) yêu cầu L = 2.2 µH và Isat ≥ 1 A ở các mức giới hạn dòng ≤ 100 mA. Mối hàn với pad lớn hơn khuyến nghị một chút: xem trong bản xem trước của JLC và khi kiểm bo. Rev B tính lại với giới hạn 100 mA: dòng đỉnh ≤ 0.51 A so với Isat 1.8 A; giữ nguyên L1 (D36).
- **U4 tự mua và hàn tay** (mục 3): đặt module sao cho vùng ăng-ten nằm ngoài mép trái và các pad răng cưa trùng pad bo (pad bo ló ra 0.5 mm để chạm mỏ), hàn một chân góc, chỉnh, hàn hết các chân; rồi mớm thiếc qua lỗ 0.8 mm ở mặt dưới cho EPAD. Thứ tự: linh kiện của JLC → module.
- **U5 (SHT40)**: không hàn pad giữa (footprint không có pad giữa theo datasheet SHT4x); chân 1 ở góc dưới phải, cạnh dấu tam giác; không rửa bằng cồn sau khi đã hàn; reflow đỉnh 260 °C, sửa tay tối đa 350 °C trong 5 s (Sensirion Handling Instructions).
- **Pin và đế pin tự lắp** (mục 6).
- Kiểm `orientation_check.md` trong bản xem trước của JLC (LED, U1, U3, U5, Q1, Q3) và SW1 (núm quay ra mép dưới).
- Không có nút RST: reset bằng cách chập TP6 (EN, mặt sau) xuống GND; nạp qua USB-Serial/JTAG hoặc UART0 trên 6 pad J1 ở mặt sau (hàn dây hoặc kim pogo).
- Không bao giờ cấp nguồn bench hay nguồn 3V3 của mạch nạp khi pin đang nối vào bo.

## 9. Kiểm thử bổ sung (ngoài `docs/test_plan.md`)

Tất cả **CHƯA KIỂM THỬ** (trừ những gì mục 1 ghi đã thấy trên bo thật).

| ID | Kiểm tra | Tiêu chí / ghi chú |
|---|---|---|
| K-01 | Đấu dây pin: trước khi lắp pin, đo thông mạch từ tiếp điểm + của đế tới pad vuông của BT1 và từ tiếp điểm − tới pad tròn; lắp pin, đo TP VBAT (mặt sau) | đúng cực; VBAT xấp xỉ điện áp pin. Làm **trước lần cấp điện đầu tiên** |
| K-02 | F1: đo sụt áp TP VBAT so với lỗ + khi tải 100 mA; với nguồn bench 3 V (không dùng pin) nối tải 1.5 Ω vào VBAT | sụt ≤ 0.07 V; F1 ngắt trong vài giây, tự phục hồi khi bỏ tải |
| K-03 | Khởi động và commissioning với pin đã dùng nhiều (xả trước bằng tải 20 mA tới còn ~20 %) và ở 0 °C | không reset (mô hình dự đoán ổn); ghi VIN thấp nhất |
| K-04 | Tầm phủ: RSSI/LQI ở 5 m và 10 m, ba trường hợp: đế pin sát mép phải (như khung 46.5 × 43.3 mm), pin cách bo ≥ 10 mm, không pin (nguồn bench vào TP VBAT) | ghi số; nếu pin sát bo làm kém rõ rệt thì dời đế pin ra xa |
| K-05 | Phần trăm pin: ghi BatVoltage và BatPercentRemaining theo thời gian trong một lần xả tăng tốc | so với bảng ở `battery_model.c`; chỉnh bảng, ngưỡng Warning/Critical và ngưỡng nhận pin mới (`APP_BAT_NEW_CELL_MV`); kiểm số gửi đi không tăng lại sau reset hay khi lạnh |
| K-06 | Dòng trung bình 24 h và dòng ngủ | như T-30…T-34; không có rò của C5 |
| K-07 | Gắn tường: bấm SW1 từ dưới lên; T-11 (độ chính xác SHT40) ở tư thế này | thao tác nút đúng; lệch như T-11 |
| K-08 | Tự sưởi: T-12 trên bo này (SHT40 cách U1 10.5 mm, cách L1 8.3 mm) | chênh < 0.2 °C |
| K-09 | Mối hàn module: thông mạch mọi chân dùng tới (đầu đo trên pad bo ló ra), không chập giữa hai chân kề; EPAD: 0 Ω giữa lỗ mặt dưới và chân 9/13 sau khi hàn | không hở, không chập |
| K-10 | USB-Serial/JTAG và UART0 qua 6 pad J1 (dây hàn hoặc pogo) | `idf.py flash monitor` chạy như T-10 |
| K-11 | SW1 bấm cạnh: nhấn ngắn / 3 lần / giữ 10 s như README; vào download bằng USER + chập TP6 | mọi thao tác đúng |
| K-12 | Tụ 47 µF (Rev B), máy đã ghép: tháo pin lắp lại; bấm 3 lần rồi ghép thêm một ứng dụng; đã tháo pin, cấp 2.5 V từ nguồn bench vào TP VBAT và chạy 10 phút | không reset, không mất kết nối; nếu đo được, rail ≥ 3.1 V khi phát |

## 10. Tái tạo file

```sh
python3 hardware/scripts/gen_schematic.py     # schematic, footprint lỗ hàn dây, kiểm parity
python3 hardware/scripts/gen_pcb_wroom123.py  # đặt, đi dây F.Cu + B.Cu, đổ GND hai mặt, silkscreen
python3 hardware/scripts/gen_project.py       # .kicad_pro
python3 hardware/scripts/gen_reports.py       # ERC, DRC + parity, PDF/SVG/3D
python3 hardware/scripts/gen_production.py    # Gerber 2 lớp, drill, BOM, CPL
python3 tools/check_pinmap.py
python3 hardware/analysis/cr123a_study.py                        # bảng mô hình ở mục 2 (~1 phút)
```

`TH_VARIANT` không cần đặt (chỉ còn bo này). Schematic, board và project sinh lại **giống từng byte** (kiểm lần cuối 2026-12-03, Rev B); chỉ dấu thời gian trong Gerber/drill/báo cáo/PDF/ZIP và ảnh render thay đổi. Tồn kho JLC tra lại toàn bộ BOM lúc 2026-12-03 16:05 UTC (`hardware/wroom123/production/jlc_parts_snapshot.jsonl`, 25 mã).

Số liệu board: 96 via 0.6 / 0.3 mm (65 via GND, trong đó 39 via khâu GND); F.Cu khoảng 206 mm dây, B.Cu khoảng 177 mm; 40 footprint ở mặt trên, 7 ở mặt sau (J1, TP1–TP6); 18 ký hiệu linh kiện mặt trên không đủ chỗ trên silkscreen, chỉ có trên lớp Fab. Đồng GND phủ 50 % mặt trên (64 % vùng dưới module, 46 % vùng bộ chuyển đổi) và 67 % mặt dưới (66 % dưới module, 66 % dưới bộ chuyển đổi). Các mảng GND nối với nhau qua via; sau khi đổ đồng, script kiểm rằng mọi phần GND (mảng đồng, via, pad, dây) là một khối liền (`gnd_components`, `routing_log.txt`) và tự loại các túi đồng chỉ nối bằng cổ hẹp (`remove_fill_slivers`).

Ba đường dài ở mặt sau được vạch tay trong `gen_pcb_wroom123.py` theo một sơ đồ không cắt nhau: SDA và SCL từ module xuống điện trở kéo lên cạnh lưỡi cảm biến (dọc x = 12.4 / 11.8), và đường nút bấm từ chân 8 tới pad BOOT của J1. Phần còn lại do bộ đi dây của dự án làm. EN (từ R22 ở góc trên phải tới chân 2 ở góc dưới trái) được đi sau các đường của J1, để không chiếm khe giữa hai hàng pad J1 rồi bắt D+ và TX đi vòng quanh giám sát áp.

## 11. Nguồn

- Panasonic, *CR123A — CR Cylindrical-type Lithium Battery (Standard type)* (July 2024): https://energy.panasonic.com/dam/master/pdf/en/datasheet/lithium/CR123A_Datasheet_EN.pdf — 3 V, 1550 mAh, dòng liên tục chuẩn 20 mA, Ø17.0 × 34.5 mm, ≈ 16 g, −40…+70 °C; đồ thị xả liên tục 20 mA–1 A và xả xung 0.9 A ở +20 / −20 °C (đọc 2026-11-10).
- Energizer, *Energizer 123 Product Datasheet* (form 123GL1018): https://data.energizer.com/pdfs/123.pdf — IEC CR17345, 1500 mAh tới 2.0 V, tối đa 1500 mA liên tục / 3500 mA xung, −40…+60 °C, có PTC bên trong (đọc 2026-11-10).
- MYOUNG, bản vẽ MY-CP-0398 (BH-123A-A1CJ002), datasheet LCSC C5290177 (đọc 2026-11-11): chỉ dùng làm ví dụ đế pin đặt ngoài bo và để tính khung vuông.
- JLCPCB parts search cho C883122 (BHFUSE BSMD1206-050-6V): ảnh chụp 2026-11-11 02:15 UTC; toàn bộ BOM tra lại 2026-11-27 14:39 UTC.
- Sunlord, *Wire Wound SMD Power Inductors – WPN Series* (datasheet LCSC C71386, đọc 2026-11-27): bảng kích thước và land pattern, bảng WPN201610U (L1).
- Texas Instruments, *TPS63900* SLVSET3D (10/2020, đọc lại 2026-11-27): Recommended Operating Conditions (L, Isat), bảng 8-2 cuộn cảm khuyến nghị, bảng 7-2 và các mức R2D (dung sai ±3 % của điện trở cấu hình).
- Espressif, *ESP32-H2-WROOM-02C Datasheet* v1.2: https://espressif.com/sites/default/files/documentation/esp32-h2-wroom-02c_datasheet_en.pdf — bảng 2 (định nghĩa chân), hình 6 (kích thước, ăng-ten 6 mm, feed bên phải), hình 7 (land pattern, pad tản nhiệt), chương 8 (sơ đồ module), chương 9 (sơ đồ ngoại vi); MSL 3.
- Espressif, *ESP32-H2 Hardware Design Guidelines*, mục "General Principles of PCB Layout for Modules (Positioning a Module on a Base Board)": ăng-ten nhô khỏi mép, feed sát mép, nhiều via GND gần ăng-ten, khoảng trống ≥ 15 mm, UART/USB xa ăng-ten.

## 12. Lịch sử

Hai yêu cầu của người dùng, cùng ngày 2026-11-11:

1. "Làm mục 1 và 3, chiều ngang board là 34,5cm bố trí như hình vẽ. Màu đen là cr123a xanh lá là pcb đỏ là esp h2 wroom hồng là cảm sht40, tổng thế thiết bị là vuông" (hình vẽ: pin đứng cạnh bo, module ở trên, SHT40 ở cạnh dưới). Bản đầu tiên (commit `d85e807`) hiểu thành một bo liền 53.3 × 47.3 mm có đế pin hàn trên bo.
2. Trên hình bố trí của bản đó, người dùng khoanh phần mạch (không gồm pin) và viết: "Chỉ bố trí pcb khu vực này, thu gọn mạch nhỏ nhất có thể giữ nguyên vị trí sht40 và nút bấm như hình vẽ." Bản thu nhỏ (commit `bec633c`) vẫn 4 lớp.
3. Sau khi được giải thích rằng hai lớp trong của bản thu nhỏ chỉ là mặt GND, không có dây: "làm lại mạch 2 lớp". Bố trí linh kiện giữ nguyên; bo thành **2 lớp**, via 0.6 / 0.3 mm theo quy trình 2 lớp tiêu chuẩn (mục 5, 10).
4. Ngày 2026-12-03, sau phần tính toán tụ 47 µF: "Tính toán lại cuộn cảm và thiết kế pcm mới theo đề xuất trên nhưng sắp xếp lại linh kiện để pin đặt bên phải xa cảm biến và ăng ten". Trong các cách bố trí được đưa ra, người dùng chọn "Xoay module, ăng-ten trái (Khuyên dùng)" ⇒ **Rev B** (mục 4, 5; `docs/decisions.md` D36).

Tài liệu này mô tả Rev B (yêu cầu 4, giữ cách hiểu của yêu cầu 2 và 3); nó **thay thế** bản đầu tiên và Rev A.

Cách hiểu yêu cầu thứ hai (đã báo người dùng, chưa được xác nhận lại):

- Bo chỉ là phần mạch ⇒ pin và đế pin nằm ngoài bo, nối bằng dây.
- "Nhỏ nhất có thể" ⇒ bo thu từ 34.5 mm xuống 24.8 mm bề rộng (Rev B: 22.0 mm, mục 4). Để làm được, pad nạp J1 và các test pad chuyển sang **mặt sau** (pad trần, không có linh kiện).
- SHT40 và nút bấm vẫn ở mép dưới, SHT40 bên trái nút như hình vẽ. Nút cách mép phải 7.4 mm đúng như hình (Rev B: 6.5 mm); SHT40 nằm ở góc dưới trái (cách nút 14 mm thay vì 10 mm trên hình) vì lưỡi tách nhiệt chỉ gọn khi ở góc.
- Rev A là ảnh gương của hình vẽ tay ban đầu (pin bên trái, module ở góc trên phải). Rev B đưa pin về bên phải như hình vẽ; module ở góc trên trái, ăng-ten nhô sang trái (mục 5).

Bo này bắt đầu là một biến thể của TH-SENSOR-H2W (cùng module, pin CR2450 ở mặt dưới bo). Ngày 2026-11-30 người dùng yêu cầu "Bỏ mọi biến thể khác. Chỉ giữ lại bản pin cr123a trên repo": các bo TH-SENSOR-H2 Rev B (ESP32-H2-MINI-1, CR2450), TH-SENSOR-H2C (chip rời, ăng-ten in) và TH-SENSOR-H2W (WROOM-02C, CR2450) cùng file sản xuất, báo cáo và tài liệu riêng của chúng đã bị xoá khỏi repo (vẫn còn trong lịch sử git, commit `18446f7` trở về trước); `docs/decisions.md` D28.
