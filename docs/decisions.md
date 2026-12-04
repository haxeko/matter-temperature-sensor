# Các quyết định thiết kế

Mỗi mục: quyết định, lý do, phương án đã cân nhắc, trạng thái bằng chứng. **Từ 2026-11-30 repo chỉ còn bo TH-SENSOR-H2W-123 (một CR123A, D24–D28).** D1–D23 thuộc các bo trước (Rev A/B với ESP32-H2-MINI-1 và pin đồng xu, H2C, H2W) và được giữ làm hồ sơ vì nhiều quyết định của bo hiện tại kế thừa từ đó (mạch nguồn TPS63900 + TPS3839 + P-MOSFET, SHT40 trên lưỡi tách nhiệt, firmware ICD SIT, power guard). Các file mà những mục đó nhắc tới (`hardware/production/`, `hardware/chip/`, `hardware/wroom/`, `docs/chip_variant.md`, `docs/wroom_variant.md`, `docs/cr123a_variant.md`) không còn trong repo; xem lịch sử git, commit `18446f7` trở về trước. Tài liệu hiện tại của bo: `docs/hardware.md`.

## D1. Module ESP32-H2-MINI-1-H4S

- **Quyết định**: dùng module có anten PCB, flash 4 MB (H4S), không thiết kế chip-down.
- **Lý do**: phần RF, thạch anh 32 MHz, flash đã được Espressif thiết kế sẵn; 4 MB đủ cho hai slot app 1.875 MB (A/B) nếu sau này bật OTA. Firmware hiện chiếm 1.60 MB (battery) / 1.66 MB (debug), còn trống 18 % slot (ĐÃ XÁC MINH bằng `idf.py size`).
- **Rủi ro**: JLC tồn kho 0 ngày 2026-10-29 và lại 0 khi tra lại ngày 2026-10-30 (`hardware/production/manufacturing_blockers.md`). Order code đã kiểm: ESP32-H2-MINI-1-H4S, LCSC C47967030.

## D2. Kiến trúc nguồn Rev A: một TPS63900 cho mỗi cell (topology C) — đã thay bằng D20

Hồ sơ của Rev A (2 × CR2032). Các phương án được mô phỏng cùng tải, cùng tụ (ƯỚC TÍNH, nửa sau của `hardware/analysis/results/power_model_summary.md`):

| Mã | Mô tả | Ưu điểm | Nhược điểm chính (theo mô hình) |
|---|---|---|---|
| A2 | 2 Schottky nối tiếp mỗi cell (RB521S30 + B5819W) → VBAT_OR → 1 TPS63900 3.3 V | đúng nguyên văn "VBAT_OR", hai rào cản | sụt áp diode 0.38 V: ngay cả pin mới, 25 °C, cũng reset khi khởi động và commissioning |
| A1 | 1 Schottky/cell → 1 TPS63900 | sụt áp nhỏ hơn A2 | một rào cản; dòng ngược 1.4 µA khi lệch cell; pin giữa đời reset khi khởi động |
| B | 1 TPS63900 3.3 V/cell, Schottky ở đầu vào | mỗi cell một bộ chuyển đổi | Schottky ở đầu vào ăn vào khoảng UVLO; pin giữa đời reset khi khởi động |
| B0 | như B nhưng P-MOSFET thay Schottky | ít sụt áp | chỉ một rào cản chống sạc ngược |
| **C** | **1 TPS63900 3.4 V/cell, P-MOSFET ở vào, B5819W ở ra** | **không sụt áp ở đầu vào (cell xuống tới UVLO 1.65 V); hai rào cản; dòng ngược 0 µA** | **vẫn CHƯA ĐẠT khi pin giữa đời commission, pin cuối đời, lạnh, thiếu cell** |
| C50 | như C, giới hạn 50 mA | sụt áp cell nhỏ hơn | một cell không đủ cho report; không cải thiện trường hợp nào |

- **Quyết định Rev A**: C. Đây vẫn là "song song có cách ly ngược từng cell": mỗi cell chỉ cấp vào bộ chuyển đổi của riêng nó; hai đầu ra OR qua Schottky.
- Hai rào cản chống sạc cell: (1) TPS63900 không có đường dẫn từ VOUT về VIN khi VOUT cao hơn điểm đặt (4 khóa, không đóng cắt), (2) Schottky ra. Hành vi (1) suy ra từ cấu trúc trong datasheet, **CHƯA KIỂM THỬ**; test T-05 đo trực tiếp.
- Rev B giữ phần đầu vào của C (P-MOSFET, một TPS63900, giới hạn 100 mA) cho một cell và bỏ Schottky đầu ra (D20).

## D3. Điện áp ra: Rev B 3.3 V (SEL = GND), Rev A 3.4 V

- **Rev B**: không còn Schottky đầu ra nên rail lấy trực tiếp VO(1) = 3.3 V: SEL nối GND, RCFG3 = 16.2 kΩ (bảng 7-3 SLVSET3D). RCFG1 = 0 Ω, RCFG2 = 10.5 kΩ giữ nguyên để đặt giới hạn dòng vào 100 mA (bảng 7-2; VO(2) = 3.4 V của hàng này không được chọn). Ba điện trở và giá trị không đổi so với Rev A, chỉ đổi chân SEL. Điện trở 1 %/100 ppm đúng yêu cầu ±1 %, ±200 ppm của TI.
- Rev A: rail sau Schottky = 3.4 V − Vf ⇒ 3.07–3.33 V theo dòng (ƯỚC TÍNH), SEL nối VIN để chọn VO(2) = 3.4 V.

## D4. P-MOSFET AO3401A chống ngược cực

Schottky ở đầu vào làm mất 0.2–0.3 V ngay tại chỗ cell yếu nhất; P-MOSFET (G nối GND, D phía cell) dẫn với điện trở vài chục mΩ khi Vgs ≈ −VBAT. AO3401A: Vgs(th) −0.5/−0.9/−1.3 V (min/typ/max, datasheet) — với cell xuống ~1.7 V MOSFET vẫn mở nhưng điện trở tăng; ở vùng đó bộ chuyển đổi đã gần UVLO 1.65 V. Mức sụt thực tế **CHƯA KIỂM THỬ** (T-04).

## D5. Giới hạn dòng vào 100 mA

Cần để cell tự cấp được xung TX (50 mA ở 3.3 V ⇒ ~60 mA vào ở 2.9 V với hiệu suất 0.9). Giới hạn 50 mA (C50) bị loại theo mô hình (D2); với một cell lý do này càng chặt hơn.

## D6. Supervisor TPS3839K33 → EN

Ngưỡng 2.93 V, trễ 200 ms, 150 nA. Giữ ESP32-H2 trong reset khi rail không đủ, tránh chạy dở dang (ghi flash dở) khi pin yếu. Đẩy-kéo nên nối EN qua R22 10 kΩ để nút RST và J1 vẫn kéo được EN. Dùng thêm brown-out detector bên trong chip ở mức mặc định của ESP-IDF.

## D7. Power guard trong NVS

Reset bởi EN xóa RAM RTC (không giữ được bộ đếm qua `RTC_NOINIT_ATTR`), vì vậy số lần khởi động không ổn định và điện áp cell lần cuối được lưu trong NVS. Có ngủ sâu backoff để không lặp vô hạn. Logic thuần C có unit test (ĐÃ XÁC MINH trên host). Quy tắc được viết lại ngày 2026-11-11: D23.

## D8. Đo điện áp cell bằng cầu chia có công tắc

Cầu chia luôn bật (470k + 470k) tiêu thụ ~3.2 µA — bằng 5 % ngân sách 64 µA. 2N7002 phía thấp, gate kéo xuống 1M, chỉ bật 30 ms mỗi 6 giờ. Tụ 22 nF tại chân ADC giữ điện tích cho mạch lấy mẫu. ADC1_CH4 (GPIO5), suy hao 6 dB, hiệu chuẩn curve fitting. Rev A có hai cầu (thêm ADC1_CH3, GPIO4); Rev B bỏ cầu thứ hai, GPIO4 thành chân không dùng.

## D9. SHT40-AD1B, không dùng heater khi đo thường

- Địa chỉ 0x44, lệnh đo độ chính xác cao, CRC-8 kiểm từng word (driver `components/sht40`, có test).
- Heater chỉ có qua lệnh bảo trì `heater <mW> <ms>`; sau xung nhiệt, firmware không công bố số đo trong 120 s (`APP_HEATER_HOLDOFF_S`).
- Cảm biến đặt trên lưỡi tách nhiệt ở góc trên-phải, xa bộ chuyển đổi và module; không đổ đồng trên lưỡi. Lý do: datasheet SHT4x v7.3 mục 5.5 cho nhiệt trở R_θJA ~250–360 K/W, nên nhiệt dẫn qua đồng từ phần còn lại của bo đi thẳng vào số đo nhiệt độ. Hiệu quả của lưỡi tách **CHƯA KIỂM THỬ** (T-12).

## D10. Thạch anh 32.768 kHz

RTC dùng thạch anh ngoài để đồng hồ ngủ chính xác (SED Thread thức dậy đúng lịch poll, ít phải mở cửa sổ nhận rộng). Tụ tải 18 pF tính cho CL 12.5 pF với giả định ~3 pF ký sinh: **phải chỉnh ở bring-up** (T-09).

## D11. ICD SIT, slow poll 15 s

SIT không đòi controller hỗ trợ LIT/check-in. 15 s là mức tối đa cho phép của SIT; so với 5 s của ví dụ, dòng lấy từ cell giảm từ 104 µA xuống 63 µA (Rev B, ƯỚC TÍNH). Đổi lại độ trễ lệnh từ controller tới thiết bị lên tới 15 s (cảm biến chỉ đọc nên chấp nhận được).

## D12. BLE +3 dBm khi commissioning

Mặc định +9 dBm (~55 mA) quá gần khả năng cấp dòng của đường nguồn coin-cell. Commissioning thường làm cạnh điện thoại. BLE chỉ dùng để commission rồi được giải phóng.

## D13. Vị trí module theo hướng dẫn anten của Espressif ⇒ đổi chân GPIO

ESP32-H2 Hardware Design Guidelines (mục "Positioning a Module on a Base Board", hình "Keepout Zone ... Antenna feed point on the left"): module ở góc, mép module ≤ 2 mm từ mép bo, ≤ 1 mm từ mép trên, khoét bo ≥ 15 mm cạnh vùng anten 5.4 mm. Rev A: 2.0 mm / 0.5 mm / rãnh 15.2 × 6.0 mm.

Hệ quả: dải 2 mm bên trái module chỉ đủ cho 3V3 và EN, nên ba tín hiệu chuyển từ cạnh trái xuống cạnh dưới module:

| Tín hiệu | Trước | Rev A |
|---|---|---|
| VBAT_MEAS_EN | GPIO0 (pad 9) | GPIO12 (pad 16) |
| VBAT1_SENSE (Rev B: VBAT_SENSE) | GPIO1 / ADC1_CH0 (pad 10) | GPIO5 / ADC1_CH4 (pad 19) |
| LED | GPIO12 (pad 16) | GPIO22 (pad 24) |

Đã cập nhật đồng thời schematic (`design.py`), `board_pins.h`, `battery.c`; `tools/check_pinmap.py` kiểm hai phía khớp nhau (ĐÃ XÁC MINH).

## D14. J1 nằm ngang 1×6, không có EN, không có chân nguồn

J1 nằm dưới rãnh anten, thứ tự chân theo thứ tự chân module: TX, RX, D+, D−, BOOT, GND. EN không có trên J1: nạp firmware qua USB-Serial/JTAG tự reset được, hoặc dùng nút RST + BOOT; EN có test pad riêng TP6 (in "EN") để đo thời điểm reset. Rev A còn chân 3V3_DBG nối vào rail qua cầu hàn JP1; Rev B bỏ cả hai cho gọn bo: bo chạy bằng pin, hoặc bằng nguồn bench vào TP1 (VBAT) sau khi tháo pin — đường nguồn bench khi đó đi qua đúng P-MOSFET và bộ chuyển đổi như khi dùng pin.

Cập nhật 2026-11-05 (vẫn Rev B, bo chưa sản xuất): theo yêu cầu của người dùng, bỏ hai điện trở 22 Ω nối tiếp trên USB D+/D− (R28/R29); D+/D− đi thẳng từ module tới J1 (8–11 mm, không via). Cổng USB chỉ dùng để nạp firmware và console khi bring-up, J1 không lắp sẵn. Firmware không đổi (chỉ chú thích trong `board_pins.h`). Bo còn 41 linh kiện lắp, BOM 28 dòng. Cùng lúc đã xét bỏ một trong hai tụ rail C21/C22: mô hình cho thấy commissioning bằng pin mới ở 10 °C chuyển từ ổn (sát ngưỡng) sang reset, nên người dùng chọn giữ cả hai tụ.

## D15. Không có OTA (Rev A và Rev B)

Bảng phân vùng có hai slot A/B (giống `icd_app`), nhưng OTA Requestor tắt vì chưa được kiểm với một OTA Provider thật. Không tuyên bố hỗ trợ OTA.

## D16. Linh kiện JLC

Ưu tiên Basic. Các linh kiện Extended là bắt buộc về chức năng: TPS63900, TPS3839K33, SHT40, DFE201612E, ESP32-H2-MINI-1, holder BS-24-B4AA016, tụ điện phân 470 µF, và hai giá trị RCFG 10.5 kΩ / 16.2 kΩ (bảng cấu hình TI không có giá trị thay thế trong thư viện Basic).

## D17. PCB 2 lớp, đi dây bằng script

- KiCad 9 không chạy được FreeRouting trong môi trường này (không được tải/thực thi phần mềm bên ngoài), nên dùng router lưới tự viết (`router.py`): A* trên lưới 0.1 mm, bản đồ chiếm chỗ đã nới theo clearance, phạt rẽ, via, kiểm khoảng cách lỗ khoan. Khối nguồn và lưỡi cảm biến đi dây tay trong script.
- Kết quả có vài đoạn chéo dài và 18 ký hiệu linh kiện chỉ nằm trên lớp Fab (17 không đủ chỗ trên silkscreen, BT1 do chọn) — xem `docs/limitations.md`.
- Bộ đặt chữ silkscreen tránh pad, courtyard và nét in của linh kiện khác; cung tròn được xét theo đường cong (không theo hình chữ nhật bao). Nhãn bắt buộc (cảnh báo pin, tên bo/revision, tên net của test pad, R1/R21, RST, USER/BOOT, SHT40) phải đặt được, nếu không script dừng với lỗi.

## D18. Điểm đo và link đo dòng

R1 (dòng cell), R21 (dòng tải sau bộ chuyển đổi) là 0R 0805: tháo ra, hàn hai dây tới ampe kế/đầu đo dòng. TP1–TP6 là pad 1.5 mm cho que đo/pogo; silkscreen ghi tên net (VBAT, VIN, VOUT, 3V3, GND, EN) thay cho số TP, vì người đo cần tên tín hiệu; số TP vẫn có trên bản vẽ lắp ráp. Net ra của bộ chuyển đổi đổi tên từ 3V3_PWR (Rev A: điểm OR) thành VOUT, vì Rev B không có OR và nhãn ngắn mới vừa chỗ trên bo nhỏ.

## D19. Data model Matter

Hai endpoint riêng (Temperature Sensor, Humidity Sensor) thay vì gộp, vì đó là cách các hệ sinh thái hiện hiển thị hai giá trị. Power Source ở endpoint 0, `EndpointList` trỏ tới 0/1/2.

## D20. Rev B: một CR2450, bo 41.5 × 57.5 mm

- **Yêu cầu**: người dùng yêu cầu chỉ dùng một pin để bo gọn hơn. Mô hình cho một CR2032 trong cùng mạch (`docs/power_budget.md` mục 4.4): khởi động và commissioning bị reset ngay cả với pin mới ở 25 °C. Kết quả đó được trình cho người dùng, người dùng chọn **1 × CR2450** (cùng hóa học Li-MnO2, 620 mAh, Ø24.5 × 5.0 mm). Thiết kế không tự đổi sang loại pin khác.
- **Đường nguồn (kiến trúc S)**: CR2450 → R1 0R → AO3401A → một TPS63900 3.3 V → VOUT → R21 0R → +3V3. Bỏ Schottky đầu ra vì không còn gì để OR (trên bo không có nguồn nào khác); bỏ luôn sụt áp diode. Theo mô hình, dòng lấy từ cell ở kịch bản danh nghĩa 63 µA (Rev A: 65 µA cho cặp cell).
- **Holder**: MYOUNG BS-24-B4AA016 (LCSC C964809, SMT, tiếp điểm mạ vàng, có ở JLC); footprint dự án vẽ theo bản vẽ MY-CP-0138. Holder 27 × 16 mm đặt dọc mép dưới; cell Ø24.5 mm nhô ra hai cạnh dài của thân, nên F.Cu dưới vòng tròn cell và thân holder bị cấm đồng.
- **Tụ đệm**: thêm một tụ điện phân 470 µF 6.3 V Ø6.3 × 7.7 mm (KNSCHA RVT, LCSC C2901342; cao bằng holder) vào nút VIN, ngoài 10 µF + 2 × 100 µF MLCC. Mô hình: report sống tới trạng thái giữa đời ở 25 °C và tới −10 °C với pin mới; thêm tụ thứ hai sẽ kéo report tới trạng thái late nhưng tốn ~65 mm² bo — Rev B ưu tiên kích thước. Dòng rò tụ điện phân chưa có số liệu ở 3 V (T-39).
- **Hệ quả đã biết (CHƯA ĐẠT, ƯỚC TÍNH)**: từ khoảng một nửa dung lượng, hoặc khi ≤ 0 °C, khởi động và commissioning bị reset ⇒ phải commission bằng pin mới ở nhiệt độ phòng; một lần reset sau giữa đời có thể làm thiết bị ngừng hoạt động tới khi thay pin. Rev A (hai CR2032) còn khởi động lại được ở giữa đời, 25 °C.
- **Bo**: 72 × 58 mm → 41.5 × 57.5 mm (−43 % diện tích). J1 1×6 không có chân nguồn (D14), TP1–TP6 (D18), cầu đo pin còn một (D8), khối nguồn xoay 180°.
- **Firmware**: một kênh ADC (GPIO5/ADC1_CH4), `BAT_CELL_COUNT` = 1, Power Source báo 1 × CR2450 (620 mAh). Logic pin vẫn viết theo mảng `BAT_CELL_COUNT` nên chỉ đổi hằng số; unit test pin được viết lại cho một cell (số đo dưới ngưỡng "có pin" khi đang chạy = lỗi mạch đo ⇒ Critical).

## D21. Biến thể chip rời TH-SENSOR-H2C Rev A (2026-11-06)

- **Yêu cầu**: người dùng yêu cầu một bản dùng chip ESP32-H2 rời thay cho module. Người dùng chọn: ăng-ten in trên PCB, PCB 4 lớp, linh kiện phối hợp RF cỡ 0201, và làm tiếp dù không có VNA. Rev B giữ nguyên.
- **Một nguồn sự thật cho hai bo**: `design.py` chọn biến thể bằng `TH_VARIANT` (`module` mặc định, `chip`); chỉ phần radio và J1 khác. Script schematic/project/báo cáo/sản xuất dùng chung; layout bản chip ở `gen_pcb_chip.py` (dùng lại helper, khối nguồn và lưỡi cảm biến của `gen_pcb.py`). Đầu ra Rev B được kiểm lại là không đổi từng byte.
- **Chip**: ESP32-H2FH4S (4 MB flash trong vỏ, đúng dung lượng của module -H4S) — tồn kho JLC 0; mã ESP32-H2FH4 có hàng nhưng là mã đặt hàng cũ hơn, chưa đối chiếu revision nên không thay.
- **Firmware dùng chung**: mọi GPIO giữ chức năng; `check_pinmap.py --variant chip` kiểm cùng `board_pins.h` với chân QFN.
- **Ăng-ten**: IFA của TI (SWRU120D/DN007) vì có kích thước công bố đầy đủ và cỡ (25.7 × 7.5 mm) vừa chiều rộng bo; vẽ **đối xứng gương** để đầu hở nằm ở mép bo, đoạn ngắn mạch phía chip. Không chép ăng-ten của module Espressif (không có bản vẽ công bố). Vùng ăng-ten trống đồng trên cả 4 lớp; mép mặt đất có hàng via GND.
- **Hướng chip**: xoay 270° để chân ANT ở góc gần ăng-ten và các chân phía ăng-ten chỉ là nguồn + chân bỏ trống + VBAT_SENSE; thạch anh, USB, UART quay ra xa ăng-ten.
- **RF**: đường 0.35 mm trên L1 tham chiếu L2 (≈ 50 Ω theo công thức), không via, góc 135°; mạng CLCCL 0201 xếp zigzag với giá trị khởi đầu giữa khoảng HDG; stub 15 mil / 100 Ω trên pad GND của tụ đầu tiên với L2 bị khoét như HDG yêu cầu; vị trí phía ăng-ten (R41 0 Ω, L5 không lắp) đồng thời là mạng pi TI khuyên.
- **Stack-up**: JLC04161H-7628 vì prepreg 0.21 mm cho đường 50 Ω rộng 0.35 mm (dễ làm hơn 0.17 mm của bản 3313) và stub 100 Ω qua L3 rộng 0.5 mm. L3 là GND + một đảo +3V3 dưới chip nối các nhóm tụ (HDG: nguồn đi ở lớp 3, giữ GND dưới RF và thạch anh).
- **J1**: 2 × 3 (gọn hơn 1 × 6), đặt dưới chip, xa ăng-ten nhất có thể ngoài vùng holder; thứ tự chân giữ như Rev B.
- **Router**: thêm cho bản chip — coi vùng đồng đã đổ của một net là đã nối (đảo +3V3 ở L3), cấm via trong pad SMD, kích thước via theo net; mặc định giữ hành vi cũ nên Rev B không đổi.
- **Lệch so với HDG (ghi nhận, không sửa)**: nguồn < 350 mA (như Rev B); C46 không đứng riêng ở chân 20 (pad C47 nhận chân 18–20); L3 cách chân 4–6 mm; đường nguồn 0.4 mm thay vì 0.5 mm, lỗ via nguồn nhỏ hơn bề rộng đường; không chừa R/C nối tiếp trên USB; tụ ADC 22 nF thay vì 0.1 µF; ăng-ten chưa mô phỏng/đo. Chi tiết: `docs/chip_variant.md` mục 4.

## D22. Biến thể WROOM-02C TH-SENSOR-H2W Rev A (2026-11-06)

- **Yêu cầu**: "thiết kế bản sử dụng module wroom, kích thước nhỏ nhất có thể, kích thước vuông tính cả phần ăng ten nhô ra của module"; "dùng module wroom h2-02c, nhưng cái này tôi sẽ tự mua và hàn". Rev B và H2C giữ nguyên.
- **Giả định đã báo người dùng** (có thể đổi): giữ 1 × CR2450 và holder BS-24-B4AA016, giữ mọi mạch của Rev B, PCB 4 lớp, ăng-ten 6 mm nhô khỏi mép trên, module không có trong BOM JLC.
- **Kích thước**: bề rộng bị chặn dưới bởi land pattern của holder (37.0 mm) + 2 × 0.3 mm đồng–mép = 37.6 mm; holder lật xuống mặt dưới để chồng lên module theo hình chiếu; bo cao 37.6 − 6.0 = 31.6 mm để khung vuông 37.6 × 37.6 mm tính cả ăng-ten. Không bỏ hay thay linh kiện nào để bo nhỏ hơn.
- **Vị trí module**: góc trên phải, vùng ăng-ten ngoài bo — vị trí ③ trong hình "antenna feed point on the right" của HDG (đánh dấu ✓), vì feed của ăng-ten WROOM-02C ở bên phải. Hàng via GND dày dọc mép trên dưới module.
- **Vùng dưới pin ở mặt dưới**: không đường mạch, không đổ đồng; **cho phép via phủ mask** (Rev B cấm cả via dưới pin vì holder ở mặt trên và bo còn chỗ). Lý do: bản vẽ MY-CP-0138 cho thấy pin nằm trên đáy nhựa của holder, không chạm bo; cấm via ở vùng Ø25.7 mm giữa bo thì không đi được dây cho mặt trên trong kích thước này. Rủi ro còn lại ghi ở `docs/limitations.md` mục 11 và kiểm thử W-03.
- **Footprint để hàn tay**: theo land pattern hình 7 của datasheet, thêm một lỗ mạ 0.8 mm ở giữa pad tản nhiệt (mớm thiếc từ mặt dưới), không phủ kem hàn trên pad tản nhiệt. Symbol và footprint vẽ trong `gen_schematic.py` vì không thư viện nào có module này.
- **Mạch quanh module**: chân 14 (VBAT) nối +3V3 (trong module đã nối qua 0 Ω); giữ R22/C25 vì module không có RC trên EN; không thêm 499 Ω cho TXD0 (đã có trong module); C23 đặt ở chân 14, C24 ở chân 1.
- **Router**: thêm tham số lớp (`layers`) để đi dây trên F.Cu + In2.Cu, B.Cu chỉ có pad holder và đổ GND; mặc định không đổi nên Rev B và H2C sinh lại giống từng byte (đã kiểm).
- **Test pad** ở mặt trên như Rev B (đã thử đặt ở mặt dưới, nhưng chỗ trống ở mặt dưới chỉ còn sau module và làm tắc lớp In2); ký hiệu linh kiện không đủ chỗ trên silkscreen chỉ có trên lớp Fab.
- **Sửa ngày 2026-11-07 theo yêu cầu người dùng**: bỏ SW2 (RST) — reset bằng TP6 (EN) xuống GND hoặc reset tự động của USB-Serial/JTAG; SW1 thay bằng nút **bấm cạnh** Panasonic EVQP7A01P ở chính giữa mép trái (loại không chốt, nên không có lỗ xuyên vào pad + của holder ở mặt dưới; Alps SKRTLAE010 có chốt, ở giữa cạnh thì lỗ chốt rơi vào pad + nên không dùng); J1 thành 6 pad dán Ø1.6 mm theo lưới 2 × 3 bước 2.54 mm. Test pad vốn là pad dán. Người dùng giữ hình dạng bo cũ (không lấp vùng cạnh ăng-ten: hướng dẫn của Espressif yêu cầu khoét ≥ 15 mm cạnh vùng ăng-ten).
- **Sửa ngày 2026-11-08 theo yêu cầu người dùng** (giảm chiều cao; người dùng chọn cách 1 trong ba cách được đưa ra): **C5 đổi sang tụ tantal MnO2** Kyocera AVX TAJD477K006RNJ (470 µF 6.3 V ±10 %, vỏ D cao tối đa 3.1 mm, LCSC C7229) và ở lại mặt trên, nên mặt trên không cao hơn module (cả cụm ≈ 12.3 mm thay vì ≈ 16.8 mm, ước tính từ kích thước danh định). Chọn MnO2 chứ không phải tantal polymer vì loại polymer ghi giới hạn rò lớn hơn nhiều; giới hạn rò của TAJ (28 µA ở 6.3 V) cùng cỡ tụ nhôm cũ, rò thực ở ~3 V vẫn phải đo (T-39). Không chuyển tụ nhôm xuống mặt dưới: chỗ trống ở mặt dưới chỉ còn ở góc trên trái (phải dời lưỡi cảm biến) hoặc cạnh lưỡi, sát vùng ăng-ten. Ngày trên bo đổi thành 2026-11-08 để phân biệt với các bản Gerber trước (vẫn Rev A: chưa bản nào được đặt). Rev B và H2C không đổi.
- **Hướng lắp, cùng ngày 2026-11-08**: người dùng muốn cảm biến "hướng xuống" để ít bụi. SHT40 và C29 được đưa xuống mặt dưới của lưỡi một lần, rồi về lại mặt trên khi người dùng nói rõ: cảm biến cùng mặt với các linh kiện khác, cảm biến và nút đều ở phía dưới khi gắn tường. Chọn giữ nguyên bố trí và **gắn tường với cạnh có SW1 quay xuống đất**: SW1 bấm từ dưới lên, lưỡi SHT40 là góc thấp nhất và nằm dưới module (nhiệt bốc lên không qua cảm biến). Đổi lại, ăng-ten module nằm ngang (chưa kiểm thử, W-01). Cách không dùng: giữ ăng-ten ở trên và dời lưỡi cảm biến cùng SW1 xuống cạnh dưới hiện tại — phải sắp xếp lại gần hết nửa dưới bo (khối chuyển đổi, J1, test pad), lưỡi gần bộ chuyển đổi và pin hơn, chưa chắc giữ được 37.6 × 37.6 mm.

## D23. Sửa firmware sau bản đánh giá (2026-11-11)

Người dùng chọn sửa bốn lỗi trong bản đánh giá mã nguồn ("mục 1": các lỗi số 2, 6, 7, 8). Các lỗi khác trong bản đánh giá **chưa sửa** (`docs/limitations.md` mục 13). Tất cả chỉ được kiểm bằng unit test trên host và bằng build; trên phần cứng: CHƯA KIỂM THỬ (T-16…T-16e).

- **Power guard "chết giả" (lỗi 2).** Trước đây mọi lần khởi động chưa kịp "ổn định" đều bị đếm, và chỉ một lần tháo lắp pin, nhấn reset hay nạp firmware cũng đủ đưa thiết bị vào ngủ sâu tới 4 giờ mà không có dấu hiệu gì; còn điều kiện xóa bộ đếm (điện áp tăng 150 mV) lại đúng cả với pin cũ vừa được nghỉ. Quy tắc mới (`guard_policy.c`): lần reset sớm đầu tiên được bỏ qua (`APP_GUARD_FREE_BOOTS` = 2); pin mới được nhận ra khi số đo vừa ≥ `APP_GUARD_FRESH_CELL_MV` (3000 mV) vừa cao hơn lần trước ≥ `APP_GUARD_NEW_CELL_RISE_MV` (50 mV); reset từ USB/JTAG tính như restart phần mềm; số đo dưới `APP_BAT_CELL_PRESENT_MV` là lỗi mạch đo, không phải "pin yếu"; LED nháy 3 lần trước khi ngủ sâu. Ký hiệu Kconfig `APP_GUARD_RECOVERY_MV` đổi tên thành `APP_GUARD_NEW_CELL_RISE_MV` vì ý nghĩa đã khác (một `sdkconfig` cũ sẽ không mang giá trị 150 sang).
- **Không ghép lại được sau khi gỡ fabric cuối cùng (lỗi 6).** Sau commissioning, SDK giải phóng bộ nhớ BLE và không khởi tạo lại được trong cùng một lần chạy. Khi người dùng nhấn 3 lần mà không còn fabric và BLE đã giải phóng, firmware báo LED rồi **khởi động lại**; sau khi khởi động, cửa sổ BLE tự mở (`CONFIG_CHIP_ENABLE_PAIRING_AUTOSTART=y`). Không chọn cách giữ BLE trong bộ nhớ vì tốn RAM suốt đời thiết bị cho một tình huống hiếm.
- **Đo pin trùng xung phát (lỗi 7).** Mỗi lần đo lấy hai mẫu cách nhau `APP_BAT_CONFIRM_DELAY_MS` (1.5 s) và giữ mẫu cao hơn; số đo đầu tiên được công bố là số đo lúc khởi động (trước khi bật radio); bỏ lần đo ngay khi commissioning xong (lúc radio bận nhất).
- **Factory reset không có tác dụng khi Matter chưa chạy (lỗi 8).** `esp_matter::factory_reset()` chỉ xếp việc vào vòng lặp sự kiện của CHIP. Nếu Matter chưa khởi động, hoặc thiết bị không tự khởi động lại trong 15 s, firmware tự xóa phân vùng `nvs` rồi restart. `fctry` và `esp_secure_cert` không bị đụng tới.

## D24. Biến thể CR123A TH-SENSOR-H2W-123 Rev A (2026-11-11)

**Bản bố trí đầu tiên mô tả ở đây (bo liền 53.3 × 47.3 mm, đế pin trên bo; commit `d85e807`) đã được thay bằng bản ở D25 theo yêu cầu thứ hai của người dùng cùng ngày.** Các gạch đầu dòng về bỏ C5, thêm F1, firmware dùng chung và chữ ở mặt sau vẫn đúng với bản hiện tại; các gạch đầu dòng về kích thước 34.5 mm, bo liền và đế pin trên bo chỉ còn là lịch sử.

- **Yêu cầu**: "Làm mục 1 và 3, chiều ngang board là 34,5cm bố trí như hình vẽ. Màu đen là cr123a xanh lá là pcb đỏ là esp h2 wroom hồng là cảm sht40, tổng thế thiết bị là vuông" ("mục 3" = thiết kế một biến thể dùng CR123A, sau bản so sánh CR2450 với CR123A). Đổi loại pin là quyết định của người dùng; Rev B, H2C và H2W giữ nguyên CR2450.
- **Cách hiểu đã báo người dùng kèm hình bố trí đúng tỉ lệ, chưa được xác nhận lại**: (1) "34,5cm" là 34.5 mm và là bề rộng phần mạch — đế pin dài 43.3 mm nên cạnh thiết bị không thể là 34.5 mm; cả thiết bị vuông 53.3 mm tính cả 6 mm ăng-ten nhô ra. (2) Bo một tấm liền, đế pin hàn lên bo (hình vẽ có thể hiểu là pin nằm ngoài bo). (3) Pin ở bên **trái**, tức ảnh gương của hình vẽ, để module đứng ở vị trí ③ của HDG và cách pin 16 mm. Nếu người dùng muốn khác, cả ba điểm đều đổi được bằng cách sửa `gen_pcb_wroom123.py` và sinh lại.
- **Đế pin**: MYOUNG BH-123A-A1CJ002 (LCSC C5290177), xuyên lỗ, có chốt định vị. Chọn vì có ở JLC, có bản vẽ đầy đủ, và cùng hãng với đế CR2450 đang dùng. Footprint vẽ từ bản vẽ, chưa so với đế thật (K-01).
- **Bỏ C5**: theo mô hình, CR123A tự cấp được mọi xung dòng tới hết đời pin với 85 µF tụ gốm có sẵn; 470 µF không đổi kết quả nào (`hardware/analysis/results/cr123a_summary.md`). ƯỚC TÍNH; nếu K-03 cho kết quả khác thì không còn chỗ đặt sẵn cho C5 trên bo này.
- **Thêm F1** (PTC tự phục hồi 0.5 A giữ / 1 A ngắt) ngay sau cực +: CR123A cấp được hàng ampe khi chập mạch, khác với pin đồng xu. Đây là linh kiện mới so với mọi biến thể trước.
- **Firmware dùng chung**, chọn loại pin bằng Kconfig (`APP_CELL_TYPE`) và lớp `sdkconfig.defaults.cr123a`, thay vì tách nhánh mã: bảng phần trăm, chuỗi IEC/dung lượng của cụm Power Source và các ngưỡng mặc định phụ thuộc loại pin; pin map không đổi.
- **Chữ ở mặt sau** ("Matter temperature Sensor / Villa Nest / Made in Vietnam") được mang sang từ H2W; người dùng mới chỉ yêu cầu dòng chữ đó cho H2W. Ghi chú về nhãn hiệu Matter ở `docs/limitations.md` mục 11 áp dụng nguyên.
- **Script riêng** `gen_pcb_wroom123.py` (bản sao có chỉnh sửa của `gen_pcb_wroom.py`) thay vì thêm nhánh vào script H2W, để bo H2W sinh lại giống từng byte (đã kiểm: `git status` không thấy thay đổi ở `hardware/kicad`, `hardware/chip/kicad`, `hardware/wroom/kicad`).

## D25. H2W-123: bo chỉ còn phần mạch, thu nhỏ hết mức, pin ngoài bo (2026-11-11)

- **Yêu cầu**: người dùng khoanh phần mạch (không gồm pin) trên hình bố trí của bản D24 và viết "Chỉ bố trí pcb khu vực này, thu gọn mạch nhỏ nhất có thể giữ nguyên vị trí sht40 và nút bấm như hình vẽ." Điểm (2) trong cách hiểu ở D24 (bo liền, đế pin trên bo) như vậy là sai.
- **Cách hiểu, chưa được xác nhận lại**: (1) pin và đế pin nằm ngoài bo, nối bằng dây; (2) "nhỏ nhất có thể" cho phép thu bề rộng xuống dưới 34.5 mm; (3) "giữ nguyên vị trí" là giữ cả hai ở mép dưới, SHT40 bên trái nút; nút giữ đúng 7.4 mm tới mép phải, còn SHT40 dời tới góc dưới trái vì lưỡi tách nhiệt ở góc chỉ cần rãnh chữ L.
- **Kích thước 24.8 × 37.3 mm**: bề rộng do hàng bộ chuyển đổi (23.1 mm courtyard), chiều cao do bốn hàng linh kiện. Hai số này cũng cho khung vuông 43.3 mm khi đặt cạnh một đế 18.2 × 43.3 mm ("tổng thể thiết bị là vuông" trong yêu cầu đầu). Có thể hẹp thêm khoảng 1 mm nếu xếp lại hàng bộ chuyển đổi; không làm vì khi đó khung không còn vuông và phải vạch lại khối nguồn đã kiểm.
- **Nối pin bằng hai lỗ hàn dây (BT1)** thay vì chọn một đế hay kẹp cụ thể: cách giữ pin thuộc về vỏ, chưa có thiết kế vỏ. Bước 2.54 mm để cũng lắp được hàng chân. BT1 không vào BOM.
- **Đánh đổi đã biết**: pin sát bo chỉ cách module khoảng 7 mm (bản D24: 16 mm; Espressif khuyên ≥ 15 mm). Người dùng yêu cầu kích thước nhỏ nhất; rủi ro tầm phủ ghi ở `docs/limitations.md` mục 12 và phép thử K-04.
- **J1 và test pad chuyển sang mặt sau** (pad trần): ở mặt trên chúng chiếm khoảng 75 mm², tức 8 % bo. Hệ quả: phải lật bo để nạp và đo; khi đã gắn tường thì không tới được.
- **Đi dây trên F.Cu + B.Cu**, In1 và In2 là mặt GND (H2W dùng In2 để đi dây vì mặt dưới có đế pin); bỏ hai lớp trong ở D26. Ba đường dài ở mặt sau (SCL, SDA, nút bấm tới J1) vạch tay, vì bộ đi dây tự động xếp thứ tự nào cũng bao kín một net.
- **Cầu đo pin đặt lại** quanh tụ C31 ở chân 4 (nút trở kháng cao dài 3 mm thay vì chạy vòng), R22 dời sang cạnh U3; I2C và nút bấm rời module qua via dưới module.
- Tên biến thể, thư mục, lớp firmware và nhãn Rev A giữ nguyên (chưa có bo nào được làm theo bản D24).

## D26. H2W-123: 2 lớp (2026-11-11)

- **Yêu cầu**: người dùng hỏi mạch có cần 4 lớp không; được trả lời là không bắt buộc (hai lớp trong chỉ là GND, bản thử bỏ hai lớp trong cho DRC 0 và 0 pad chưa nối), rồi yêu cầu "làm lại mạch 2 lớp". Người dùng không chọn giữa "chuyển thẳng" và "chuyển rồi tối ưu GND"; bản này chuyển và sửa những chỗ GND mà DRC chỉ ra, không vạch lại đường dây.
- **Giữ nguyên** vị trí linh kiện, ba đường vạch tay ở mặt sau, thứ tự đi dây.
- **Via 0.6 / 0.3 mm** theo luật 2 lớp tiêu chuẩn đã dùng cho Rev B (`gen_project.py`: lỗ tối thiểu 0.3 mm, pad 0.6 mm), thay cho 0.45 / 0.2 mm của quy trình nhiều lớp. Hệ quả: via thoát chân trái của module dời vào trong 0.25 mm (lỗ via cách pad của chân 0.25 mm), via GND ở cầu nối lưỡi cảm biến dời lên 0.35 mm (giữ 0.3 mm tới mép bo); bộ đi dây tự tìm lại đường, không net nào hở.
- **Túi đồng GND**: với hai lớp, đồng đổ chui vào hai khe giữa các đường dây và chỉ nối với phần còn lại bằng cổ rộng 0.07–0.1 mm (DRC connection_width). Script tìm các mảng như vậy sau khi đổ đồng và đặt một vùng cấm đổ đồng nhỏ lên mỗi mảng (`remove_fill_slivers`), nên bo sinh lại vẫn sạch nếu đường dây thay đổi.
- **Không đổi**: firmware, BOM, CPL (chỉ file Gerber và luật thiết kế thay đổi).
- **Đánh đổi**: mặt GND kém liền hơn (số đo ở `docs/hardware.md` mục 10), được đánh giá là chấp nhận được vì không có đường RF trên bo và dòng nhỏ; chưa đo.

## D27. H2W-123: L1 là Sunlord WPN201610U2R2MT (2026-11-27)

- **Yêu cầu**: người dùng hỏi các cuộn cảm rẻ hơn (252012, 201610, WPN252010S2R2MT) rồi chọn "cập nhật [loại] dùng được không cần sửa PCB".
- **Chọn** Sunlord WPN201610U2R2MT (C71386): cùng cỡ 2016 nên nằm trên footprint hiện tại; DCR (0.12 Ω max) gần bằng Murata DFE201612E (116 mΩ); Isat 1.8 A vượt mức tối thiểu 1 A mà TPS63900 yêu cầu ở giới hạn dòng 100 mA. Không chọn WPN201610M (DCR 0.16 Ω max) hay CKCSA201610 (185 mΩ). Không chọn các cuộn 2520 (WPN252010S2R2MT có Isat 3.0 A nhưng cần footprint lớn hơn và dời L1; JLC tồn kho 0 lúc tra).
- **Chỉ bo CR123A**; Rev B, H2C, H2W giữ Murata DFE201612E (người dùng hỏi trong ngữ cảnh bo CR123A; có thể áp dụng cho các bo khác nếu được yêu cầu).
- Footprint giữ tên `L_Murata_DFE201612E` để file board và Gerber không đổi; BOM/CPL và tồn kho được tra lại toàn bộ.

## D28. Chỉ giữ bo CR123A (2026-11-30)

- **Yêu cầu**: "Bỏ mọi biến thể khác. Chỉ giữ lại bản pin cr123a trên repo" (sau khi người dùng đã nói "tôi chỉ cần bản wroom dùng pin cr123" và bo H2W-123 đầu tiên đã chạy).
- **Xoá khỏi repo**: file KiCad, file sản xuất, báo cáo và ảnh render của Rev B (`hardware/kicad`, `hardware/production`, `hardware/reports`, `hardware/renders`), H2C (`hardware/chip`) và H2W (`hardware/wroom`); `gen_pcb_chip.py`, `gen_pcb_wroom.py`; kết quả mô hình CR2450 (`power_model_results.json`, `power_model_traces.png`, `power_model_summary.md`); `docs/chip_variant.md`, `docs/wroom_variant.md`; lớp cấu hình `firmware/sdkconfig.defaults.cr123a`. `docs/cr123a_variant.md` đổi tên thành `docs/hardware.md`.
- **Firmware 0.5.0**: bỏ hỗ trợ CR2450 (lựa chọn `APP_CELL_TYPE`, bảng phần trăm pin đồng xu); các giá trị của lớp `cr123a` thành mặc định. Hành vi giống 0.4.0 build với lớp `cr123a`. `board_pins.h` ghi chân module WROOM-02C; `tools/check_pinmap.py` kiểm theo module này.
- **Giữ lại**: `gen_pcb.py` (thư viện hàm mà `gen_pcb_wroom123.py` dùng), `power_model.py` (`cr123a_study.py` import mô hình bộ chuyển đổi và tải từ đó) và các nhánh mã của bo cũ trong `design.py` (`design.py` từ chối mọi `TH_VARIANT` khác `wroom123`). Lý do: máy làm việc không có KiCad nên không chạy lại được chuỗi sinh file để kiểm việc xoá các nhánh đó; `design.py` vẫn import được và sinh netlist khớp `board_pins.h`.
- **Không đổi**: schematic, board, Gerber, BOM, CPL của H2W-123.
- **Khôi phục**: mọi file đã xoá vẫn nằm trong lịch sử git, commit `18446f7` trở về trước.

## D29. Power guard chỉ còn quy tắc pin yếu (firmware 0.5.1, 2026-12-02)

- **Báo cáo của người dùng**: "Đã lắp đủ 4 tụ 100uf nhưng tháo pin ra lắp lại vẫn bị ngủ. Bấm nút đèn nháy 3 lần".
- **Lý do**: guard không phân biệt được lắp lại pin với reset do sụt áp (cả hai là reset "power-on"); tụ không thay đổi điều đó. Bộ đếm chỉ xoá sau 120 s chạy liên tục, nên vài lần tháo lắp trong lúc lắp ráp/thử đủ làm máy ngủ ở mỗi lần lắp pin sau đó. Mô hình CR123A không thấy vòng reset nào do pin (D24).
- **Quyết định**: `APP_GUARD_RESET_LOOP` mặc định tắt; guard chỉ ngủ khi pin đo < 2200 mV lúc khởi động. Bộ đếm reset sớm vẫn ghi và hiện trong `status` để chẩn đoán. Từ nay 3 nháy chậm chỉ có nghĩa "pin yếu".
- **Đánh đổi**: một lỗi phần cứng gây reset liên tục sẽ không bị chặn và làm cạn pin (`docs/limitations.md` mục 7).
- **Chưa xác minh**: chưa đọc được log của bo. Khi nhấn nút đánh thức, quy tắc bộ đếm không áp dụng (mọi bản firmware), nên 3 nháy chậm ngay sau khi nhấn nút chỉ có thể do số đo pin < 2.2 V, hoặc do máy chạy rồi reset lại trước 120 s; cũng có thể đó là 3 nháy nhanh (cửa sổ ghép mở) chứ không phải nháy chậm. Nếu 0.5.1 vẫn nháy chậm 3 lần thì nguyên nhân là số đo pin.

## D30. Phần trăm pin: đoạn phẳng hiện 100 % (firmware 0.6.0, 2026-12-02)

- **Báo cáo của người dùng**: "Để qua đêm pin báo còn 90% rồi dừng. Kiểm tra lại cơ chế báo pin". Một đêm chỉ dùng khoảng 0.6 mAh của 1550 mAh; 90 % tương ứng số đo 2936–2949 mV, nằm trên đoạn phẳng của đồ thị 20 mA (2950 mV 95 %, 2925 mV 70 %, 2900 mV 36 %), nơi 10 mV đổi một bậc 10 %.
- **Ba cách đã đưa ra**: giữ nguyên; đoạn phẳng hiện 100 %; tính theo thời gian dùng với dòng ước tính 63 µA. Người dùng chọn: "Theo cách 2".
- **Quyết định**: mọi số đo ≥ 2900 mV là 100 %; dưới 2900 mV phần còn lại của đồ thị (36 % dung lượng thật) co giãn thành 100…0 % (2870 mV 81 %, 2820 64 %, 2750 47 %, 2650 28 %, 2500 14 %, 2250 3 %, 2000 0 %), để số giảm dần thay vì rơi từ 100 % xuống 40 %. Ngưỡng Warning 20 % giữ nguyên, giờ ứng với khoảng 2560 mV (khoảng 7 % dung lượng thật); Critical vẫn < 8 % hoặc < 2500 mV.
- **Lưu NVS**: thêm số phiên bản bảng (`tbl` = 2); ước tính lưu theo bảng cũ bị bỏ khi khởi động, nếu không nó sẽ kẹt ở 90 % vì ước tính chỉ được giảm.
- **Đánh đổi**: số hiện 100 % suốt khoảng hai phần ba đời pin; sau đó phần trăm hiển thị cao hơn phần trăm thật. Chưa kiểm trên bo.

## D31. Nút bấm đánh thức chip và đồng hồ ngủ (firmware 0.6.1, 2026-12-02)

- **Báo cáo của người dùng**: "firmware 0.6.0 kết nối xong 1 lúc tịt luôn. bấm cũng không nháy đèn nữa, kiểm tra tài liệu hướng dẫn của IDF và chế độ ngủ của thiết bị esp32h2". Chưa có log từ bo.
- **Lỗi đã xác định (nút bấm)**: với `CONFIG_PM_POWER_DOWN_PERIPHERAL_IN_LIGHT_SLEEP=y`, ESP-IDF không hỗ trợ đánh thức bằng GPIO số trong light sleep (`sleep_modes.rst`; `esp_sleep_enable_gpio_wakeup()` in cảnh báo "not available if the peripheral power domain is powered down"), chỉ ext1 qua LP IO. `espressif/button` 4.2.1 (giống bản master trên GitHub) bật ext1 lúc khởi tạo, nhưng mỗi lần nút được nhả, `exit_power_save()` gọi `esp_sleep_disable_ext1_wakeup_io()` và `enter_power_save()` chỉ bật lại GPIO số. Theo đọc mã, sau lần bấm đầu tiên nút không còn đánh thức được chip. Sửa: đăng ký `iot_button_register_power_save_cb()` để bật lại ext1 mỗi khi driver về chế độ tiết kiệm điện (`user_button.c`).
- **Đính chính (cùng ngày)**: người dùng hỏi "tại sao bản 0.5 thì bấm nút vẫn nháy đèn". Mã và cấu hình của nút, LED và chế độ ngủ giống hệt nhau ở 0.5.x và 0.6.0 (`git diff b053ea5 d285f40` chỉ có bảng % pin và khoá NVS `tbl`), và trên bo thật nút ở 0.5 vẫn chạy sau nhiều lần bấm. Vậy lỗi thư viện trên không làm nút chết trên bo này (có thể miền ngoại vi không thực sự tắt khi ngủ, nên đánh thức bằng GPIO số vẫn chạy; chưa kiểm chứng) và **không** giải thích triệu chứng của 0.6.0. Ở 0.6.0, nút không nháy vì cả chip đã ngừng chạy. Phần vá vẫn giữ (vô hại, thêm một nguồn đánh thức).
- **Nghi vấn (Matter mất kết nối)**: firmware 0.1.0–0.6.0 lấy RTC slow clock từ thạch anh 32 kHz Y1, tụ tải chưa chỉnh (T-09). ESP32-H2 không có watchdog thạch anh 32 kHz (`SOC_XT_WDT_SUPPORTED` không có), nên nếu thạch anh ngừng dao động trong light sleep thì chip không bao giờ thức lại: không poll Thread, không thức theo timer, cùng triệu chứng người dùng thấy. Chưa chứng minh được đây là nguyên nhân. Sửa: dùng RC trong chip cho RTC slow clock và thạch anh chính cho BLE LP clock, đúng như `sdkconfig.defaults` của ví dụ esp-matter `icd_app` (bản v1.4, v1.5, main, đọc 2026-12-02). Các tùy chọn ngủ còn lại (`PM_POWER_DOWN_PERIPHERAL_IN_LIGHT_SLEEP`, `ESP_SLEEP_POWER_DOWN_FLASH`, tickless idle, `IEEE802154_SLEEP_ENABLE`) đã giống icd_app, giữ nguyên.
- **Ghi nhận, chưa đổi**: tài liệu IDF khuyên không tắt flash khi light sleep vì một lần đánh thức bất đồng bộ (nút bấm) lúc flash đang tắt có thể làm flash không chạy lại; icd_app vẫn bật tùy chọn này. Nếu 0.6.1 còn treo, thử tắt `CONFIG_ESP_SLEEP_POWER_DOWN_FLASH` trước tiên.

## D32. Chờ trước khi bật radio sau khi khởi động (firmware 0.6.4, 2026-12-02)

- **Quan sát của người dùng trên bo thật**: chưa ghép thì tháo lắp pin vẫn chạy; ghép xong vẫn chạy bình thường; chỉ khi **tháo pin lắp lại lúc đã ghép** thì máy không chạy nữa (bấm nút không nháy), với pin Panasonic mới cũng vậy. Cấp 3.3 V từ TTL vào pad VBAT thì khởi động được; **khởi động bằng TTL rồi gắn pin và bỏ TTL thì máy chạy tiếp bằng pin**. Các phép đo trên bo đều bình thường: GPIO9 3.3 V, rail 3.25 V, VIN 2.9 V, F1 0.4 Ω, R3 10.4 kΩ, R4 16.2 kΩ.
- **Kết luận**: pin chịu được Thread khi máy đã chạy ổn định; lỗi chỉ ở lúc khởi động khi đã có fabric. Khi đó Thread bắt đầu vào mạng khoảng một giây sau khi có điện. Giả thuyết: dòng nạp các tụ lớn cộng với các đợt phát ban đầu làm rail sụt, chip reset và lặp lại. Chưa có log để xác nhận.
- **Đính chính D29 và 0.3.0**: các lần power guard nháy 3 lần ngay sau khi lắp pin ở bản 0.2.0 nhiều khả năng là vòng reset thật này, không chỉ do tháo lắp pin. Khi bỏ quy tắc reset sớm ở 0.5.1, vòng lặp trở nên im lặng.
- **Quyết định**: chờ `APP_RADIO_START_DELAY_MS` (3 s) rồi mới khởi động Matter/Thread. Nếu các lần khởi động trước không chạy tới "ổn định" (bộ đếm của power guard), thời gian chờ nhân 3 mỗi lần, tối đa 60 s, và LED nháy mẫu lỗi. Máy không ngủ sâu như quy tắc cũ, nên không mất kết nối lâu.
- **Chưa xác minh trên bo.** Nếu 0.6.4 vẫn không khởi động được bằng pin, cần log của bản uartlog để biết chip reset vì lý do gì.

## D33. Công suất phát 802.15.4 ngay từ khung đầu tiên (firmware 0.6.5, 2026-12-02)

- **Bằng chứng**: log UART của bản uartlog 0.6.4 trên bo thật, máy đã ghép, chạy bằng pin (2982 mV): sau `radio starts in 9000 ms`, OpenThread khởi động với dataset đã lưu (`Role disabled -> detached`, `OT_STATE: netif up`), rồi khoảng 50 ms sau chip khởi động lại với `rst:0x1 (POWERON)`; không có panic. Dòng `802.15.4 TX power set to 5 dBm` chưa kịp xuất hiện. Lần sau chờ 27 s, kết quả giống hệt.
- **Nguyên nhân**: trong ESP-IDF v5.5.5, `esp_ieee802154_enable()` gọi `ieee802154_pib_init()`, hàm này đặt bảng công suất của mọi kênh ở mức tối đa của chip (+20 dBm trên ESP32-H2); radio port của OpenThread không dùng công suất theo từng khung. Firmware chỉ đặt 5 dBm ở `kServerReady`. Máy chưa ghép chưa phát gì trước lúc đó; máy đã ghép thì vào mạng ngay và phát các khung MLE đầu tiên ở +20 dBm. Dòng phát ở mức đó vượt giới hạn dòng vào 100 mA của TPS63900 khi nguồn khoảng 3.0 V, nên rail sụt và TPS3839 reset chip. Khởi động bằng 3.3 V thì qua được, rồi chạy tiếp bằng pin ở 5 dBm. Điểm "công suất phát của khung đầu tiên" đã có trong danh sách điểm còn mở từ bản đánh giá 2026-11-10 nhưng chưa được sửa.
- **Sửa**: tùy chọn liên kết `-Wl,--wrap=esp_ieee802154_enable` (matter_bridge); hàm bọc gọi hàm gốc rồi `esp_ieee802154_set_txpower()` với công suất cấu hình, trước khi OpenThread phát. Đã kiểm trong ELF: `esp_openthread_radio_init` gọi `__wrap_esp_ieee802154_enable`.
- **Thay cho các giả thuyết trước**: thạch anh 32 kHz (D31), đế pin, F1, tụ C2 đều không phải nguyên nhân. Thời gian chờ ở D32 vẫn giữ.
- **Đã xác minh trên bo (2026-12-03, người dùng)**: với 0.6.5, máy ghép được và tháo pin lắp lại vẫn chạy.

## D34. Trả đồng hồ về thạch anh 32 kHz (firmware 0.6.6, 2026-12-02)

- **Quan sát**: với 0.6.5, người dùng báo "không ghép nối matter được". Log uartlog: điện thoại kết nối BLE (`BLE GAP connection established`), không có dòng Matter nào sau đó trong 16 s; điện thoại ngắt (`reason 0x213`), kết nối lại, và cửa sổ ghép đóng (`Closing pairing window`) khi điện thoại vẫn đang kết nối. Lần bấm 3 lần ở giây 160 không gia hạn cửa sổ (`commissioning window already open`).
- **Lý do ban đầu (sai)**: tôi cho rằng chưa có lần ghép nào thành công từ 0.6.1 nên nghi đồng hồ (RC + BLE LP clock từ thạch anh chính). Người dùng đính chính: **0.6.1–0.6.4 ghép bình thường, chỉ 0.6.5 bị**. Vậy đồng hồ không phải nguyên nhân lỗi ghép.
- **Quyết định vẫn giữ**: 0.6.6 dùng lại thạch anh 32 kHz cho RTC và BLE LP clock như 0.1.0–0.6.0, theo ý người dùng (thạch anh không phải nguyên nhân lỗi khởi động, D33). D31 được thay bằng mục này.
- **Nghi vấn lỗi ghép của 0.6.5**: thay đổi duy nhất so với 0.6.4 là hàm bọc `esp_ieee802154_enable` (D33). Chưa tìm ra cơ chế: hàm gốc chỉ được gọi một lần trong `esp_openthread_radio_init`, và hàm bọc chỉ đặt bảng công suất 802.15.4 về đúng giá trị 0.6.4 đặt sau đó. Cũng có thể lần thử đó hỏng vì cửa sổ ghép hết giờ giữa chừng. Cần log một lần ghép bắt đầu ngay sau khi khởi động.

## D35. "Turn On Pairing Mode" trong Apple Home báo timeout (ghi nhận 2026-12-03, chưa sửa)

- **Báo cáo**: với 0.6.5 đã ghép, Apple Home → Turn On Pairing Mode báo "Could not complete operation – Timed out communicating with the accessory"; bấm nút 3 lần thì mở cửa sổ ghép được.
- **Phân tích**: thiết bị là ICD SIT, slow poll 15 s (`CONFIG_ICD_SLOW_POLL_INTERVAL_MS`, nới từ 5 s của icd_app), active mode threshold 1 s. connectedhomeip cộng slow poll vào khoảng thử lại MRP mà thiết bị công bố (`ReliableMessageProtocolConfig.cpp`: `mIdleRetransTimeout += GetSlowPollingInterval()`), nên mỗi lượt do controller khởi xướng có thể chờ tới khoảng 15 s; lập phiên CASE và gửi lệnh OpenCommissioningWindow cần nhiều lượt, và sau mỗi tin thiết bị chỉ ở fast poll 1 s. Tổng thời gian vượt giới hạn chờ của Apple Home. Dữ liệu do thiết bị tự gửi (nhiệt độ, độ ẩm, pin) không bị ảnh hưởng.
- **Phương án đưa cho người dùng chọn**: (A) slow poll 5 s + threshold 5 s (như icd_app, ước tính 1.4–1.6 năm pin); (B) 15 s + threshold 5 s; (C) 8–10 s + 5 s. Cách tạm: bấm nút 3 lần.
- **Quyết định của người dùng (2026-12-03)**: "Vậy không cần sửa chức năng bấm ghép nối trên apple home cho tiết kiệm pin". Giữ slow poll 15 s và threshold 1 s. Thêm hệ sinh thái khác bằng cách bấm nút 3 lần rồi dùng mã ghép gốc (trong lúc cửa sổ mở, ICD được giữ ở active mode: `KeepActiveFlag::kCommissioningWindowOpen`). Cùng lúc: dùng thạch anh ngoài (0.6.6) và LED nháy chậm khi cửa sổ ghép mở (0.6.7).


## D36. Rev B: hai tụ 47 µF 0805, pin bên phải, ăng-ten nhô khỏi mép trái (2026-12-03)

- **Yêu cầu của người dùng**: sau các câu hỏi về tụ nhỏ hơn và giới hạn 100 mA, người dùng đề xuất "dùng c2 và c21 dùng 0805 47uf", yêu cầu tính toán trước ("Chưa tk lại vội. Tính toán báo lại tôi trước"), rồi: "Tính toán lại cuộn cảm và thiết kế pcm mới theo đề xuất trên nhưng sắp xếp lại linh kiện để pin đặt bên phải xa cảm biến và ăng ten". Cách bố trí được chọn: "Xoay module, ăng-ten trái (Khuyên dùng)".
- **Tụ**: C2 (đầu vào) và C21 (VOUT) = 47 µF 6.3 V X5R 0805 (Samsung CL21A476MQYNNNE, LCSC C16780, Basic); bỏ C3 và C22 (100 µF 1206). Giữ giới hạn dòng vào 100 mA (R3 10.5 kΩ). Điện dung hiệu dụng ở 3–3.3 V (**ƯỚC TÍNH** theo đường cong X5R điển hình, không tìm được đường cong của Samsung cho mã này; xấu nhất thêm −20 %): đầu vào C1 + C2 khoảng 25 µF (xấu nhất 15 µF), đầu ra C4 + C21 + C23 khoảng 35 µF (24 µF). TPS63900 (SLVSET3D) yêu cầu ≥ 5 µF và ≥ 10 µF hiệu dụng.
- **Vì sao đủ**: với giới hạn 100 mA, bộ chuyển đổi cấp được Iout = 0.1 A × Vin × η / 3.3 V: 82 mA ở Vin 3.0 V, 60 mA ở 2.2 V (η 0.9). Phát +5 dBm (khoảng 50 mA) và +8 dBm (khoảng 56 mA) được cấp trực tiếp tới khi pin còn khoảng 1.9 / 2.05 V; firmware không bật radio dưới 2.2 V. Tụ ra chỉ đỡ vài chục µs đầu mỗi bước tải (khoảng 1 µC, sụt 30–40 mV, so với 0.32 V dự phòng tới ngưỡng 2.93 V của TPS3839). Mô hình miền thời gian (`power_model.py`, 5 trạng thái pin, 25 °C và −10 °C): +5 dBm, khởi động, commissioning bi quan và tải 56 mA đều qua; tải 80 mA reset khi pin gần hết (Rev A: qua). Firmware không phát tới mức đó.
- **Đánh đổi**: điện tích gánh được trước khi reset giảm từ 32 µC (4 × 100 µF) xuống 8–11 µC. Lỗi kiểu 0.6.4 (khung đầu ở +20 dBm, D33) làm cả Rev A lẫn Rev B reset: bo Rev B cần firmware từ 0.6.5 và công suất ≤ +8 dBm. Giá: 2 × 0.12 USD thay 4 × 0.092 USD.
- **Cuộn cảm L1, tính lại: giữ WPN201610U2R2MT.** Ở mức 100 mA, giới hạn dòng đỉnh của TPS63900 là 0.15–0.51 A (SLVSET3D), và datasheet yêu cầu Isat ≥ 1 A cho các mức ≤ 100 mA. L1: Isat 1.8 A (cột Max.), Irms 1.9 A, DCR ≤ 0.12 Ω. Dòng trung bình qua cuộn cảm ≈ dòng vào ≤ 0.1 A ⇒ tổn hao DCR khoảng 1.2 mW, dưới 1 % công suất vào. Nếu sau này bỏ giới hạn (R3 8.25 kΩ, đỉnh 1.33–1.6 A), datasheet yêu cầu Isat ≥ 2 A: khi đó phải đổi L1.
- **Bố trí**: bo 22.0 × 39.0 mm (Rev A: 24.8 × 37.3 mm). Module xoay 90° ở góc trên trái, ăng-ten nhô 6 mm khỏi mép trái, feed sát mép trên: vị trí ✓ "feed bên phải, góc trên phải" của ESP32-H2 Hardware Design Guidelines, xoay cùng bo. Cột giám sát áp, LED, thạch anh bên phải module; khối bộ chuyển đổi của Rev A quay 180° (đầu vào bên phải); hai lỗ dây pin ở mép phải. Đế pin sát mép phải cách vùng ăng-ten khoảng 22 mm (Rev A: pin cách module khoảng 7 mm, đầu đế ngang hàng ăng-ten) và cách SHT40 khoảng 18 mm (`docs/hardware.md` mục 4, 5).
- **Đánh đổi của bố trí**: SHT40 gần bộ chuyển đổi hơn (U1 10.5 mm, Rev A 14.1 mm); thiết bị với đế 18.2 × 43.3 mm thành 46.5 × 43.3 mm, không còn vuông; gắn tường với SW1 quay xuống thì ăng-ten nằm ngang. Vỏ `hardware/enclosure/` vẽ cho Rev A, chưa vẽ lại.
- **Không đổi**: sơ đồ (trừ C3, C22), chân module, firmware (`tools/check_pinmap.py` OK), nên không có bản firmware mới. BOM 25 dòng, CPL 36 linh kiện (Rev A: 38). ERC 0, DRC 0 vi phạm, 0 pad chưa nối, parity 0; sinh lại giống từng byte.
- **Bo Rev A đang dùng**: chạy tiếp với firmware hiện tại; có thể tháo C3 và C22. C2, C21 giữ 100 µF 1206 (pad 1206 không hàn chắc tụ 0805).
- **Chưa xác minh**: Rev B chưa đặt làm; điện dung thực, tầm phủ và tự sưởi chưa đo (`docs/hardware.md` K-04, K-08, K-12). File của Rev A: lịch sử git, commit `eeb2ddb`.

## D37. Rev C: bo + pin vuông 42 × 42 mm, FR-4 trần dưới ăng-ten, J1 một hàng (2026-12-03)

- **Yêu cầu của người dùng**: kèm một hình bo vuông: "Thiết kế pcb dạng này để giảm kích thước được không. Đề xuất giải pháp để giảm kích thước mạch. Kết hợp với pin cr123a rạo thành cảm biến hình vuông. Các pad nạp boot 3.3v gnd rx tx 1 hàng còn các pad đo pin tự bố trí. Không cần pad để nối dây usb". Sau phần đề xuất: "Thêm phương án a nhưng sẽ dùng vỏ có tiếp điểm riêng linh kiện 0603, phần trống ăng ten còn dư chút không cần phủ đồng, cố gắng đen kích thước về 42x42".
- **Kích thước**: bo 24.5 × 42.0 mm tính cả ăng-ten; pin Ø17 nằm dọc mép phải, khe 0.5 mm ⇒ 24.5 + 0.5 + 17.0 = **42.0 mm**; pin dài 34.5 mm cùng hai tiếp điểm nằm trong chiều cao 42 mm. Thành vỏ nằm ngoài con số này. Diện tích bo 894 mm² (Rev B 846 mm²) vì bo nay chạy hết chiều cao của pin.
- **Ăng-ten**: module giữ vị trí của Rev B (xoay 90°, ăng-ten sang trái, feed sát mép trên), dời 6 mm vào trong để ăng-ten nằm trong hốc 6.0 × 20.5 mm (góc trong R1). Phần bo dưới hốc (x 0–6, y 20.5–35.6) là **FR-4 trần**: rule area `ANTENNA_CLEAR` cấm đồng, via, pad và linh kiện ở cả hai mặt; DRC kiểm. Mép FR-4 cách đầu vùng ăng-ten 1.65 mm: điện môi gần ăng-ten có thể kéo lệch tần số một chút; **CHƯA KIỂM THỬ** (K-04). Pin cách vùng ăng-ten 19 mm (≥ 15 mm), cách thân module 5 mm (Rev B: 8 mm).
- **Pin giữ bằng tiếp điểm của vỏ**, nối dây vào BT1 (giữ nguyên footprint hai lỗ, dời xuống góc dưới phải). Không có đế hay tiếp điểm trong BOM.
- **Bỏ R1** (link 0 Ω đo dòng pin): đo dòng pin bằng ampe kế nối vào dây + (dây pin vốn đã tách rời). VBAT nay là F1.2, Q1.3, R31, TP1.
- **Bỏ R2** (RCFG1 = 0 Ω): CFG1 nối thẳng pad tản nhiệt GND của U1. Cấu hình TPS63900 không đổi (3.3 V, giới hạn dòng vào 100 mA bằng R3/R4).
- **J1**: một hàng 5 pad trần bước 2.54 mm ở mặt sau, theo thứ tự người dùng: chân 1 TX, 2 RX, 3 GND, 4 3V3, 5 BOOT (BOOT ở một đầu, TX ở đầu kia). Bỏ pad USB D+/D−: chân 23/24 của module để hở; firmware không đổi (console USB-Serial/JTAG vẫn là mặc định của bản `battery`, nhưng trên Rev C chỉ dùng được UART0, bản `uartlog`). **Pad 3V3 nối thẳng rail +3V3** (sau R21): dùng nguồn 3.3 V của mạch USB-TTL để nạp **khi đã tháo pin**; khi đó rail đẩy ngược vào đầu ra TPS63900 qua R21 (bộ chuyển đổi đang tắt vì VIN = 0); ƯỚC TÍNH là không hại, CHƯA KIỂM THỬ (`docs/hardware.md` K-10). Power guard bỏ qua số đo pin < ngưỡng "có pin" nên firmware vẫn chạy khi không có pin.
- **Test pad**: TP1 VBAT, TP2 VIN, TP3 VOUT, TP4 EN (bỏ +3V3 và GND riêng: đã có ở J1).
- **Bố trí**: hàng 0603 ở các chân dưới module như Rev B; cột LED, tụ 10 µF, thạch anh ở các chân phải; khối bộ chuyển đổi của Rev B dời sang phải, giám sát áp xuống dưới đầu ra; F1 và BT1 ở mép phải dưới Q1; SHT40 và nút bấm giữ chỗ. Mặt sau: J1 thành một cột dưới module (TX, RX ở trên cạnh via chân UART; BOOT ở dưới cạnh via chân nút), đường +3V3, EN, SDA, SCL vạch tay không cắt nhau.
- **Không đổi**: chân module dùng tới, firmware (`tools/check_pinmap.py` OK), nên không có bản firmware mới. Linh kiện dán vẫn 0603 trừ C2/C21/C4 (0805) và F1 (1206), như người dùng yêu cầu. BOM 24 dòng (bỏ mã 0 Ω C21189), CPL 34 linh kiện. ERC 0, DRC 0 vi phạm, 0 pad chưa nối, parity 0; GND một khối liền.
- **Chưa xác minh**: Rev C chưa đặt làm; vỏ có tiếp điểm chưa vẽ (`hardware/enclosure/` vẫn cho Rev A). File của Rev B: lịch sử git, commit `efb9e81`.

## D38. Rev C sửa: R1 đo dòng pin sau cầu chì, không có bo dưới ăng-ten, bo 25.5 mm (2026-12-04)

- **Yêu cầu của người dùng**: sau khi hỏi về linh kiện 0402, về việc nới bo vào dưới phần cong của pin và về pad đo dòng ("Ý là pad để đo dòng, tại sao lại cần r1 0ohm mà không nối thẳng"; "Tức cái r1 khi nào đo sẽ tháo ra hay sao."): "Vẫn dùng r1, chõi mạch dư gần ăng ten bỏ hẳn luôn". Bo chưa đặt làm nên vẫn gọi là Rev C; ngày trên silkscreen đổi thành 2026-12-04 để phân biệt với file của commit `c9b46e1`.
- **0402 không dùng**: đã tính rằng chuyển sang 0402 chỉ thu khung từ 42 × 42 xuống khoảng 41 × 40 mm, vì kích thước do module (khoảng 21 × 19.6 mm), dải trống 6 mm cho ăng-ten và pin (Ø17 × 34.5 mm cộng tiếp điểm) quyết định; đổi lại tụ 10 µF 0402 mất nhiều điện dung hơn dưới điện áp một chiều và khó sửa tay hơn. Linh kiện vẫn 0603.
- **R1 (0 Ω 0805, C17477, cùng dòng BOM với R21)** giữa F1 và VBAT: lỗ + → F1 → R1 → VBAT (cực D của Q1, cầu đo pin R31, TP1). Một đường nối thẳng không đo được: đồng (vài mΩ) nằm song song với ampe kế (khoảng 100 Ω ở thang µA), nên phải có chỗ mở ra được. Khi đo: tháo R1, ampe kế giữa **TP5 IBAT** (phía cầu chì, mặt sau) và **TP1 VBAT** (cạnh nhau, cách 2.8 mm); đo xong hàn R1 lại. F1 nằm trước R1 nên que đo lỡ chạm GND vẫn có cầu chì chặn. Trong lúc dùng, R1 thêm ≤ 50 mΩ (khoảng 5 mV ở giới hạn 100 mA). Cách khác đã nêu (cầu đồng cắt được, không thêm linh kiện) không được chọn.
- **Không có bo dưới ăng-ten**: dải FR-4 trần x 0–6, y 20.5–35.6 bị cắt bỏ; 6 mm bên trái để trống từ mép trên xuống tới rãnh của lưỡi cảm biến, chỉ còn lưỡi SHT40 ở góc dưới trái (cách đầu vùng ăng-ten 17.8 mm). Rule area `ANTENNA_CLEAR` không còn cần. Diện tích bo 846 mm².
- **Bo 25.5 mm** (thêm 1 mm về phía pin) để đặt R1 cạnh F1: giữa đường nút USER (x 20.6) và pad F1 trước đây chỉ còn khoảng 1.1 mm. F1 và BT1 dời sang phải 1 mm, BT1 xuống 1 mm (lỗ + ở y 38.0). Khung giữ **42 × 42 mm**: mép phải của bo luồn 0.5 mm dưới phần cong của pin; tại đó mặt pin cao hơn đường thấp nhất của pin 5.6 mm, dải này không có linh kiện, nên đáy bo chỉ cần không cao hơn đường thấp nhất của pin quá khoảng 2 mm (ràng buộc cho vỏ).
- **Kết quả**: BOM 24 dòng, CPL 35 linh kiện; ERC 0, DRC 0 vi phạm, 0 pad chưa nối, parity 0; GND một khối liền. Firmware không đổi (`tools/check_pinmap.py` OK), không có bản firmware mới.
- **Chưa xác minh**: bo chưa đặt làm; vỏ có tiếp điểm chưa vẽ. Bản Rev C đầu tiên (FR-4 trần dưới ăng-ten, không R1): commit `c9b46e1`.

## D39. Rev C: hai lỗ dây pin ở hai đầu pin (2026-12-04)

- **Yêu cầu** (người dùng): "Nếu chuyển điểm đấu pin về 2 đầu tương ứng với pin thì ổn không"; sau phần phân tích: "Ok".
- **Trước đó**: hai lỗ BT1 cạnh nhau (2.54 mm) ở góc dưới phải, y 38.0 / 40.54; pin dài 34.5 mm nằm dọc mép phải nên dây từ tiếp điểm đầu trên dài khoảng 36–38 mm, chạy dọc pin.
- **Chọn**: lỗ − lên góc trên phải (x 24.1, y 1.5), lỗ + giữ ở (24.1, 38.0) cạnh F1; cùng một footprint `BatteryWirePads_CellEnds_P36.5mm_D1.0mm` (hai lỗ 1.0 mm, pad 2.0 mm, cách 36.5 mm). Pin đặt **cực + xuống dưới, cực − lên trên** (lò xo ở đầu trên). Lỗ − là pad GND, nối vào mảng đồng hai mặt, không cần dây đồng riêng; FID2 dời xuống (22.3, 4.2).
- **Không chọn + ở trên**: phải kéo VCELL (trước cầu chì, chập không có gì bảo vệ) khoảng 35 mm dọc module và thạch anh, hoặc dời cả F1/R1/TP5/Q1 lên góc trên.
- **Tính** (ƯỚC TÍNH): dòng về của pin đi qua mặt GND phía sau, liền từ góc trên phải xuống khối bộ chuyển đổi; khoảng 4.4 ô vuông đồng 1 oz (0.5 mΩ/ô) ⇒ dưới 10 mΩ kể cả chỗ bị dây cắt, sụt dưới 1 mV ở 100 mA (F1: 15–70 mV); số đo điện áp pin lệch dưới 0.5 mV. Dây dài 36–38 mm cũ gần một phần tư bước sóng ở 2.44 GHz (31 mm); nay mỗi dây chỉ vài mm hoặc hàn thẳng chân tiếp điểm. Ảnh hưởng tới tầm phủ CHƯA KIỂM THỬ (K-04).
- **Kết quả**: BOM và CPL không đổi (BT1 không có trong BOM/CPL); kích thước bo không đổi; ERC 0, DRC 0 vi phạm, 0 pad chưa nối, parity 0; GND một khối liền; 87 via (38 via khâu GND). Firmware không đổi.
