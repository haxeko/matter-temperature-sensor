# Kiến trúc hệ thống — TH-SENSOR-H2W-123 Rev A

Nhãn trạng thái dùng trong toàn bộ tài liệu:

- **ĐÃ XÁC MINH**: kiểm bằng công cụ (build, ERC/DRC, unit test) hoặc đọc trực tiếp từ datasheet/tài liệu gốc.
- **ƯỚC TÍNH**: tính toán hoặc mô phỏng; chưa đo.
- **CHƯA KIỂM THỬ**: chưa chạy hay đo trên thiết bị thật.

Một bo đã được làm và chạy (2026-11-30): ghép Apple Home, nhiệt độ/độ ẩm, nút, LED, phần trăm pin đúng. Chưa có phép đo dòng hay RF nào. Bố trí, kích thước và nối pin: `docs/hardware.md`.

## 1. Sơ đồ khối

```
 CR123A ── dây ── BT1 + ── F1 0.5 A ── IBAT ─ R1 0R ─ VBAT ─ Q1 AO3401A ── VIN ── U1 TPS63900 (3.3 V) ── VOUT ── R21 0R ──┬─ +3V3 ── J1 chân 4 (3V3)
 (tiếp điểm vỏ)  (lỗ hàn)   (PTC)          (đo dòng pin)      (chống ngược)  │                              │      (đo dòng │
                                                                             C1 10 µF, C2 47 µF            C4 22 µF,     │  tải)
                                                                                                            C21 47 µF
                                                                                                                          ├─ ESP32-H2-WROOM-02C-H4S (U4)
                                                                                                                          ├─ SHT40 (U5, trên lưỡi tách nhiệt)
                                                                                                                          ├─ TPS3839K33 (U3) → R22 → EN (TP4)
                                                                                                                          └─ LED (GPIO22), nút USER/BOOT (GPIO9)

 VBAT ─ R31 470k ─┬─ R32 470k ─ Q3 2N7002 ─ GND     Q3 bật bằng GPIO12; VBAT_SENSE → ADC1_CH4 (GPIO5)
                  └─ C31 22 nF ─ GND
```

## 2. Đường nguồn

| Phần tử | Vai trò | Trạng thái |
|---|---|---|
| BT1 | hai lỗ mạ hàn dây pin, mỗi lỗ ngang một đầu pin: + (pad vuông) ở góc dưới phải, − ở góc trên phải (pad GND, nối thẳng vào mặt đồng); pin CR123A nằm cạnh bo, giữ bằng tiếp điểm của vỏ | ĐÃ XÁC MINH (sơ đồ, layout); vỏ chưa vẽ cho Rev C |
| F1 BSMD1206-050-6V | cầu chì tự phục hồi ngay sau lỗ +: giới hạn dòng khi chập (CR123A cấp được 1.5 A liên tục) | ĐÃ XÁC MINH (sơ đồ); hành vi CHƯA KIỂM THỬ (K-02) |
| R1 0R 0805 | link đo dòng pin ngay sau F1: tháo R1, nối ampe kế giữa TP5 (IBAT) và TP1 (VBAT); ampe kế nằm sau cầu chì nên dây đo cũng được F1 bảo vệ | ĐÃ XÁC MINH (sơ đồ, layout) |
| Q1 AO3401A (P-MOSFET) | Chống lắp ngược pin; D phía pin, S phía VIN, G nối GND | ĐÃ XÁC MINH (sơ đồ); hành vi CHƯA KIỂM THỬ |
| C1, C2 | tụ đầu vào: 10 µF 0603 + 47 µF 0805 MLCC (~25 µF hiệu dụng ở 3 V, xấu nhất ~15 µF, ƯỚC TÍNH; Rev A: 10 µF + 2 × 100 µF, `docs/decisions.md` D36); không có tụ điện phân (pin CR123A tự cấp được xung, `docs/hardware.md` mục 2) | ĐÃ XÁC MINH (sơ đồ) |
| U1 TPS63900 | SEL = GND ⇒ VO(1) = 3.3 V từ RCFG3 16.2 kΩ (bảng 7-3); RCFG1 0 Ω (Rev C: CFG1 nối thẳng GND, không còn R2) + RCFG2 10.5 kΩ đặt giới hạn dòng vào trung bình 100 mA (bảng 7-2); EN = VIN; L1 2.2 µH | ĐÃ XÁC MINH theo bảng 7-2/7-3 SLVSET3D |
| C4 22 µF, C21 47 µF, R21 0R | tụ ra, tụ bulk của rail, link đo dòng tải | ĐÃ XÁC MINH (sơ đồ, layout) |
| U3 TPS3839K33 (2.93 V, 200 ms) → R22 → EN | Giữ ESP32-H2 ở reset khi rail < 2.93 V | ĐÃ XÁC MINH (datasheet SBVS193D) |

Rail ra: 3.3 V trực tiếp từ bộ chuyển đổi (không có diode đầu ra), trong dải 3.0–3.6 V của module.

Chống sạc ngược pin: nguồn khác duy nhất là pad 3V3 của J1 (rail +3V3), chỉ dùng khi đã tháo pin; Rev C không còn pad USB. Nếu cấp nguồn ngoài vào VBAT/VIN trong khi pin còn nối thì dòng chảy thẳng vào pin; nếu cấp vào rail thì chỉ còn bộ chuyển đổi chặn (không có đường dẫn ngược khi không đóng cắt, suy ra từ datasheet, **CHƯA KIỂM THỬ**, T-05). Quy trình: luôn tháo pin trước khi cấp nguồn bench hay nguồn 3V3 của mạch nạp.

**Năng lượng (ƯỚC TÍNH)**: theo mô hình, CR123A cấp được mọi dạng tải ở mọi trạng thái pin, kể cả −10 °C; dòng trung bình khoảng 63 µA lấy từ pin, tuổi thọ 2.3–2.6 năm (`docs/power_budget.md`).

## 3. Phần cứng khác

- **Module**: ESP32-H2-WROOM-02C-H4S (4 MB flash, ăng-ten PCB) ở góc trên trái, xoay 90°, ăng-ten nhô ra khỏi mép trái của bo (dải 6 mm bên trái để trống từ mép trên xuống tới lưỡi SHT40, bên dưới ăng-ten không có bo), feed sát mép trên (vị trí ✓ của ESP32-H2 Hardware Design Guidelines cho feed bên phải, xoay cùng bo); tự mua và hàn tay, EPAD hàn qua lỗ 0.8 mm từ mặt sau (`docs/hardware.md` mục 3). Pin nằm cạnh bo cách vùng ăng-ten 19 mm: tầm phủ CHƯA KIỂM THỬ.
- **Cảm biến**: SHT40-AD1B trên một "lưỡi" 6.6 × 5.4 mm ở góc dưới trái, tách bằng rãnh 1 mm hình chữ L, chỉ nối qua cầu 2.6 mm ở mép dưới; không đổ đồng, không via trên lưỡi; điện trở kéo lên R26/R27 phía bo chính. Footprint không có pad giữa (datasheet SHT4x). Hiệu quả cách nhiệt CHƯA KIỂM THỬ (K-08).
- **Đo điện áp pin**: cầu chia 470k/470k từ VBAT (sau F1 và R1, trước Q1), đóng bằng 2N7002 phía thấp (GPIO12), tụ giữ 22 nF tại chân ADC, τ = 5.2 ms; firmware chờ 30 ms. Số đo là điện áp pin khi chip đang thức (có tải), không phải điện áp nghỉ.
- **Thạch anh 32.768 kHz** (Epson FC-135, CL 12.5 pF) dùng cho RTC slow clock và BLE LP clock (firmware 0.6.1–0.6.5 dùng RC trong chip, trả lại ở 0.6.6, `docs/decisions.md` D34). Tụ tải 18 pF là giá trị **ƯỚC TÍNH**, chưa chỉnh (T-09).
- **Debug**: J1 (1 × 5 pad trần ở mặt sau, không lắp): TX, RX, GND, 3V3, BOOT. Pad 3V3 là rail +3V3, chỉ cấp nguồn vào đó khi đã tháo pin. Chân USB của module để hở (`docs/pinmap.md`).
- **Nút**: SW1 USER/BOOT (GPIO9, strap), loại bấm cạnh ở mép dưới. Không có nút RST: reset = chập TP4 (EN) xuống GND.
- **Điểm đo** (pad trần ở mặt sau, tên net in cạnh): TP1 VBAT, TP2 VIN, TP3 VOUT, TP4 EN, TP5 IBAT (phía cầu chì của R1, cạnh TP1 để đo dòng pin); GND và 3V3 ở J1.

## 4. Firmware

Nền tảng (ĐÃ XÁC MINH bằng build): ESP-IDF v5.5.5, `espressif/esp_matter` 1.6.0~1, `espressif/button` 4.2.1, FreeRTOS, `i2c_master`, `esp_adc` (curve fitting), NVS, power management (auto light sleep). Không dùng Arduino/ESPHome/LVGL.

```
firmware/
  main/                 app_main.cpp (khởi động), app_controller.c (luồng điều khiển), Kconfig.projbuild
  components/
    sht40/              driver I2C + giao thức (CRC-8, giải mã, retry); không bật heater khi đo
    battery/            đo điện áp cell qua ADC1 (hiệu chuẩn curve fitting), khóa PM khi đo
    board/              pin map (board_pins.h), LED, chân không dùng, bật/tắt cầu chia
    user_button/        espressif/button → nhận dạng thao tác
    matter_bridge/      data model esp_matter, ICD, cửa sổ commissioning, Power Source
    power_guard/        chống vòng reset do sụt áp (trạng thái trong NVS)
    app_config/         cấu hình người dùng trong NVS (chỉ ghi khi giá trị đổi)
    maint_console/      console bảo trì qua USB-Serial/JTAG
    app_logic/          logic thuần C, có unit test trên máy host
  test/host/            49 test, 314 kiểm tra (ĐÃ XÁC MINH: chạy trên host, 0 lỗi)
```

### 4.1 Luồng chạy

1. `app_main`: NVS → `power_guard_init` → đo pin lúc khởi động → `power_guard_check` (có thể ngủ sâu nếu cell quá yếu hoặc đang lặp reset) → board, cảm biến, nút, Matter → `app_controller_start`.
2. `app_controller` là một task duy nhất xử lý hàng đợi sự kiện: đo SHT40 mỗi `APP_MEASURE_INTERVAL_S` (mặc định 60 s), đo pin mỗi `APP_BATTERY_INTERVAL_S` (6 h), sự kiện nút, sự kiện Matter, lệnh console.
3. Giữa các lần làm việc chip ở **auto light sleep**; Thread là Sleepy End Device theo ICD SIT.

### 4.2 Data model Matter

| Endpoint | Device type | Cluster chính |
|---|---|---|
| 0 | Root Node | Basic Information, General Commissioning, Network Commissioning (Thread), ICD Management, **Power Source** (Battery + Replaceable, 1 cell CR123A / IEC CR17345, Li-MnO2, 1550 mAh) |
| 1 | Temperature Sensor | Temperature Measurement (−40.00…125.00 °C, Tolerance 0.20 °C) |
| 2 | Humidity Sensor | Relative Humidity Measurement (0…100.00 %, Tolerance 1.80 %) |

- Basic Information: **VendorName "Haxeko"** (`CONFIG_APP_VENDOR_NAME`), **ProductName "Matter Temperature Sensor"** (`CONFIG_APP_PRODUCT_NAME`), **SerialNumber = base MAC của chip** (eFuse, 12 chữ số hex viết hoa, ví dụ `404CCA123456`; esptool in là "BASE MAC"). Ba trường này do provider riêng trong `matter_bridge.cpp` trả về (`CONFIG_CUSTOM_DEVICE_INSTANCE_INFO_PROVIDER`) và ghi đè cả giá trị trong phân vùng `fctry` ở profile prod; các trường khác (VendorID, ProductID, phiên bản phần cứng, ngày sản xuất, rotating ID…) vẫn lấy từ provider mặc định (bản thường) hoặc từ `fctry` (prod). Đã thấy đúng trong Apple Home (2026-11-30).
- Gửi nhiệt/ẩm: esp_matter 1.6 phục vụ Temperature Measurement và Relative Humidity Measurement bằng đối tượng `ServerCluster` của connectedhomeip, tự giữ MeasuredValue; `attribute::update()` chỉ ghi kho thuộc tính của esp_matter nên controller không bao giờ thấy giá trị (lỗi đã gặp trên bo thật 2026-11-30: Apple Home hiện 0). `matter_bridge.cpp` gọi `SetMeasuredValue()` trên đối tượng cụm lấy từ registry của data model provider, trên luồng Matter. Giá trị gửi trước khi server đăng ký cụm bị bỏ, nên khi server sẵn sàng hoặc vừa có fabric mới, lần đo kế tiếp được gửi bất kể deadband. Power Source vẫn dùng `attribute::update()` (cụm này đọc kho thuộc tính qua AttributeAccessInterface).
- Lỗi cảm biến (CRC sai, NACK, timeout): sau `APP_SENSOR_FAIL_THRESHOLD` (3) lần liên tiếp, MeasuredValue được đặt **null**; không bao giờ phát giá trị cũ như giá trị mới.
- Deadband phát giá trị: 0.10 °C, 1.00 %RH (cấu hình được). Báo cáo tới controller do subscription và ICD quyết định.
- Offset hiệu chỉnh nhiệt/ẩm lưu NVS, **chỉ ghi khi giá trị thay đổi**.
- Power Source: BatVoltage = điện áp cell khi chip thức (có tải), BatPercentRemaining suy từ điện áp theo bảng (`battery_model.c`; từ firmware 0.6.0 cả đoạn phẳng từ 2900 mV trở lên là 100 %, dưới đó phần còn lại của đường xả được co giãn thành 100…0 %) rồi qua `battery_pct.c`: ước tính **chỉ giảm** (chỉ tăng ở lần đo đầu tiên hoặc khi phát hiện pin mới: số đo ≥ `APP_BAT_NEW_CELL_MV` và cao hơn điện áp lưu kèm ước tính ≥ `APP_BAT_NEW_CELL_RISE_MV`); muốn giảm phải có 2 lần đo liên tiếp đều thấp hơn, và chỉ giảm tới lần cao hơn trong số đó; nếu có lần đo khi SHT40 báo dưới `APP_BAT_COLD_C` (10 °C) thì cần `APP_BAT_COLD_READINGS` (4) lần, tức một ngày với chu kỳ 6 h; giá trị gửi đi làm tròn **lên** bậc `APP_BAT_PCT_STEP` (10 %). Ước tính và điện áp kèm theo lưu trong NVS (namespace `bat_pct`, chỉ ghi khi đổi; factory reset không xóa) nên reset không làm số tăng lên; kèm số phiên bản bảng (`tbl`), ước tính làm theo bảng khác bị bỏ khi khởi động. BatChargeLevel dùng ước tính chưa làm tròn; BatChargeLevel Warning khi < 20 %, Critical khi < 8 %, pin < 2.5 V hoặc số đo dưới ngưỡng "có pin" (với một pin và không có nguồn khác, đó là lỗi mạch đo). Phần trăm chỉ là chỉ báo: điện áp CR123A gần như phẳng, nên số đứng ở 100 % suốt phần lớn đời pin rồi mới giảm (`docs/hardware.md` mục 7).

### 4.3 ICD (Intermittently Connected Device)

| Tham số | Giá trị | Ghi chú |
|---|---|---|
| Chế độ | SIT (Short Idle Time) | không cần controller hỗ trợ LIT/check-in |
| Slow poll | 15 s | ví dụ icd_app dùng 5 s; 15 s là mức tối đa của SIT |
| Fast poll | 500 ms | |
| Idle mode | 300 s | |
| Active mode | 1000 ms, threshold 1000 ms | |

Ảnh hưởng tới năng lượng: `docs/power_budget.md` (ƯỚC TÍNH).

### 4.4 Nút và LED

| Thao tác (nút USER) | Hành động | LED |
|---|---|---|
| Nhấn ngắn | Đo ngay (giới hạn 1 lần / 5 s) | 1 nháy 40 ms nếu đo được, 2 × 150 ms nếu lỗi |
| Nhấn 3 lần trong 2 s | Mở cửa sổ commissioning 180 s bằng `OpenBasicCommissioningWindow` (giữ nguyên fabric; nếu đã có fabric chỉ quảng bá trên mạng, chưa có thì BLE + mạng). Nếu fabric cuối cùng đã bị gỡ sau khi ghép (BLE đã giải phóng): thiết bị **tự khởi động lại**, sau đó tự quảng bá BLE 180 s. Nhấn 3 lần khi cửa sổ đang mở: đếm lại 180 s (firmware 0.6.6) | nháy chậm 150 ms mỗi 2 s suốt lúc cửa sổ mở, kể cả cửa sổ tự mở lúc khởi động (firmware 0.6.7); 3 × 80 ms trước khi khởi động lại |
| Giữ ≥ 10 s rồi thả | Factory reset (xóa fabric, Thread, KVS, cấu hình app; không xóa `fctry`/`esp_secure_cert`) | sáng liên tục khi đủ 10 s; 8 × 60 ms khi chấp nhận |
| Giữ ≥ 60 s | Coi là kẹt nút, hủy reset | tắt |

GPIO9 cũng là chân strap BOOT: giữ SW1 trong khi chập TP4 (EN) xuống GND hoặc trong khi cấp nguồn ⇒ vào chế độ download. Đừng giữ nút trong lúc máy đang ngủ sâu hay lúc lắp pin.

### 4.5 Bảo vệ khởi động (power guard)

Reset do supervisor (EN) làm mất RAM RTC, nên trạng thái lưu trong NVS: số lần khởi động "không ổn định" và điện áp cell lần cuối. Quy tắc (`app_logic/guard_policy.c`, có unit test):
- pin < `APP_BOOT_MIN_CELL_MV` (2200 mV) ⇒ ngủ sâu, thử lại theo backoff;
- chỉ khi bật `APP_GUARD_RESET_LOOP` (mặc định **tắt** từ firmware 0.5.1; khi tắt, reset sớm chỉ được đếm và hiện trong `status`): `APP_GUARD_FREE_BOOTS` (5) lần reset sớm liên tiếp (trước khi chạy ổn định `APP_STABLE_AFTER_S` = 120 s) vẫn chạy bình thường: tháo lắp lại pin hay reset của mạch nạp trông giống hệt reset của supervisor. Lần tiếp theo ⇒ ngủ sâu theo backoff 300 s … 4 h; khởi động do nút đánh thức khỏi ngủ sâu luôn được chạy. (Với pin đồng xu của các bo trước: 2 lần / 600 s; nới từ firmware 0.3.0 vì trên bo thật guard chỉ phản ứng với việc lắp ráp);
- thay pin được nhận ra khi số đo lúc khởi động vừa ≥ `APP_GUARD_FRESH_CELL_MV` (3000 mV, vùng điện áp của pin mới) vừa cao hơn lần ghi trước ≥ `APP_GUARD_NEW_CELL_RISE_MV` (50 mV) ⇒ xóa bộ đếm. Phải đủ cả hai: chỉ "tăng" là điều pin cũ cũng làm sau khi nghỉ, chỉ "cao" là điều pin mới nhưng lạnh cho thấy ở mỗi vòng sụt áp;
- restart bằng phần mềm hoặc reset từ USB/JTAG ⇒ xóa bộ đếm;
- không có số đo, hoặc số đo < `APP_BAT_CELL_PRESENT_MV` trong khi chip đang chạy (lỗi mạch đo) ⇒ bỏ qua các quy tắc theo điện áp, không ngủ vì "pin yếu".
Trước khi ngủ sâu LED nháy chậm 3 lần (kể cả khi đã tắt LED). Nút USER đánh thức sớm. Các ngưỡng điện áp là ƯỚC TÍNH; hành vi trên phần cứng: CHƯA KIỂM THỬ.

Đo pin: số đo đầu tiên là số đo lúc khởi động (trước khi bật radio); sau đó mỗi `bat_interval` lấy hai mẫu cách nhau `APP_BAT_CONFIRM_DELAY_MS` (1.5 s) và giữ mẫu cao hơn, để một mẫu trùng xung phát không làm bật cảnh báo thay pin suốt một chu kỳ. Không đo lại lúc commissioning xong.

Factory reset: nếu Matter không khởi động được, hoặc quy trình của SDK không khởi động lại thiết bị trong 15 s, firmware tự xóa phân vùng `nvs` rồi restart (không đụng tới `fctry`/`esp_secure_cert`).

### 4.6 Profile build

| Profile | Lệnh defaults | Khác biệt |
|---|---|---|
| battery | `sdkconfig.defaults;sdkconfig.defaults.battery` | log WARN, power guard bật |
| debug | `sdkconfig.defaults;sdkconfig.defaults.debug` | log INFO, power guard tắt (nguồn bench) |
| prod (lớp phủ; build ĐÃ XÁC MINH, chạy CHƯA KIỂM THỬ) | thêm `sdkconfig.defaults.prod` | dữ liệu factory thật (DAC/PAI/CD, passcode riêng từng máy) |

OTA: Matter OTA Requestor bật từ firmware 0.6.8 (`CONFIG_ENABLE_OTA_REQUESTOR=y`; esp_matter thêm cụm OTA Software Update Requestor vào endpoint 0). Ảnh mới ghi vào slot ota_0/ota_1 còn lại rồi khởi động lại. File `.ota`: `tools/make_ota.sh <thư mục build> <file.ota>` (ota_image_tool.py của connectedhomeip; VID/PID lấy từ sdkconfig, phiên bản từ `PROJECT_VER`/`PROJECT_VER_NUMBER`; số phiên bản trong ảnh phải lớn hơn bản đang chạy). CHƯA KIỂM THỬ với OTA provider.

## 5. PCB

- Rev C: 25.5 × 42.0 mm tính cả ăng-ten và lưỡi cảm biến; mép phải của bo ăn vào dưới phần cong của pin Ø17 0.5 mm, cùng pin thành hình vuông 42 × 42 mm. **2 lớp**, FR-4 1.6 mm, linh kiện một mặt (mặt trên), 0603 trừ vài tụ 0805 và F1 1206; mặt sau chỉ có pad trần (J1, TP1–TP5) và hai lỗ dây pin. Quy tắc JLCPCB tiêu chuẩn 2 lớp, via 0.6 / 0.3 mm.
- Bố cục: module xoay 90° ở góc trên trái, ăng-ten nhô khỏi mép trái, không có bo bên dưới ăng-ten; cột LED, tụ 10 µF, thạch anh bên phải module; hàng linh kiện ở các chân dưới của module; khối bộ chuyển đổi (đầu vào ở bên phải), giám sát áp dưới đầu ra; F1, R1 (link đo dòng pin) và lỗ + của pin ở mép phải gần góc dưới, lỗ − ở góc trên phải; lưỡi SHT40 (góc dưới trái) và nút SW1 (mép dưới). Pin nằm bên phải bo, cách vùng ăng-ten 19 mm.
- Dây ở cả hai mặt, phần trống của mỗi mặt đổ GND, các mảng nối nhau qua via; hàng via GND dưới module dọc mép trái của bo.
- Khối nguồn bố trí theo ví dụ layout của datasheet TPS63900 (cuộn cảm cạnh IC, tụ vào một phía, tụ ra phía kia) và được đi dây tay; phần còn lại đi dây bằng router lưới tự viết (`hardware/scripts/router.py`).
- Kết quả kiểm tra (ĐÃ XÁC MINH bằng kicad-cli 9.0.9): ERC 0/0, DRC 0 vi phạm, 0 pad chưa nối, schematic parity 0 lỗi — `hardware/wroom123/reports/`.
