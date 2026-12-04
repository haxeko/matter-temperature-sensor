# Kế hoạch bring-up và kiểm thử — TH-SENSOR-H2W-123 Rev C

**Các mục dưới đây: CHƯA KIỂM THỬ một cách có hệ thống.** Bo đầu tiên (2026-11-30) đã ghép Apple Home và báo nhiệt độ, độ ẩm, phần trăm pin; nút và LED chạy đúng (`docs/hardware.md` mục 1), nhưng chưa đo gì theo bảng này. Khi làm, ghi kết quả, ngày, số serial bo và dụng cụ đo vào cột "Kết quả" của một bản sao tài liệu này; thay số ƯỚC TÍNH trong `docs/power_budget.md` bằng số đo.

Dụng cụ cần: nguồn bench có giới hạn dòng, đồng hồ vạn năng, máy đo dòng có dải µA và lấy mẫu nhanh (ví dụ Nordic PPK2, Joulescope hoặc tương đương), oscilloscope, vài CR123A mới cùng lô và vài pin đã xả có kiểm soát (tải 20 mA) tới ~50 % và ~80 % dung lượng, tủ lạnh/tủ nhiệt (0 °C và −10 °C), cảm biến tham chiếu nhiệt ẩm, một Thread Border Router + Matter controller (xem `docs/commissioning.md`).

Điểm đo (pad trần ở mặt sau, silkscreen ghi tên net, không ghi số TP): TP1 VBAT, TP2 VIN, TP3 VOUT, TP4 EN, TP5 IBAT; J1 (một hàng): chân 1 TX, 2 RX, 3 GND, 4 3V3 (rail +3V3), 5 BOOT. Đo dòng: dòng pin bằng cách tháo R1 (0 Ω, sau F1) và nối ampe kế giữa TP5 (IBAT) và TP1 (VBAT); dòng tải sau bộ chuyển đổi ở R21. Đo xong hàn lại link. Pin nối bằng dây vào hai lỗ BT1 ở mép phải, mỗi lỗ ngang một đầu pin: pad vuông = + ở góc dưới phải, pad tròn = − ở góc trên phải. Trên Rev C console bảo trì chỉ có ở bản firmware `uartlog` (UART0 qua J1; bo không còn pad USB).

**Quy tắc an toàn cho cả tài liệu: không bao giờ cấp nguồn bench khi pin đang nối vào bo.** Bo không có rào cản phần cứng nào chống nạp ngược ngoài bản thân bộ chuyển đổi (`docs/limitations.md` mục 3).

## A. Bo trần và đường nguồn (trước khi nối pin)

| ID | Kiểm tra | Cách làm | Tiêu chí đạt |
|---|---|---|---|
| T-01 | Ngắn mạch | Đo điện trở VBAT (TP1), VIN (TP2), VOUT (TP3), +3V3 (J1 chân 4) so với GND (J1 chân 3) | > 10 kΩ (tụ đang nạp cho số thấp lúc đầu; chờ ổn định) |
| T-02 | Khởi động bộ chuyển đổi | Tháo R21 (cách ly tải). Cấp 3.0 V, giới hạn 50 mA vào TP1, GND ở J1 chân 3 | VOUT (TP3) = 3.30 V ±2 %; dòng vào ghi lại sau 1 min và sau 10 min |
| T-03 | Ngược cực | Cấp −3.0 V (giới hạn 10 mA) vào TP1 | VIN (TP2) ≈ 0 V; dòng ≤ ~6 µA (chỉ còn đường qua R31 470 kΩ tới diode kẹp của GPIO5 và diode thân của Q3, ƯỚC TÍNH ≈ 5 µA); không phần nào nóng |
| T-04 | Sụt áp P-MOSFET | Tải 50 mA ở VOUT (R21 tháo, tải điện tử ở TP3), đo TP1 − TP2 | < 20 mV ở 2.9 V vào; ghi lại ở 1.8 V vào |
| T-05 | Dòng ngược vào nguồn cell | Nguồn 2.6 V vào TP1 qua ampe kế (không pin); ép VOUT (TP3) lên 3.45 V bằng nguồn thứ hai (cao hơn điểm đặt 3.3 V). Đo ở 25 °C và 60 °C | dòng chảy vào phía pin ≤ 2 µA (đề xuất; pin lithium sơ cấp không được nạp) |
| T-06 | Giới hạn dòng vào | Nguồn 2.9 V nối tiếp 1 Ω (giả lập CR123A cuối đời, khắt khe hơn mô hình) vào TP1, tải xung 60 mA / 5 ms ở TP3 | dòng vào trung bình không vượt ~100 mA; rail không sụt dưới 3.0 V |
| T-07 | Supervisor | R21 tháo, U4 chưa lắp; cấp nguồn ngoài vào J1 chân 4 (3V3) rồi hạ dần; đo nRST (pad R22 phía U3) và EN (TP4) | nRST xuống thấp tại 2.86–2.97 V (VIT− của TPS3839K33); lên lại sau 120–350 ms; EN theo sau qua RC 10 kΩ / 1 µF (τ ≈ 10 ms) |
| T-08 | Cực dây pin | Như K-01 (`docs/hardware.md` mục 9): đo thông mạch từ tiếp điểm + (đầu dưới) / − (đầu trên) của vỏ tới pad vuông (góc dưới phải) / tròn (góc trên phải) của BT1, rồi lắp pin (R21 tháo, không nguồn bench) | TP1 = +2.9…3.3 V so với GND (J1 chân 3) (không phải âm); tháo pin ra trước bước tiếp theo |

## B. Module, firmware, cảm biến

| ID | Kiểm tra | Cách làm | Tiêu chí đạt |
|---|---|---|---|
| T-09 | Thạch anh 32.768 kHz Y1 (firmware dùng Y1 trừ các bản 0.6.1–0.6.5) | Firmware ≥ 0.6.2 bản `uartlog`, mạch USB-TTL nối J1, lệnh console `xtal32k`: chip tự đo Y1 so với thạch anh 32 MHz của module (khoảng ±10 ppm), in thời gian khởi động, 5 lần đo tần số/ppm. Không chạm que đo vào chân thạch anh. Thêm: (a) thử biên an toàn: điện trở 3–5 × ESR tối đa nối tiếp Y1, tắt/bật nguồn nhiều lần; (b) khởi động lạnh sau 30 phút trong tủ lạnh. Tùy chọn: `xtal32k out <0-4>` xuất xung đã đệm ra GPIO trống để đo bằng máy đếm tần | khởi động < 2 s; lệch trong ±20 ppm sau khi chỉnh C27/C28 (C0G, cùng giá trị; ppm dương → tăng tụ, âm → giảm tụ; bắt đầu từ 18 pF); không lần đo nào báo dừng; (a) và (b) đều khởi động |
| T-10 | Nạp firmware | UART0 qua mạch USB-TTL 3.3 V (J1 chân 1 TX, 2 RX, 3 GND; giữ USER hoặc nối BOOT xuống GND khi reset); bo chạy bằng pin (để hở J1 chân 4), hoặc đã tháo pin và cấp 3.3 V của mạch nạp vào J1 chân 4, hoặc nguồn bench 3.0 V vào TP1 (đã tháo pin) | nạp xong; với bản `uartlog`, `status` trên console |
| T-11 | Đo SHT40 | Lệnh `measure`, `status`; so với cảm biến tham chiếu trong hộp kín 30 min | đề xuất: lệch ≤ 0.4 °C và ≤ 3 %RH trước hiệu chỉnh (SHT40 điển hình ±0.2 °C, ±1.8 %RH); CRC lỗi = 0 trong 1000 lần đo |
| T-12 | Tự sưởi / cách nhiệt lưỡi cảm biến | So nhiệt độ báo cáo khi radio nghỉ và trong 10 min commissioning/poll dày | chênh < 0.2 °C |
| T-13 | Đo điện áp cell | Nguồn bench vào TP1 (đã tháo pin); so `status` (VBAT) với đồng hồ ở TP1 tại 3.0, 2.6, 2.2 V | sai số ≤ 30 mV sau hiệu chuẩn ADC |
| T-14 | Null khi lỗi cảm biến | Rút SDA (cắt tạm hoặc giữ SCL thấp) trong lúc chạy | sau 3 lần đọc lỗi, controller thấy MeasuredValue = null; khôi phục khi nối lại |
| T-15 | Nút | Nhấn ngắn, 3 lần trong 2 s, giữ 10 s rồi thả, giữ 60 s | đúng hành vi và LED theo `docs/architecture.md` §4.4; nhấn ngắn liên tục bị giới hạn 1 lần / 5 s |
| T-16 | Power guard | Pin yếu giả lập (nguồn 2.1 V, dưới `APP_BOOT_MIN_CELL_MV` 2200 mV, vào TP1) | không vòng reset liên tục; LED nháy chậm 3 lần rồi ngủ sâu backoff; nút USER đánh thức |
| T-16b | Power guard với pin tốt | Pin tốt: tháo lắp lại 10 lần liên tiếp, mỗi lần chạy chưa tới 120 s; xem `status` | lần nào cũng chạy bình thường, không nháy chậm 3 lần (firmware 0.5.1, `APP_GUARD_RESET_LOOP=n`); dòng power guard của `status` đếm các lần reset sớm; ghi số đo VBAT lúc khởi động |
| T-16c | Gỡ fabric cuối rồi ghép lại | Xóa thiết bị khỏi ứng dụng, chờ quá 180 s, nhấn USER 3 lần | thiết bị tự khởi động lại, điện thoại thấy nó qua BLE, ghép lại được |
| T-16d | Factory reset khi Matter không chạy | Làm hỏng phân vùng `nvs` (ghi đè vài trang bằng esptool), khởi động, giữ USER ≥ 10 s rồi thả | `nvs` bị xóa, thiết bị khởi động lại và quảng bá BLE; `fctry`/`esp_secure_cert` không đổi |
| T-16e | Đo pin khi radio hoạt động | Nguồn bench 2.9 V nối tiếp 1 Ω vào TP1 (đã tháo pin); đặt `bat_interval` 600 s; để controller đọc/ghi liên tục (poll dày) qua vài chu kỳ đo; so BatVoltage với số đo lúc khởi động và với đồng hồ khi radio nghỉ | số công bố đầu tiên là số đo lúc khởi động; các số sau không thấp hơn mức lúc radio nghỉ quá 30 mV; BatChargeLevel không nhảy sang Warning rồi quay lại. Lệnh console `battery` đo ngay một lần hai mẫu; firmware không in từng mẫu riêng, muốn xem độ sụt của từng mẫu phải đo VBAT bằng máy hiện sóng. Dùng kết quả để chỉnh `APP_BAT_CONFIRM_DELAY_MS` |
| T-17 | Heap | Dòng `heap` của lệnh `status` sau khởi động, ngay sau commissioning, sau 24 h và sau 7 ngày | ghi lại số đo; "free" ở cùng trạng thái nghỉ không giảm dần giữa các lần đo (không rò bộ nhớ); "minimum since boot" là biên an toàn còn lại; không có reset do thiếu bộ nhớ |

## C. Matter / Thread

| ID | Kiểm tra | Tiêu chí đạt |
|---|---|---|
| T-20 | Commissioning BLE với chip-tool hoặc một hệ sinh thái cụ thể (ghi tên, phiên bản) | ghép thành công bằng CR123A mới ở nhiệt độ phòng; ghi lại thời gian và dòng (T-33) |
| T-21 | Mở lại cửa sổ (nhấn 3 lần) và thêm fabric thứ hai | fabric cũ vẫn còn; fabric mới thêm được qua mạng |
| T-22 | Subscription và báo cáo | controller nhận nhiệt/ẩm khi thay đổi vượt deadband; Power Source đọc đúng (1 × CR123A, CR17345, 1550 mAh; BatVoltage gần số đo ở TP1) |
| T-23 | Mất Border Router 30 min rồi bật lại | thiết bị tự gắn lại Thread, không factory reset, không mở BLE |
| T-24 | Factory reset | fabric, Thread, cấu hình app bị xóa; `fctry`/`esp_secure_cert` còn nguyên |
| T-25 | Tầm phủ RF | RSSI/LQI tại 5 m, 10 m qua tường; so với module dev kit cùng vị trí |

## D. Năng lượng (thay ƯỚC TÍNH bằng số đo)

Đo bằng máy đo dòng ở vị trí R21 (dòng tải 3V3) và ở vị trí R1 (dòng cell: R1 tháo, ampe kế giữa TP5 IBAT và TP1 VBAT), mạch nạp tháo khỏi J1. Dùng PPK2, Joulescope hoặc µCurrent: thang µA của đồng hồ vạn năng làm sụt áp ở xung 100 mA. T-35 và T-37 kiểm lại kết luận của mô hình (CR123A cấp được mọi xung, `docs/power_budget.md` mục 4).

| ID | Đại lượng | Ước tính hiện tại | Ghi kết quả |
|---|---|---|---|
| T-30 | Đáy light sleep giữa hai poll | 27 µA tại 3V3 | |
| T-31 | Điện tích một poll Thread (slow poll 15 s) | 0.25 mC | |
| T-32 | Điện tích một report + active mode | 1.42 mC | |
| T-33 | Dạng dòng khởi động (0–10 s) và commissioning (toàn bộ) | khởi động: 0.3 s × 22 mA, 0.1 s × 45 mA, 0.4 s × 15 mA; commissioning: 3 profile giả định | |
| T-34 | Dòng trung bình 24 h ở trạng thái "yên" | 51.5 µA (3V3) / 63–68 µA (cell) | |
| T-35 | Sụt áp pin và điện trở xung (ΔV/ΔI) trong xung TX và khi khởi động, CR123A mới / đã xả 50 % / đã xả 80 % | ~0.19 Ω khi mới (khớp đồ thị datasheet); VIN thấp nhất 2.94–3.03 V | |
| T-36 | Như T-35 ở 0 °C và −10 °C | không reset; VIN thấp nhất ≥ 2.27 V (mô hình) | |
| T-37 | Khởi động lại (chập TP4/EN xuống GND) và commissioning với CR123A đã xả ~80 % | không reset (mô hình) | |
| T-38 | Điện dung hiệu dụng nút VIN ở 3 V (đo bằng xung dòng) | ~85 µF (MLCC, có DC-bias) | |

Sau T-30…T-38: chạy lại `hardware/analysis/cr123a_study.py` với số đo, cập nhật `docs/power_budget.md` và đánh giá lại mục "CHƯA ĐẠT".

## E. Môi trường và độ bền (sau khi các phần trên đạt)

| ID | Kiểm tra | Ghi chú |
|---|---|---|
| T-40 | Chạy liên tục 30 ngày, ghi dòng trung bình và số reset | |
| T-41 | Chu kỳ nhiệt 0…40 °C, độ ẩm 20…80 %RH | so với tham chiếu; pin −40…+70 °C, đế pin theo loại đã chọn |
| T-42 | ESD tiếp xúc trên nút và đế pin | theo yêu cầu của vỏ hoàn chỉnh |

## F. Kiểm thử riêng của bo này

K-01…K-11 (cực của dây pin, cầu chì F1, khởi động với pin gần hết và lạnh, tầm phủ khi pin sát bo, bảng phần trăm pin, dòng trung bình, gắn tường, tự sưởi, mối hàn module, J1, SW1): bảng ở `docs/hardware.md` mục 9. Làm **K-01 trước lần cấp điện đầu tiên**, K-09 trước khi nối pin, và **K-04 trước khi làm nhiều bo** (pin sát bo chỉ cách ăng-ten khoảng 7 mm).

Chứng nhận (Matter, FCC/CE, an toàn pin) **không nằm trong phạm vi** và không được tuyên bố.
