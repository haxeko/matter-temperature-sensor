# Vỏ treo tường cho TH-SENSOR-H2W-123 (pin CR123A đứng bên phải mạch)

> **Vỏ này vẽ cho bo Rev A (24.8 × 37.3 mm, ăng-ten hướng lên, lỗ dây pin ở mép trái). Nó không lắp được bo Rev B hay Rev C.** File board hiện tại là **Rev C** (25.5 × 42.0 mm tính cả ăng-ten và lưỡi cảm biến, module xoay 90°, ăng-ten nhô khỏi mép trái và bên dưới nó không có bo (dải 6 mm bên trái để trống tới lưỡi SHT40), lỗ dây pin ở mép phải ngang hai đầu pin (+ góc dưới, − góc trên); pin Ø17 nằm cạnh bo, mép phải bo luồn 0.5 mm dưới phần cong của pin, pin giữ bằng **tiếp điểm riêng của vỏ** ⇒ khung 42 × 42 mm; `docs/decisions.md` D37, D38, D39), nên chạy lại `gen_enclosure.py` lúc này không cho ra vỏ đúng; cần vẽ lại cho Rev C cùng hai tiếp điểm pin. Bản Rev A của board: commit `eeb2ddb`.

**Trạng thái: chưa in thử, chưa lắp thử.** Kích thước lấy từ file board (`hardware/wroom123/kicad/th_sensor_h2w123.kicad_pcb`) và datasheet. Mô hình giả của bo, module và pin không va chạm với vỏ (`enclosure_report.json`: 0 mm³ giao nhau). Cần in thử một bộ để chỉnh khe hở.

![Nhìn trước](renders/cover_front.png)

## Hình dạng

- **Bên phải là phần pin tròn** (từ 2026-12-02, theo yêu cầu "cho pin sang bên phải"; bản trước pin ở bên trái, xem lịch sử git commit `87d7b33`). Pin CR123A đứng dọc, trục song song với cạnh dài của bo. Vỏ ôm pin bằng một mặt trụ bán kính 10.7 mm.
- **Bên trái là phần mạch, thấp xuống theo chiều cao mạch.** Phần này dày 11.8 mm, đủ cho bo, module và 0.55 mm khe hở. Bo giữ nguyên hướng (ăng-ten lên trên, SW1 và lưỡi SHT40 ở dưới), vì linh kiện chỉ nằm ở một mặt nên không lật được.
- Bên nào đặt pin do thông số `CELL_RIGHT` trong `gen_enclosure.py` quyết định.
- **Chuyển tiếp giữa hai phần** là đường cong lõm bán kính 10 mm, tiếp tuyến với cả mặt trụ lẫn mặt phẳng nên không có gờ.
- **Bo tròn cạnh:**
  - cạnh trước phía mạch (bên trái): R5;
  - mọi cạnh của mặt trên và mặt dưới: R2.5;
  - hai cạnh dọc phía sau (áp vào tường): R0.6.

![Biên dạng nhìn từ trên xuống, mặt tường ở trên](renders/top_profile.png)

| | mm |
|---|---|
| Rộng × cao (nhìn từ trước) | 48.5 × 52.3 |
| Dày phần pin / phần mạch | 22.3 / 11.8 |
| Thành vỏ / mặt trên-dưới / tấm đế | 1.8 / 2.0 / 2.5 |
| Khe lắp giữa vỏ và đế | 0.2 |

## Hai chi tiết in

| File | Chi tiết |
|---|---|
| `th_sensor_h2w123_base.step` / `.stl` | **Đế** (bắt vít lên tường); xem chi tiết dưới bảng |
| `th_sensor_h2w123_cover.step` / `.stl` | **Vỏ trước**; xem chi tiết dưới bảng |
| `th_sensor_h2w123_enclosure_assembly.step` | Bản lắp ghép kèm mô hình giả của PCB, module và pin, để xem trong CAD |
| `gen_enclosure.py` | Script CadQuery sinh toàn bộ file; thông số ở đầu file |
| `renders/*.png` | Ảnh xem trước |

**Đế** gồm:
- **Ổ pin:** hai khối đầu, mỗi khối có khe cắm tấm tiếp điểm (rộng 10.6 × dày 0.9 mm, mở về phía trước) và cửa sổ chừa 1 mm gờ hai bên. Dấu "+" ở khối dưới, "−" ở khối trên. Hai yên đỡ thân pin.
- **Rãnh dây** chìm trong tấm đế, chạy từ hai khe tiếp điểm (bên phải) chéo qua phía sau bo tới hai lỗ BT1 ở mép trái bo.
- **Đỡ bo:** gờ đỡ cao 2 mm dưới mép bo (bo không có lỗ vít), và gờ chặn hai bên.
- **Lỗ vít:** hai trụ có lỗ mồi cho vít M2; hai lỗ bắt tường M3 đầu côn, nằm sau bo.

**Vỏ trước** gồm:
- **Nút bấm SW1:** một lưỡi gà dẻo trên mặt dưới, có núm chạm vào cần bấm (nút bấm cạnh nhô 0.5 mm khỏi mép bo).
- **Cửa sổ LED:** một điểm mỏng còn 0.5 mm, Ø3, ngay trên D3. Nhựa trắng hoặc trong mờ sẽ thấy đèn.
- **Khe thông gió cho SHT40:** 3 khe ở mặt dưới và 3 khe ở mặt trước, sát lưỡi cảm biến.
- **Ba đệm ép bo** từ phía trước: một trên vỏ module, một ở dải trống mép trái bo, một ở góc dưới phải bo. Mỗi đệm cách bề mặt bên dưới 0.2 mm.
- Hai lỗ vít có hốc đầu vít ở mặt dưới.

![Mặt dưới: nút bấm, khe thông gió, vít](renders/cover_bottom.png)
![Đế với bo và pin (mô hình giả)](renders/base_with_pcb_cell.png)
![Lắp ghép, vỏ kéo ra](renders/exploded.png)

## Vật tư thêm

| Món | SL | Ghi chú |
|---|---|---|
| Tấm tiếp điểm pin phẳng + lò xo, loại cho pin AA (tấm khoảng 10 × 10–11 mm, dày ≤ 0.8 mm) | 1 bộ | khe 10.6 × 0.9 mm; khoảng giữa hai mặt tiếp điểm 39.1 mm = pin 34.5 + tấm 0.5 + lò xo nén khoảng 4 mm. **Đo bộ tiếp điểm thật trước khi in**, đổi `CELL_BAY` nếu lò xo khác |
| Dây điện mềm AWG26–28 | 2 × ~80 mm | từ tai tiếp điểm, theo rãnh trong đế, hàn vào BT1 từ mặt sau bo |
| Vít tự ren M2 × 6 | 2 | giữ vỏ vào đế, vặn từ mặt dưới |
| Vít M3 đầu côn + tắc kê | 2 | bắt đế lên tường |
| Pin CR123A 3 V | 1 | không dùng pin sạc 16340 |

## In

- **Vật liệu:** PETG hoặc ASA, màu trắng hoặc sáng để thấy LED. Không dùng sợi pha kim loại hay carbon vì vỏ nằm sát ăng-ten. Lớp in 0.2 mm, thành 3 đường.
- **Vỏ:** đặt **mặt dưới xuống bàn in** (mặt có nút bấm, khe thông gió và lỗ vít). Mặt dưới phẳng; lưỡi gà, núm bấm và khe đều in thẳng đứng. Mặt trên thành trần, rộng khoảng 45 mm nên không bắc cầu được: **bật support kiểu cây (tree), chỉ cho phần trần bên trong**. Phía trước và mặt trụ không cần support.
- **Đế:** đặt mặt tường xuống bàn in. Rãnh dây chạy dưới hai khối pin là cầu 1.6 mm, không cần support.
- **Sau khi in:** thử nút bấm. Nếu bấm phải mạnh mới ăn, mài núm ngắn đi 0.1–0.2 mm. Nếu nút tự kích, tăng khe trong script (`plunger_y - 0.3`).

## Lắp

1. Bắt đế lên tường bằng 2 vít M3, đầu ăng-ten hướng lên.
2. Cắm tấm tiếp điểm phẳng vào khe dưới (+) và lò xo vào khe trên (−). Hàn dây vào tai tiếp điểm, đặt dây theo rãnh, luồn tới hai lỗ BT1 rồi hàn từ mặt sau bo: dây từ khe "+" vào pad vuông. Đo cực trước khi lắp pin (K-01 trong `docs/hardware.md`).
3. Đặt bo lên gờ đỡ, linh kiện quay ra ngoài, SW1 ở dưới.
4. Lắp pin: đầu "+" xuống dưới.
5. Trùm vỏ lên, vặn 2 vít M2 ở mặt dưới. Ba đệm trong vỏ giữ bo.

Thay pin: tháo 2 vít M2 ở mặt dưới, kéo vỏ ra; đế vẫn trên tường.

## Rủi ro và giả định chưa kiểm

- **Chiều cao module** lấy 3.35 mm (3.2 mm + dung sai). Nếu module thật cao hơn, đệm ép sẽ chạm: đo rồi sửa `MODULE_H`.
- **Kích thước tấm tiếp điểm và lò xo** là loại AA phổ thông. Hãng khác có thể không vừa khe hoặc không đủ lực ép.
- **Khe lắp 0.2 mm** tùy máy in; có thể phải chà nhám hoặc chỉnh `FIT`.
- **Pin nằm sát ăng-ten — rủi ro RF lớn nhất của bản này.** Module và ăng-ten ở góc trên bên phải của bo, nên khi pin ở bên phải:
  - vỏ pin kim loại chỉ cách thân module **1.6 mm** (pin bên trái: khoảng 7 mm);
  - lò xo tiếp điểm phía trên nằm ngay cạnh vùng ăng-ten, cách khoảng 1.4 mm.

  Espressif khuyên chừa ≥ 15 mm quanh ăng-ten. Tầm phủ có thể giảm rõ rệt: **CHƯA KIỂM THỬ** (K-04). So RSSI/LQI với bo trần ở cùng vị trí trước khi dùng lâu dài. Nếu kém, có hai cách: quay lại pin bên trái (`CELL_RIGHT = False`), hoặc tăng khoảng cách pin–bo (`GAP_CB`, làm vỏ rộng ra).
- **Nhiệt độ:** khe thông gió chỉ ở góc cảm biến, nên SHT40 đo khí qua khe. Độ trễ khi nhiệt độ phòng đổi và tự sưởi trong vỏ kín **chưa đo** (T-11, T-12, K-08).
- **Mức bảo vệ:** chỉ dùng trong nhà. Không chống nước, chưa đánh giá cấp IP.

## Tạo lại

```sh
python3 -m venv .venv && .venv/bin/pip install cadquery matplotlib numpy-stl
.venv/bin/python hardware/enclosure/gen_enclosure.py
```

Đã chạy với CadQuery 2.8.0 / Python 3.13 (2026-12-02). Ảnh xem trước được dựng từ file STL bằng một bộ dựng z-buffer nhỏ (không nằm trong repo).
