# TH-SENSOR-H2W-123 — nhiệt ẩm kế Matter over Thread (ESP32-H2-WROOM-02C, 1 × CR123A)

Firmware và phần cứng cho một nhiệt ẩm kế không màn hình:

- module **ESP32-H2-WROOM-02C-H4S** (4 MB flash, ăng-ten PCB; người dùng tự mua và hàn, không có trong BOM JLC), **Matter over Thread** (Sleepy End Device, ICD SIT), BLE chỉ dùng khi commissioning;
- cảm biến **SHT40-AD1B** trên một "lưỡi" PCB tách nhiệt ở góc dưới, đo mỗi 60 s;
- nguồn **1 × CR123A** (1550 mAh) nằm **bên phải bo**, giữ bằng tiếp điểm của vỏ, xa ăng-ten và cảm biến, nối bằng hai dây; bo + pin vuông **42 × 42 mm**: cầu chì tự phục hồi, P-MOSFET chống ngược cực, buck-boost TPS63900 ra 3.3 V;
- một nút USER/BOOT bấm cạnh, một LED; nạp/debug và test pad là pad trần ở mặt sau.

Bo **Rev C 25.5 × 42.0 mm** tính cả ăng-ten và lưỡi cảm biến (ăng-ten nhô ra khỏi mép trái của bo, bên dưới nó không có bo), **2 lớp**, KiCad 9, sinh hoàn toàn bằng script trong `hardware/scripts/`. Firmware dùng ESP-IDF thuần (ESP-Matter chính thức, FreeRTOS, `i2c_master`, ADC có hiệu chuẩn, NVS, power management). Mô tả phần cứng đầy đủ: `docs/hardware.md`. Rev C (2026-12-03, sửa 2026-12-04) thay Rev B: bo + pin thành hình vuông 42 × 42 mm, J1 một hàng BOOT/3V3/GND/RX/TX (không còn pad USB), bỏ R2, link đo dòng pin R1 nằm sau cầu chì với pad đo IBAT; chưa đặt làm (`docs/decisions.md` D37, D38). Rev B (commit `efb9e81`) đã thay Rev A: hai tụ 47 µF 0805, module xoay 90°, pin bên phải. Rev A (bo đang chạy của người dùng) còn trong lịch sử git, commit `eeb2ddb` (`docs/decisions.md` D36).

Repo từng có thêm ba bo khác (TH-SENSOR-H2 Rev B với ESP32-H2-MINI-1 và pin CR2450, bo chip rời H2C, bo WROOM-02C chạy CR2450); chúng đã bị bỏ ngày 2026-11-30 theo yêu cầu, chỉ còn trong lịch sử git (`docs/decisions.md` D28).

## Trạng thái — đọc trước

Nhãn dùng trong toàn bộ repo: **ĐÃ XÁC MINH** (kiểm bằng công cụ hoặc đọc từ tài liệu gốc), **ƯỚC TÍNH** (tính toán/mô phỏng), **CHƯA KIỂM THỬ**.

| Hạng mục | Trạng thái | Bằng chứng |
|---|---|---|
| Firmware build: `battery`, `debug`, `battery` + `prod` | ĐÃ XÁC MINH (ESP-IDF v5.5.5, 0 cảnh báo trong mã dự án) | `docs/reports/firmware_review.md` mục 6, `firmware/CHANGELOG.md` |
| Unit test logic thuần trên host | ĐÃ XÁC MINH: 49 test, 314 kiểm tra, 0 lỗi | `docs/reports/host_tests.txt` |
| Firmware trên bo thật | một bo Rev A (2026-11-30, firmware 0.2.0/0.3.0): ghép Apple Home, nhiệt độ/độ ẩm, nút, LED, phần trăm pin đúng | `docs/reports/firmware_review.md` mục 0 |
| ERC schematic; DRC + parity | ĐÃ XÁC MINH: 0 lỗi, 0 cảnh báo; 0 vi phạm, 0 pad chưa nối, 0 lỗi parity | `hardware/wroom123/reports/` |
| Pin map firmware ↔ schematic | ĐÃ XÁC MINH | `tools/check_pinmap.py`, `docs/pinmap.md` |
| Gerber, drill, BOM, CPL (định dạng JLC) | ĐÃ XÁC MINH là sinh được từ board (Rev C) | `hardware/wroom123/production/` |
| Bo Rev C | **chưa đặt làm, chưa lắp** | `docs/decisions.md` D37 |
| Khả năng cấp xung của pin, tuổi thọ 2.3–2.6 năm | ƯỚC TÍNH (mô hình khớp theo đồ thị datasheet) | `docs/power_budget.md`, `hardware/analysis/results/cr123a_summary.md` |
| Dòng ngủ, dòng trung bình, tầm phủ (Rev C: pin cách vùng ăng-ten 19 mm, không có bo dưới ăng-ten), độ chính xác cảm biến trên bo | **CHƯA KIỂM THỬ** | `docs/test_plan.md`, `docs/hardware.md` mục 9 |
| OTA | Matter OTA Requestor bật từ firmware 0.6.8; file `.ota` tạo bằng `tools/make_ota.sh`. **CHƯA KIỂM THỬ** với OTA provider. Apple Home không cập nhật thiết bị VID thử nghiệm | `firmware/CHANGELOG.md` |
| Chứng nhận (Matter, FCC/CE, an toàn pin) | **không tuyên bố** | |

## Cảnh báo chính

1. **Dữ liệu Matter thử nghiệm**: bản build mặc định dùng VID 0xFFF1 / PID 0x8000, passcode 20202021, discriminator 3840, DAC thử nghiệm — chỉ để phát triển và dùng thử tại nhà, không bao giờ bán thiết bị như vậy (`docs/commissioning.md` mục 5).
2. **Không giả định** mọi hệ sinh thái chấp nhận firmware tự build này. Đã thử: Apple Home (cảnh báo phụ kiện chưa chứng nhận). Cách thử trung lập: `chip-tool` + OpenThread Border Router (`docs/commissioning.md`).
3. **Chỉ dùng pin CR123A 3 V sơ cấp**: không dùng pin sạc 16340/RCR123A (3.7–4.2 V), không sạc. **Không bao giờ cấp nguồn bench hay 3V3 của mạch nạp khi pin đang nối vào bo** — bo không có diode chặn, nguồn ngoài sẽ nạp ngược vào pin (`docs/limitations.md` mục 3).
4. Rev A: pin đặt sát bo chỉ cách module khoảng 7 mm (Espressif khuyên ≥ 15 mm quanh ăng-ten); nếu tầm phủ kém, đặt đế pin xa bo hơn. Rev B/C đặt pin bên phải, cách vùng ăng-ten khoảng 22 mm / 19 mm. Tầm phủ của các bản này: **CHƯA KIỂM THỬ** (`docs/hardware.md` mục 5).
5. **Không bao giờ sao chép** toàn bộ flash/NVS, Thread dataset hay thông tin xác thực giữa các thiết bị.

## Sơ đồ khối

```
CR123A ─ dây ─ BT1 (+) ─ F1 0.5 A ─ IBAT ─ R1 0R ─ VBAT ─ Q1 AO3401A ─ VIN ─ U1 TPS63900 (3.3 V) ─ VOUT ─ R21 0R ─ +3V3
(ngoài bo)                             (đo dòng pin)     (chống ngược)  │                        │      (đo dòng tải)
                                                                 10 µF + 47 µF               22 µF + 47 µF

+3V3 ─┬─ U4 ESP32-H2-WROOM-02C-H4S ── I2C (GPIO10/11) ── U5 SHT40 (trên lưỡi tách nhiệt)
      ├─ U3 TPS3839K33 (2.93 V) ─ R22 ─ EN ── TP4
      └─ LED (GPIO22), SW1 USER/BOOT (GPIO9), J1 debug (TX, RX, GND, 3V3, BOOT)
VBAT ─ 470k/470k (2N7002 đóng bằng GPIO12) ─ ADC1_CH4 (GPIO5)
```

Chi tiết và lý do chọn kiến trúc: `docs/architecture.md`, `docs/hardware.md`, `docs/decisions.md`.

## Cấu trúc repo

```
firmware/                    dự án ESP-IDF (target esp32h2)
  main/                      app_main.cpp, app_controller.c, Kconfig.projbuild
  components/                sht40, battery, board, user_button, matter_bridge,
                             power_guard, app_config, maint_console, app_logic
  test/host/                 unit test chạy trên máy host
  sdkconfig.defaults(.battery|.debug|.prod), partitions.csv, dependencies.lock, CHANGELOG.md
hardware/
  scripts/                   design.py (BOM + netlist nguồn), gen_schematic.py, gen_pcb_wroom123.py,
                             gen_pcb.py (thư viện hàm dùng chung), router.py, gen_project.py,
                             gen_reports.py, gen_production.py
  wroom123/                  kicad/, production/ (Gerber, BOM/CPL JLC), reports/ (ERC, DRC), renders/
  analysis/                  cr123a_study.py (+ power_model.py: mô hình bộ chuyển đổi và tải dùng chung)
  enclosure/                 vỏ treo tường in 3D (đế + vỏ, STEP/STL, CadQuery), pin CR123A đứng bên phải mạch
tools/                       check_pinmap.py, jlc_lookup.py
docs/                        tài liệu thiết kế (danh sách bên dưới), docs/reports/
```

## Firmware

### Phiên bản firmware

Số phiên bản nằm ở một chỗ duy nhất: `PROJECT_VER` / `PROJECT_VER_NUMBER` trong `firmware/CMakeLists.txt` (hiện 0.6.7 / 607). Nó hiện trong app Home ở mục "Firmware" (Matter SoftwareVersionString), trong lệnh console `status`, và trong tên file giao cho người dùng (`th_sensor_h2w123_<profile>_v<phiên bản>_merged.bin`). Tăng số cho mỗi bản build đưa ra ngoài (`PROJECT_VER_NUMBER` = major × 10000 + minor × 100 + patch, luôn tăng) và ghi vào `firmware/CHANGELOG.md`.

### Khóa phiên bản

| Thành phần | Phiên bản | Khóa ở đâu |
|---|---|---|
| ESP-IDF | v5.5.5 (toolchain riscv32-esp-elf GCC 14.2.0) | `firmware/main/idf_component.yml` (`idf: ==5.5.5`) |
| espressif/esp_matter | 1.6.0~1 | `idf_component.yml` (`==`), phiên bản + hash đầy đủ trong `firmware/dependencies.lock` |
| espressif/button | 4.2.1 | như trên |
| KiCad | 9.0.9 (phần cứng) | `docs/sources.md` |

Đổi bất kỳ phiên bản nào ở trên là một thay đổi thiết kế: build lại mọi cấu hình và chạy lại unit test.

### Cài toolchain

```sh
git clone -b v5.5.5 --recursive https://github.com/espressif/esp-idf.git ~/esp/esp-idf-v5.5.5
cd ~/esp/esp-idf-v5.5.5 && ./install.sh esp32h2
```

Component manager tự tải `espressif/esp_matter`, `espressif/button` và các phụ thuộc theo `firmware/dependencies.lock` ở lần build đầu (cần mạng).

### Build

```sh
. ~/esp/esp-idf-v5.5.5/export.sh
cd firmware
P=battery                                    # hoặc: debug
idf.py -B build_$P -D SDKCONFIG=build_$P/sdkconfig \
       -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.$P" build
```

| Profile | Dùng khi | Khác biệt |
|---|---|---|
| `battery` | dùng hằng ngày | log WARN, power guard bật |
| `debug` | bring-up, tìm lỗi | log INFO, power guard tắt |
| `battery` + `uartlog` | chẩn đoán bằng mạch USB-TTL (trên Rev C: cách duy nhất để có log và console) | như `battery`, nhưng log INFO và console ra UART0 (J1 chân 1 TX, 115200), LED nháy 1 lần mỗi lần khởi động |
| `prod` (lớp phủ thêm sau `battery`) | sản xuất, cần dữ liệu factory riêng từng máy | build được; chạy CHƯA KIỂM THỬ — `docs/commissioning.md` mục 5 |

Build không chọn profile (`idf.py build`, chỉ `sdkconfig.defaults`) cho ra cấu hình giống `battery`. Các tham số theo pin CR123A (bảng phần trăm, ngưỡng, power guard) là mặc định trong `firmware/main/Kconfig.projbuild` (`docs/hardware.md` mục 7).

### Nạp firmware

J1 là 5 pad trần ở mặt sau thành một hàng (bước 2.54 mm), từ mép trên xuống: **TX** (pad vuông), **RX**, **GND**, **3V3**, **BOOT**; tên in cạnh từng pad. Rev C không còn pad USB (Rev A/B: 2 × 3 pad có D+/D−, nạp được qua USB-Serial/JTAG).

- **Nguồn khi nạp**: hoặc bo chạy bằng pin và **để hở pad 3V3**; hoặc **tháo pin** rồi nối 3.3 V của mạch USB-TTL vào pad 3V3 (rail +3V3; mạch nạp cần cấp được ≥ 150 mA khi radio chạy). Không bao giờ nối pad 3V3 khi pin đang lắp.
- **UART0 qua mạch USB-TTL 3.3 V** (TX TTL → RX bo, RX TTL → TX bo, GND): nối BOOT xuống GND (hoặc giữ USER) trong khi cấp nguồn hay chập TP4/EN xuống GND rồi thả, bỏ BOOT sau ~1 s, rồi `esptool.py --chip esp32h2 -p <cổng> -b 115200 --before no_reset --after no_reset write_flash 0x0 th_sensor_h2w123_battery_v<phiên bản>_merged.bin`; xong thì reset (chập TP4/EN) hoặc cấp nguồn lại để chạy. Bản `battery` để log và console ở USB-Serial/JTAG (không có trên Rev C); muốn xem log qua UART0 thì nạp bản `uartlog`.
- File gộp (`*_merged.bin`, địa chỉ 0x0) xoá cả NVS (ghép Matter); để giữ ghép, nạp các file rời: `0x0 bootloader.bin 0xc000 partition-table.bin 0x1d000 ota_data_initial.bin 0x20000 th_sensor.bin`.
- Trên thiết bị đã có dữ liệu factory, **không** chạy `idf.py erase-flash` (xoá luôn `fctry` và `esp_secure_cert`).

### Nút và LED

| Thao tác nút USER | Hành động | LED |
|---|---|---|
| Nhấn ngắn | đo ngay và gửi lên Matter (tối đa 1 lần / 5 s) | 1 nháy ngắn nếu đo được, 2 nháy dài nếu cảm biến lỗi |
| Nhấn 3 lần trong 2 s | mở cửa sổ commissioning 180 s, **giữ nguyên các fabric**; nếu thiết bị đã bị gỡ khỏi mọi ứng dụng thì tự khởi động lại rồi quảng bá BLE 180 s. Nhấn 3 lần khi cửa sổ đang mở: đếm lại 180 s | **nháy chậm** (150 ms mỗi 2 s) suốt lúc cửa sổ mở, tắt khi ghép xong hoặc hết giờ |
| Giữ ≥ 10 s rồi thả | factory reset (fabric, Thread, cấu hình app; không xoá dữ liệu factory, phần trăm pin và bộ đếm của power guard) | sáng liên tục khi đủ 10 s, 8 nháy khi chấp nhận |
| Giữ ≥ 60 s | coi là kẹt nút, không reset | tắt |

**3 nháy chậm rồi tắt hẳn** ngay sau khi lắp pin hoặc reset: power guard cho máy ngủ sâu 5 phút … 4 giờ vì pin đo được < 2.2 V lúc khởi động: thay pin. Từ firmware 0.5.1 tháo lắp pin bao nhiêu lần cũng không làm máy ngủ (0.3.0–0.5.0: ngủ sau 6 lần khởi động liên tiếp chưa chạy được 2 phút). **Nhấn nhanh USER để đánh thức**; đừng giữ nút trong lúc máy ngủ hay lúc lắp pin (GPIO9 cũng là chân BOOT). Không có nút RST: reset bằng cách chập TP4 (EN) xuống GND.

Chi tiết: `docs/architecture.md` mục 4.4–4.5.

### Console bảo trì (USB-Serial/JTAG)

`status` (phiên bản firmware, cảm biến, pin, Matter/Thread, power guard, heap), `measure`, `battery`, `config` / `config set <key> <value>` (khoá: `temp_offset`, `rh_offset` (đơn vị 0.01), `meas_interval`, `bat_interval`, `temp_deadband`, `rh_deadband`, `led`, `tx_power`; chỉ ghi NVS khi giá trị đổi), `xtal32k` / `xtal32k out <0-4>` (đo thạch anh 32 kHz Y1, T-09), `heater <20|110> <100|1000>` (xung heater để bảo trì; phép đo thường không bao giờ bật heater), `window`, `factory_reset confirm`, `reboot`. Khi USB đang nối, chip không vào light sleep (có chủ đích): rút USB khi đo dòng ngủ.

### Ghép Matter (tóm tắt)

1. Apple Home: thêm phụ kiện bằng mã QR/mã ghép của dữ liệu thử nghiệm (passcode 20202021, discriminator 3840), chấp nhận cảnh báo phụ kiện chưa chứng nhận. Cần một Thread Border Router (HomePod mini / Apple TV 4K).
2. Thiết bị chưa có fabric quảng bá BLE 180 s sau khi khởi động; quá thời gian thì nhấn USER 3 lần.
3. Với `chip-tool`: `chip-tool pairing ble-thread 1 hex:<dataset> 20202021 3840`, rồi đọc `temperaturemeasurement measured-value 1 1`, `relativehumiditymeasurement measured-value 1 2`, `powersource bat-voltage 1 0`.

Chi tiết, xử lý sự cố, dữ liệu sản xuất: `docs/commissioning.md`.

### Unit test trên host

```sh
cmake -S firmware/test/host -B build/host-tests
cmake --build build/host-tests
ctest --test-dir build/host-tests --output-on-failure
```

## Phần cứng

Cần: KiCad **9.0** có module Python `pcbnew` và `kicad-cli` (đã dùng 9.0.9), Python 3 với numpy. Thư viện chuẩn của KiCad đọc từ `/usr/share/kicad/`; symbol và footprint của module WROOM-02C do `gen_schematic.py` vẽ theo datasheet.

Tái tạo toàn bộ, theo thứ tự (chạy từ gốc repo):

```sh
python3 hardware/scripts/gen_schematic.py      # schematic, thư viện dự án, kiểm parity với design.py
python3 hardware/scripts/gen_pcb_wroom123.py   # đặt linh kiện, đi dây F.Cu + B.Cu, đổ GND, silkscreen
python3 hardware/scripts/gen_project.py        # .kicad_pro: luật thiết kế JLC 2 lớp, net class
python3 hardware/scripts/gen_reports.py        # ERC, DRC + parity, PDF/SVG/3D
python3 hardware/scripts/gen_production.py     # Gerber, drill, BOM, CPL, bản vẽ lắp ráp
python3 tools/check_pinmap.py                  # board_pins.h ↔ netlist
python3 hardware/analysis/cr123a_study.py      # mô hình nguồn (~1 phút)
```

Bring-up, đo dòng và tiêu chí đạt: `docs/test_plan.md`, `docs/hardware.md` mục 9. Tra lại tồn kho JLC trước khi đặt: `python3 tools/jlc_lookup.py --json <mã LCSC…>` (endpoint không chính thức của trang jlcpcb.com/parts).

## Tài liệu

| File | Nội dung |
|---|---|
| `docs/hardware.md` | bo H2W-123: trạng thái, vì sao CR123A, module WROOM-02C và cách hàn tay, kích thước, bố trí, nối pin và cầu chì, sản xuất, kiểm thử bổ sung K-01…K-11 |
| `docs/architecture.md` | sơ đồ khối, đường nguồn, firmware, data model Matter, ICD, nút/LED, power guard |
| `docs/pinmap.md` | bảng chân module ↔ GPIO ↔ net (sinh bằng `check_pinmap.py --markdown`), J1 |
| `docs/power_budget.md` | ngân sách dòng, tuổi thọ, mô phỏng xung với CR123A |
| `docs/decisions.md` | các quyết định thiết kế và lý do (D1–D28; các mục cũ mô tả cả những bo đã bỏ) |
| `docs/commissioning.md` | ghép Matter, cửa sổ commissioning, factory reset, dữ liệu sản xuất |
| `docs/assembly.md` | file sản xuất, kiểm tra preview JLC, lắp tay, link đo dòng |
| `docs/test_plan.md` | kế hoạch bring-up và kiểm thử T-01…T-42 |
| `docs/limitations.md` | giới hạn và rủi ro đã biết |
| `docs/sources.md` | datasheet, tài liệu và phiên bản công cụ đã dùng |
| `docs/reports/` | review firmware, báo cáo build, kết quả unit test |
| `hardware/wroom123/reports/` | ERC, DRC, routing log |
| `hardware/enclosure/README.md` | vỏ in 3D: kích thước, vật tư, cách in và lắp (chưa in thử) |

## Giấy phép

Chưa chọn giấy phép cho dự án (quyết định của chủ repo).
