# Sản xuất và lắp ráp — TH-SENSOR-H2W-123 Rev C

**Chưa đặt hàng nhà máy lần nào từ các file này.** Mọi file ở `hardware/wroom123/production/` được sinh từ board bằng `hardware/scripts/gen_production.py` (ĐÃ XÁC MINH là sinh được, DRC sạch). Nhà máy có nhận file hay không và kết quả lắp ráp: **CHƯA KIỂM THỬ**. Bo đầu tiên của người dùng (Rev A) chạy được (`docs/hardware.md` mục 1); Rev B chưa đặt làm. File của Rev A: lịch sử git, commit `eeb2ddb`.

## 1. File đầu ra

| File | Nội dung |
|---|---|
| `th_sensor_h2w123_revC_gerbers.zip` | Gerber X2 2 lớp (F/B Cu, Mask, Paste, Silkscreen, Edge.Cuts) và Excellon PTH/NPTH; gốc tọa độ = góc dưới trái bo |
| `gerbers/*-drl_map.pdf` | bản đồ lỗ khoan |
| `bom_jlc.csv` | BOM 24 dòng theo định dạng JLC (Comment, Designator, Footprint, LCSC Part #), kèm hãng, MPN, Basic/Extended, tồn kho và thời điểm tra |
| `cpl_jlc.csv` | CPL 35 linh kiện (Designator, Mid X, Mid Y, Layer, Rotation), mm, gốc góc dưới trái, Y hướng lên; tất cả ở mặt trên |
| `orientation_check.md` | chân 1 / cực tính của từng linh kiện có cực tính, để so trong bản xem trước của JLC |
| `assembly_top.pdf` | bản vẽ lớp Fab có đủ ký hiệu linh kiện (24 ký hiệu không có trên silkscreen) |
| `manufacturing_blockers.md` | trở ngại và các kiểm tra cần người làm |
| `jlc_parts_snapshot.jsonl` | dữ liệu tra JLC, 2026-12-04 03:20 UTC |

Tra lại tồn kho trước khi đặt: `python3 tools/jlc_lookup.py --json <mã LCSC...> > hardware/wroom123/production/jlc_parts_snapshot.jsonl`, rồi chạy lại `gen_production.py`.

## 2. Thông số PCB

25.5 × 42.0 mm (tính cả ăng-ten của module và lưỡi cảm biến; dải 6 mm bên trái để trống từ mép trên xuống tới lưỡi SHT40, nên dưới ăng-ten không có bo; góc trong bo tròn theo dao phay), **2 lớp**, FR-4 1.6 mm, đồng 1 oz, quy trình tiêu chuẩn (lỗ via 0.3 mm), **via phủ mask** (đã đặt trong file board), HASL không chì hoặc ENIG (ENIG phẳng hơn cho WSON 0.5 mm và DFN của SHT40). Rãnh lưỡi cảm biến 1 mm hình chữ L từ mép trái: phay, **không V-cut**; góc trong có bán kính dao (~0.5 mm), không ảnh hưởng chức năng. Không cần kiểm soát trở kháng.

## 3. Trở ngại và lưu ý khi đặt

- **U4 (ESP32-H2-WROOM-02C-H4S) không có trong BOM/CPL**: tự mua và hàn tay (mục 5). Phải là bản **-H4S** (4 MB flash): bảng phân vùng của firmware cần 4 MB.
- Linh kiện Extended (phí setup mỗi loại): F1, L1, R3, R4, SW1, U1, U3, U5. Tồn kho thấp lúc tra 2026-12-04 03:20 UTC: U3 chỉ còn 250 cái trong kho JLC (đây là số tồn kho, không phải số lượng đặt tối thiểu). Chi tiết: `manufacturing_blockers.md`.
- **Pin không nằm trên bo** và không có trong BOM: pin giữ bằng tiếp điểm riêng của vỏ, nối dây vào hai lỗ BT1 (`docs/hardware.md` mục 6).

## 4. Kiểm tra trong bản xem trước của JLC (bắt buộc)

Góc xoay trong CPL là góc của KiCad. Mô hình linh kiện của JLC không phải lúc nào cũng cùng hướng 0°, nên **mọi linh kiện có cực tính phải được so** với `orientation_check.md`:

| Linh kiện | Cần thấy trong preview |
|---|---|
| D3 (LED 0603) | cathode hướng **sang trái** (về phía module) |
| Q1 (AO3401A), SOT-23 | chân 1 (gate) ở phía trái / trên |
| Q3 (2N7002), SOT-23 | chân 1 (gate) ở phía trái / trên |
| U1 (TPS63900, WSON-10) | chấm chân 1 ở phía phải / trên |
| U3 (TPS3839, SOT-23) | chân 1 ở phía trái / trên |
| U5 (SHT40, DFN-4) | chân 1 ở phía phải / dưới, cạnh dấu tam giác; DFN rất nhỏ, kiểm kỹ |
| SW1 (EVQP7A01P, bấm cạnh) | núm quay ra mép **dưới** bo |

Nếu preview sai, sửa góc trong công cụ của JLC và ghi lại vào `orientation_check.md`. Không sửa trong KiCad (sẽ làm lệch các lần xuất sau). F1 (cầu chì 1206) không phân cực.

## 5. Lắp tay / làm lại

- **Thứ tự**: linh kiện của JLC (mặt trên) → module U4 → dây pin.
- **Module U4**: đặt module (xoay 90°) sao cho vùng ăng-ten nhô ra khỏi mép trái của bo (bên dưới nó không có bo) và các pad răng cưa trùng pad bo (pad bo ló ra 0.5 mm để chạm mỏ); hàn một chân góc, căn, hàn hết các chân; rồi mớm thiếc từ mặt sau qua lỗ 0.8 mm cho pad tản nhiệt (EPAD, GND). Datasheet: MSL 3, reflow một lần đỉnh 235–250 °C nếu dùng khí nóng/reflow. Kiểm K-09 sau khi hàn.
- **TPS63900 (WSON-10, pad tản nhiệt)**: stencil hoặc kem mỏng; khí nóng 300–330 °C; kiểm cầu thiếc giữa các chân 0.5 mm bằng kính lúp.
- **SHT40 (U5)**: không có pad giữa (footprint theo datasheet SHT4x). Reflow đỉnh 260 °C; sửa tay tối đa 350 °C trong 5 s; **không rửa bằng cồn sau khi đã hàn**; hơi dung môi, băng keo, keo dán gần cảm biến làm trôi số đo ẩm (Sensirion *Handling Instructions*). Để ổn định ở điều kiện phòng trước khi so đo.
- **Dây pin**: hai lỗ BT1 ở mép phải, mỗi lỗ ngang một đầu pin: pad **vuông = +** ở góc dưới phải (ngay dưới F1), pad tròn = − ở góc trên phải. Dây ngắn (vài mm) từ tiếp điểm + (đầu dưới, tiếp điểm phẳng) và tiếp điểm − (đầu trên, lò xo) của vỏ vào lỗ ngay cạnh nó, hoặc hàn thẳng chân của tiếp điểm; không kéo dây sang mép trái (vùng ăng-ten); cố định dây trong vỏ. Kiểm K-01 trước khi lắp pin lần đầu.
- **Không lắp**: J1 (5 pad trần ở mặt sau: TX, RX, GND, 3V3, BOOT) và các test pad. Nạp qua J1 bằng dây hàn hoặc kim pogo (README, mục "Nạp firmware").
- Không có nút RST: reset bằng cách chập TP4 (EN, mặt sau) xuống GND.
- Lắp ngược cực không làm hỏng mạch (Q1 chặn) nhưng thiết bị không chạy. Chỉ dùng pin CR123A 3 V sơ cấp; **không dùng pin sạc 16340/RCR123A** (3.7–4.2 V) và không sạc.

## 6. Cấp nguồn lần đầu

Theo đúng thứ tự `docs/test_plan.md` mục A **trước khi** nối pin: kiểm ngắn mạch, tháo R21, cấp nguồn bench có giới hạn dòng vào TP VBAT, đo VOUT, kiểm chống ngược cực và dòng ngược, kiểm cực dây pin (K-01). Chỉ hàn lại R21 và nối pin khi các bước đó đạt. **Không bao giờ cấp nguồn bench hay 3V3 của mạch nạp khi pin đang nối vào bo.**

## 7. Link đo dòng

| Link | Dòng đo được | Cách dùng |
|---|---|---|
| R1 (0R 0805, sau cầu chì F1) | dòng pin | tháo R1, nối máy đo dòng giữa TP5 (IBAT, phía cầu chì) và TP1 (VBAT) ở mặt sau; hàn lại R1 sau khi đo (bo không chạy khi thiếu R1) |
| R21 (0R 0805) | dòng tải 3V3 (module, SHT40, LED, supervisor) | tháo R21, hàn hai dây từ hai pad tới máy đo dòng; đây là điểm đo dòng ngủ |

Khi đo dòng ngủ: tháo mạch nạp khỏi J1 (nhất là pad 3V3), tắt LED nếu cần (`config set led 0`).
