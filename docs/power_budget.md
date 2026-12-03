# Ngân sách năng lượng và phân tích pin — TH-SENSOR-H2W-123 (1 × CR123A)

Toàn bộ tài liệu này là **ƯỚC TÍNH**: chưa có phép đo dòng nào trên bo. Mô hình: `hardware/analysis/cr123a_study.py` (dùng mô hình bộ chuyển đổi, tải và dạng dòng của `hardware/analysis/power_model.py`), kết quả `hardware/analysis/results/cr123a_summary.md`.

Kết luận:

- theo mô hình, CR123A cấp được **mọi dạng tải ở mọi trạng thái pin**, kể cả −10 °C, mà không cần tụ điện phân; rail 3V3 giữ 3.30 V;
- dòng trung bình ≈ **51.5 µA tại rail 3V3**, ≈ **63 µA lấy từ pin**;
- tuổi thọ **khoảng 2.3–2.6 năm**.

## 1. Đầu vào

| Thông số | Giá trị | Nguồn | Trạng thái |
|---|---|---|---|
| CR123A danh định | 3 V, 1550 mAh, dòng liên tục chuẩn 20 mA, Ø17.0 × 34.5 mm, −40…+70 °C | Panasonic CR123A datasheet (July 2024) | ĐÃ XÁC MINH (datasheet) |
| Mô hình pin | OCV 3.00 V, R 0.19 Ω, thêm số hạng log theo dòng; khớp 5 điểm của đồ thị xả liên tục 20 mA…1 A (sai số 0.01 V) | `cr123a_summary.md` | ƯỚC TÍNH (khớp đồ thị) |
| Trạng thái "late" / "eol" và nhiệt độ | điện trở × 3 / × 8, OCV −0.15 / −0.3 V; −10 °C: × 2.5 | giả định, khắt khe như pin đồng xu | ƯỚC TÍNH (không có số liệu công bố) |
| TX 802.15.4 ở +5 dBm | ≈ 50 mA (module WROOM-02C, nội suy từ datasheet ESP32-H2) | | ƯỚC TÍNH |
| Đáy light sleep | 27 µA | Espressif đo cho ICD trên ESP32-H2 (esp-matter `examples/icd_app`, board khác) | ƯỚC TÍNH |
| Điện tích 1 lần poll Thread | 0.25 mC | Espressif đo 0.31–0.40 mC ở 20 dBm, quy đổi về +5 dBm | ƯỚC TÍNH |
| Report Matter + 1 s active mode | 1.42 mC | ước lượng từ chuỗi TX/RX + CPU | ƯỚC TÍNH |
| Khởi động nguội, commissioning | như `power_model.py` (0.3 s × 22 mA, 0.1 s × 45 mA, 0.4 s × 15 mA; commissioning 90 s, 3 profile) | không có số đo công bố | ƯỚC TÍNH (T-33) |
| TPS63900 | UVLO 1.75 V lên / 1.65 V xuống, IQ 75 nA, giới hạn dòng vào trung bình 100 mA, hiệu suất 0.9 | SLVSET3D | ĐÃ XÁC MINH (datasheet), hiệu suất ƯỚC TÍNH |
| Tụ đầu vào | Rev B: 10 µF + 47 µF MLCC ≈ 25 µF hiệu dụng ở 3 V (xấu nhất ~15 µF); Rev A: 10 µF + 2 × 100 µF ≈ 85 µF; không có tụ điện phân. Các bảng dưới chạy với số của Rev A; mô hình chạy lại cho Rev B: mọi tải tới +8 dBm vẫn qua (`docs/decisions.md` D36) | DC-bias MLCC là giả định | ƯỚC TÍNH |
| F1 | 0.15–0.7 Ω (trang JLC); sụt ≤ 0.07 V ở 100 mA | | ĐÃ XÁC MINH (dữ liệu nhà phân phối) |
| SHT40, TPS3839K33 | 0.4 µA trung bình (1 phép đo/s), idle 80 nA; 150 nA | Sensirion SHT4x v7.3; SBVS193D | ĐÃ XÁC MINH (datasheet) |

## 2. Dòng trung bình (µA)

| Hạng mục | Danh nghĩa (SIT 15 s, 1 report / 5 phút) | Bận (1 report / phút) |
|---|---|---|
| Đáy light sleep | 27.0 | 27.0 |
| Poll Thread | 16.7 | 16.7 |
| Report Matter + active mode | 4.72 | 23.62 |
| Đo SHT40 mỗi 60 s | 1.43 | 1.43 |
| Đo pin mỗi 6 h | 0.14 | 0.14 |
| MLE/SRP (giả định) | 1.0 | 1.0 |
| Rò SHT40 + TPS3839 + tụ MLCC/PCB | 0.53 | 0.53 |
| **Tổng tại 3V3** | **51.5** | **70.4** |
| **Lấy từ pin** (P / (0.9 × V pin)) | **≈ 63** | **≈ 86** |

Keep-alive của subscription (idle mode 300 s) chỉ xảy ra khi không có report nào trong 5 phút và không cộng thêm vào cột danh nghĩa.

## 3. Tuổi thọ

| Dòng trung bình từ pin | Dùng được 85 / 90 / 95 % của 1550 mAh (tự xả 1 %/năm) |
|---|---|
| 63 µA (danh nghĩa) | 2.32 / 2.45 / 2.59 năm |
| 86 µA (bận) | ≈ 1.7 / 1.8 / 1.9 năm |

Phần dùng được 85–95 % là giả định: CR123A cấp được xung tới khi điện áp sụt hẳn (khác pin đồng xu, nơi điện trở trong chặn trước khi hết dung lượng).

## 4. Mô phỏng miền thời gian (dòng xung)

Mỗi ô: kết quả, điện áp vào bộ chuyển đổi thấp nhất / rail 3V3 thấp nhất (`cr123a_summary.md`).

| Trạng thái pin | poll × 5 | report + active mode | khởi động | commissioning danh nghĩa | commissioning bi quan |
|---|---|---|---|---|---|
| mới, 25 °C | ok 3.03 / 3.30 V | ok 3.03 / 3.30 V | ok 3.03 / 3.30 V | ok 2.96 / 3.30 V | ok 2.94 / 3.30 V |
| giữa đời, 25 °C | ok 2.98 / 3.30 V | ok 2.98 / 3.30 V | ok 2.98 / 3.30 V | ok 2.90 / 3.30 V | ok 2.88 / 3.30 V |
| late, 25 °C | ok 2.81 / 3.30 V | ok 2.81 / 3.30 V | ok 2.80 / 3.30 V | ok 2.67 / 3.30 V | ok 2.62 / 3.30 V |
| eol, 25 °C | ok 2.62 / 3.30 V | ok 2.61 / 3.30 V | ok 2.59 / 3.30 V | ok 2.35 / 3.30 V | ok 2.27 / 3.30 V |
| mới, −10 °C | ok 2.97 / 3.30 V | ok 2.97 / 3.30 V | ok 2.97 / 3.30 V | ok 2.81 / 3.30 V | ok 2.77 / 3.30 V |
| giữa đời, −10 °C | ok 2.92 / 3.30 V | ok 2.92 / 3.30 V | ok 2.91 / 3.30 V | ok 2.74 / 3.30 V | ok 2.68 / 3.30 V |
| late, −10 °C | ok 2.72 / 3.30 V | ok 2.72 / 3.30 V | ok 2.70 / 3.30 V | ok 2.37 / 3.30 V | ok 2.27 / 3.30 V |

Thêm 470 µF không đổi kết quả (bảng 555 µF trong `cr123a_summary.md`), nên bo không có tụ điện phân. Mô hình không tính điện trở của dây nối pin và tiếp điểm đế; với dây ngắn chúng nhỏ hơn nhiều so với F1.

## 5. Các chế độ hỏng và xử lý

| Tình huống | Hệ quả dự kiến | Xử lý trong thiết kế | Trạng thái |
|---|---|---|---|
| Pin gần hết, xung TX kéo rail < 2.93 V | supervisor reset, vòng lặp reset | mô hình không thấy trường hợp này với CR123A; từ firmware 0.5.1 guard chỉ đếm (`status`), không ngủ; khi pin xuống < 2.2 V thì quy tắc dưới đây tác động. Bật lại quy tắc cũ: `APP_GUARD_RESET_LOOP=y` | ƯỚC TÍNH |
| Pin < 2.2 V khi khởi động | radio không chạy được | power guard ngủ sâu, không bật radio | logic có unit test |
| Tháo lắp pin / cắm rút mạch nạp nhiều lần | guard tưởng là sụt áp | 0.3.0: bỏ qua 5 lần; 0.5.1: không còn ngủ vì reset sớm | 0.2.0 và 0.3.0+ (kể cả khi đã đủ 4 tụ 100 µF) vẫn ngủ trên bo thật; sửa ở 0.5.1, chưa thử trên bo |
| Chập mạch trên bo | dòng lớn từ pin | F1 ngắt, tự phục hồi; không bảo vệ đoạn dây từ pin tới bo | CHƯA KIỂM THỬ (K-02) |
| Lắp ngược pin | — | P-MOSFET chặn | CHƯA KIỂM THỬ (T-03) |
| Nguồn ngoài và pin cùng lúc | nguồn ngoài nạp ngược vào pin | quy trình: luôn tháo pin trước khi cấp nguồn vào TP VBAT hay pad 3V3 của J1 | quy trình, không có rào cản phần cứng |
| Phần trăm pin | điện áp phẳng ở nửa trên ⇒ số thô | từ 0.6.0 đoạn phẳng (≥ 2900 mV) hiện 100 %, dưới đó co giãn 100…0 %; ước tính chỉ giảm, cần xác nhận, bậc 10 %; Warning < 20 % (≈ 2560 mV), Critical < 8 % hoặc < 2.5 V | ƯỚC TÍNH (K-05) |

## 6. Tiết kiệm thêm (chưa áp dụng, cần quyết định)

| Biện pháp | Tiết kiệm (rail 3V3) | Đánh đổi |
|---|---|---|
| ICD LIT, poll 60 s thay vì 15 s | −12.5 µA | controller phải hỗ trợ LIT và check-in; Apple Home chưa được kiểm |
| Deadband 0.20 °C / 2 %RH (nếu report giảm từ 1/5 phút xuống 1/10 phút) | −2.4 µA | số trên app đổi thưa hơn |
| Công suất phát Thread +5 → 0 dBm (`config set tx_power 0`) | ≈ −1 µA | tầm phủ giảm (pin đã ở sát ăng-ten) |
| Đo mỗi 120 s | −0.7 µA | phản ứng chậm hơn |

LIT + deadband: ≈ 36.6 µA tại 3V3, ≈ 45 µA từ pin, ≈ 3.4–3.7 năm. Mọi con số cần đo bằng máy đo dòng lấy mẫu nhanh (T-30…T-39) trước khi tin.

## 7. Cách tái tạo

```
python3 hardware/analysis/cr123a_study.py     # ~1 phút, ghi results/cr123a_summary.md
```

`cr123a_study.py` import `power_model.py` (mô hình bộ chuyển đổi, tải và pin đồng xu của các bo trước). Phần "Reference: the CR2450 of the other boards" ở cuối `cr123a_summary.md` là so sánh với pin đồng xu, lý do của quyết định D24.
