# Review firmware — TH-SENSOR-H2W-123 (CR123A), 2026-11-30

Nhãn như toàn repo: **ĐÃ XÁC MINH** (kiểm bằng công cụ hoặc đọc mã nguồn/tài liệu gốc), **ƯỚC TÍNH**, **CHƯA KIỂM THỬ**.

## 0. Phạm vi

| Mục | Giá trị |
|---|---|
| Repo / nhánh | `haxeko/matter-temperature-sensor`. Review trên firmware 0.3.0 (commit `02fa7f4` của nhánh `claude/dreamy-ritchie-frfad1`, vì nhánh mặc định chưa có các thay đổi ngày 2026-11-29/30); phần sửa ở nhánh `review/fixes` |
| Thiết bị | bo H2W-123: ESP32-H2-WROOM-02C-H4S (flash 4 MB trong vỏ chip), Matter over Thread, Apple Home |
| Cảm biến | SHT40-AD1B, I2C 0x44, SDA GPIO10, SCL GPIO11, kéo lên 10 kΩ ngoài (R26/R27) |
| Pin / đo pin | 1 × CR123A; cầu chia 470 kΩ / 470 kΩ có công tắc 2N7002 phía thấp (Q3, GPIO12), ADC1_CH4 (GPIO5) |
| Nút / LED | USER/BOOT GPIO9 (kéo lên 10 kΩ R23; factory reset, cửa sổ ghép, đo ngay); LED GPIO22 |
| Mục tiêu | đo mỗi 60 s (mặc định `APP_MEASURE_INTERVAL_S`); đề bài không ghi mục tiêu dòng/tuổi thọ, nên dùng ước tính của repo (mục 4) |

Skill "esp-idf-matter" không có trong phiên làm việc; đã dùng skill ESP32 có sẵn (tài liệu chung, phần ESP32-H2 rất ngắn, script kiểm pin map không hỗ trợ H2), còn lại đối chiếu trực tiếp mã nguồn ESP-IDF v5.5.5, esp_matter 1.6.0~1 và connectedhomeip trong `managed_components/`.

Trên bo thật (ngày 2026-11-30, firmware 0.2.0/0.3.0): ghép được với Apple Home, nhiệt độ và độ ẩm hiện đúng, nút và LED đúng, pin báo 80 %. Chưa có phép đo dòng nào.

## 1. Tổng quan dự án (bước 1)

- **Phiên bản**: ESP-IDF v5.5.5; `espressif/esp_matter` 1.6.0~1; `espressif/button` 4.2.1 (khoá trong `firmware/dependencies.lock`); target `esp32h2`.
- **Cấu trúc**: `main/` (`app_main.cpp` khởi động, `app_controller.c` điều phối, `Kconfig.projbuild`); `components/`: `board` (GPIO, LED task), `sht40` (driver + giao thức thuần C), `battery` (ADC), `user_button`, `matter_bridge` (data model, sự kiện Matter), `power_guard`, `app_config` (NVS), `maint_console`, `app_logic` (logic thuần C có unit test trên host: chính sách báo cáo, bảng pin, % pin, cử chỉ nút, guard).
- **Luồng khởi động** (`app_main.cpp`): NVS → trạng thái power guard → GPIO → cấu hình → power management → đo pin trước khi bật radio → quyết định của guard (có thể ngủ sâu) → kiểm tra SHT40 → controller → nút → `mb_init`/`mb_start` (Matter) → task controller → console.
- **Task**: `app_ctrl` (ưu tiên 4, stack 4 KB) chờ trên hàng đợi tới mốc đo kế tiếp; `led` (3, 2 KB); REPL console (4 KB); task Matter/OpenThread/BLE của SDK.
- **Timer/callback**: timer một lần của bộ nhận cử chỉ nút (chỉ khi đang có cử chỉ); timer quét 5 ms của component button chỉ chạy khi nút đang bấm (power-save); callback nút và sự kiện Matter chỉ đẩy sự kiện vào hàng đợi; cập nhật thuộc tính chạy trên luồng Matter qua `SystemLayer().ScheduleLambda()`.
- **Build trơn** (`idf.py set-target esp32h2 && idf.py build`, chỉ `sdkconfig.defaults`): ĐÃ XÁC MINH 0 lỗi, 0 cảnh báo trong mã dự án; 2 cảnh báo Kconfig của esp_matter (`SEC_CERT_DAC_PROVIDER`, đã ghi trong `firmware_build.md`) in ở cả bước set-target và build. Ảnh app 0x1985F0, slot còn 15 %. Bản build này nhận log INFO và log OpenThread INFO (mục M2).

## 2. Kết quả theo checklist (bước 2)

| # | Mục | Kết luận | Bằng chứng |
|---|---|---|---|
| 1 | Thread, ICD | ✓ MTD; esp_matter đặt **Sleepy End Device** khi bật ICD server. ICD SIT: slow poll 15 s (mức tối đa của SIT), fast poll 500 ms, active mode 1 s, threshold 1 s, idle mode 300 s. Không dùng LIT (chưa xác minh controller hỗ trợ; xem mục 4). Subscription được lưu và tự khôi phục sau reset | `sdkconfig.defaults` (ICD, `OPENTHREAD_MTD`); `esp_matter_core.cpp:294`; `CONFIG_ENABLE_PERSIST_SUBSCRIPTIONS=y` |
| 2 | Power management | ✓ `PM_ENABLE`, tickless idle, `light_sleep_enable` (`app_main.cpp:33`); tắt nguồn ngoại vi, CPU, flash trong light sleep; `ESP_PHY_MAC_BB_PD`, `IEEE802154_SLEEP_ENABLE`, `BT_LE_SLEEP_ENABLE`; xung RTC từ thạch anh 32.768 kHz ngoài (có log khi rơi về RC nội). Không có vòng polling hay `vTaskDelay` ngắn lặp lại. PM lock chỉ giữ khi LED nháy, 30 ms đo pin và khi USB đang cắm. Console USB-Serial/JTAG không tốn thêm khi ngủ: ESP-IDF tắt pad và clock USJ trước light sleep trên H2 | `sleep_modes.c:734`, `usb_serial_jtag_connection_monitor.c` (tick hook, không timer), `board.c`, `battery.c` |
| 3 | BLE | ✓ `USE_BLE_ONLY_FOR_COMMISSIONING`, giải phóng BLE sau khi ghép (`kBLEDeinitialized`), TX +3 dBm | `sdkconfig.defaults`, `matter_bridge.cpp` |
| 4 | Driver SHT40 | ✓ `driver/i2c_master.h`; lệnh 0xFD; chờ 9 ms bằng `vTaskDelay` (datasheet: tối đa 8.3 ms) rồi đọc lại tối đa 3 lần nếu cảm biến NACK; CRC-8 0x31/0xFF; timeout 20 ms; khi lỗi: reset bus + soft reset 0x94, đo lại một lần; công thức đúng, RH kẹp 0–100 %; heater không bao giờ bật khi đo; không dùng pull-up nội | `sht40.c`, `sht40_proto.c`, unit test |
| 5 | Data model Matter | ✓ (sau sửa C1) Temperature Measurement int16 0.01 °C, Min −40.00 / Max 125.00, Tolerance 0.20; Relative Humidity uint16 0.01 %, 0–100.00, Tolerance 1.80; Power Source feature Battery + Replaceable: BatVoltage mV, BatPercentRemaining 0–200, BatChargeLevel, BatReplacementNeeded, BatIECDesignation, BatCapacity, EndpointList. Cập nhật trên luồng Matter: `ScheduleLambda` an toàn từ mọi ngữ cảnh, không gọi từ ISR. Deadband 0.10 °C / 1.00 %RH | `matter_bridge.cpp`, `SystemLayer.h:203`, `report_policy.c` |
| 6 | Đo pin | ✓ cầu chia có công tắc (không rò liên tục; R35 1 MΩ giữ công tắc tắt khi reset/ngủ); `adc_cali` curve fitting; 8 mẫu, 2 lần đo cách 1.5 s lấy lần cao; mỗi 6 h; bảng CR123A + ước tính chỉ giảm | `battery.c`, `battery_model.c`, `battery_pct.c` |
| 7 | Độ bền | ⚠ watchdog không reset (M1); `ESP_ERROR_CHECK` lúc khởi động (L4). ✓ mất Thread do OpenThread tự attach lại; NVS chỉ ghi khi giá trị đổi; nút đánh thức được từ light sleep (`gpio_wakeup_enable` + ext1, `gpio_hold`) và deep sleep (ext1) | `button_gpio.c`, `power_guard.c`, `app_config.c` |
| 8 | Bảo mật, sản xuất | ⚠ DAC và dữ liệu ghép thử nghiệm (H2); OTA Requestor tắt (M3); Secure Boot/Flash Encryption tắt (M4). ✓ bảng phân vùng đã có 2 slot OTA 1.875 MB và `otadata` | `sdkconfig.defaults*`, `partitions.csv` |
| 9 | Chất lượng code | ✓ module rõ, logic thuần C tách khỏi ESP-IDF và có 48 unit test, cấu hình qua Kconfig, hằng có tên; vài lỗi nhỏ (L1, L2, L5) | |

## 3. Bảng vấn đề

| Mức độ | File:dòng | Vấn đề | Ảnh hưởng | Cách sửa | Trạng thái |
|---|---|---|---|---|---|
| **Critical** | `components/matter_bridge/matter_bridge.cpp` (`mb_publish_temperature/humidity`, bản 0.1.x) | Ghi MeasuredValue bằng `attribute::update()`, nhưng esp_matter 1.6 phục vụ hai cụm này bằng đối tượng `ServerCluster` tự giữ giá trị | Đúng chuẩn Matter / chức năng: controller luôn đọc null, Apple Home hiện 0 (gặp trên bo thật) | Gọi `SetMeasuredValue()` trên đối tượng cụm lấy từ registry; ép gửi lần đo đầu sau khi server sẵn sàng / có fabric mới | **Đã sửa** `afa92e5` (0.2.0), đã thấy đúng trên bo thật |
| **High** | `main/Kconfig.projbuild` (`APP_GUARD_FREE_BOOTS`, `APP_STABLE_AFTER_S`, bản 0.2.0) | Power guard bắt ngủ sâu sau 2 lần khởi động chưa "ổn định" 10 phút | Độ ổn định: tháo lắp pin / cắm rút mạch nạp khi lắp ráp làm máy ngủ 5 phút–4 giờ và mất kết nối HomeKit (gặp trên bo thật) | Bo CR123A: 5 lần, ổn định sau 120 s; giữ quy tắc pin < 2.2 V | **Đã sửa** `02fa7f4` (0.3.0) |
| **High** (khi làm sản phẩm) | `sdkconfig.defaults` (không đặt DAC provider ⇒ `CONFIG_EXAMPLE_DAC_PROVIDER=y` trong sdkconfig); `sdkconfig.defaults.prod` | Profile `battery`/`debug` dùng DAC thử nghiệm, VID 0xFFF1 / PID 0x8000, passcode 20202021, discriminator 3840; lớp `prod` chưa chạy thử | Bảo mật / chứng nhận: passcode công khai, ai trong tầm BLE lúc cửa sổ ghép mở cũng ghép được; không thể chứng nhận Matter | Sinh dữ liệu riêng từng máy bằng `esp-matter-mfg-tool`, nạp `fctry` + `esp_secure_cert`, build với lớp `prod`; cần VID/DAC thật (thành viên CSA) | Ghi nhận — không sửa bằng code được; chấp nhận được cho dùng thử tại nhà |
| Medium | `firmware/sdkconfig.defaults` (thiếu; sdkconfig: `# CONFIG_ESP_TASK_WDT_PANIC is not set`) | Task watchdog chỉ in cảnh báo, không reset | Độ ổn định / pin: một task treo làm thiết bị im lặng (hoặc thức liên tục) tới khi tháo pin | `CONFIG_ESP_TASK_WDT_PANIC=y`, timeout 10 s; power guard chặn vòng reset | **Đã sửa** `7c80994` |
| Medium | `firmware/sdkconfig.defaults`, `sdkconfig.defaults.battery:5–8` | Mức log thực địa chỉ nằm trong profile `battery`; `idf.py build` không chọn profile cho log INFO + OpenThread INFO + bootloader INFO | Pin: bản build trơn thức lâu hơn mà không có gì báo đó là bản debug | Chuyển WARN / CRIT vào `sdkconfig.defaults`, profile `debug` nâng lên | **Đã sửa** `74d0ff7` |
| Medium | `firmware/sdkconfig.defaults:73` | `CONFIG_ENABLE_OTA_REQUESTOR=n` | Bảo trì: cập nhật firmware phải mở vỏ và nạp qua TTL/USB; bảng phân vùng đã sẵn sàng | Bật OTA Requestor sau khi thử với một OTA Provider (chip-tool `ota-provider-app` hoặc Home Assistant); Apple Home chỉ cập nhật thiết bị có VID thật trên DCL | Ghi nhận — cần thử nghiệm trước khi bật |
| Medium (khi làm sản phẩm) | `docs/limitations.md` mục 5 | Secure Boot V2, Flash Encryption, NVS encryption tắt | Bảo mật: khoá DAC và thông tin fabric/Thread đọc được từ flash | Bật và kiểm thử trên bo thử (ghi eFuse không đảo ngược) | Ghi nhận |
| Low | `main/app_controller.c:534` (0.3.0) | `EV_RESCHEDULE` không làm gì | Chức năng: đổi `meas_interval` / `bat_interval` ngắn hơn qua console chỉ có hiệu lực sau mốc cũ (tới 1 h / 24 h) | Kéo mốc đo/đo pin về sớm hơn khi chu kỳ mới ngắn hơn | **Đã sửa** `de04743` |
| Low | `main/app_controller.c:504` (0.3.0) | Kẹp thời gian chờ ở 86 400 000 ms, nhưng `pdMS_TO_TICKS()` nhân 32 bit, tràn khi > 4 294 967 ms ở 1 kHz | Tiềm ẩn: hiện không xảy ra (mốc kế tiếp ≤ 1 h) nhưng sẽ sai nếu nới dải Kconfig | Kẹp 1 h + `_Static_assert` | **Đã sửa** `de04743` |
| Low | `main/app_main.cpp:64, 87, 109` | `ESP_ERROR_CHECK` trên `board_init`, `app_controller_init`, `app_controller_start` | Độ ổn định: chỉ hỏng khi hết bộ nhớ lúc khởi động, khi đó reboot lặp; profile `battery` có guard chặn, `debug` thì không | Giữ nguyên (lỗi này không thể chạy tiếp một cách có ích) | Ghi nhận |
| Low | `components/user_button/user_button.c:92`, `components/sht40/sht40.c:44` | Chú thích ghi sai linh kiện (R4, R7/R8) | Bảo trì | R23, R26/R27 | **Đã sửa** `cebd3eb` |
| — | `components/matter_bridge/matter_bridge.cpp:387, 407, 431` | Bỏ qua giá trị trả về của `ScheduleLambda()` | Đã kiểm, **không phải lỗi**: không định nghĩa `CALLER_HANDLES_CRITICAL_FAILURE` nên lỗi ⇒ `SuccessOrDie` (khởi động lại), không mất giá trị âm thầm; hàng đợi 40 sự kiện, firmware dùng vài sự kiện mỗi lần đo | — | Không sửa |

## 4. Dòng tiêu thụ (ƯỚC TÍNH — chưa đo trên bo này)

Giả định (chi tiết `docs/power_budget.md` mục 1–2, `hardware/analysis/results/cr123a_summary.md`): đáy light sleep 27 µA (số Espressif đo cho ICD trên ESP32-H2, board khác); 0.25 mC mỗi lần poll Thread ở +5 dBm; 1.42 mC mỗi report + 1 s active mode, 1 report / 5 phút; đo SHT40 mỗi 60 s; đo pin mỗi 6 h; TPS63900 hiệu suất 0.9; không có tụ điện phân; Apple Home giữ subscription.

| | Rail 3V3 | Lấy từ CR123A | Tuổi thọ 1550 mAh (dùng được 85 / 90 / 95 %) |
|---|---|---|---|
| Hiện tại (0.3.0) | 51.5 µA (đáy 27 + poll 16.7 + report 4.7 + đo 1.6 + MLE/SRP 1.0 + rò 0.5) | ≈ 63 µA | 2.32 / 2.45 / 2.59 năm |
| Sau sửa (0.4.0) | 51.5 µA — các sửa chữa là độ bền và cấu hình, không đổi dòng của bản `battery` | ≈ 63 µA | như trên |

Tiết kiệm thêm còn có thể (chưa áp dụng vì đổi hành vi, cần quyết định):

| Biện pháp | Tiết kiệm (rail 3V3) | Đánh đổi |
|---|---|---|
| ICD LIT, poll 60 s thay vì 15 s | −12.5 µA | controller phải hỗ trợ LIT và check-in; Apple Home chưa được kiểm |
| Deadband 0.20 °C / 2 %RH (nếu report giảm từ 1/5 phút xuống 1/10 phút) | −2.4 µA | số trên app đổi thưa hơn |
| Công suất phát Thread +5 → 0 dBm | ≈ −1 µA | tầm phủ giảm |
| Đo mỗi 120 s | −0.7 µA | phản ứng chậm hơn |

LIT + deadband: ≈ 36.6 µA tại 3V3, ≈ 45 µA từ pin, ≈ 3.4–3.7 năm (ƯỚC TÍNH). Mọi con số trên cần đo bằng máy đo dòng lấy mẫu nhanh (`docs/test_plan.md` T-30…T-39) trước khi tin.

## 5. Sửa trên nhánh `review/fixes` (bước 4)

| Commit | Nội dung |
|---|---|
| `7c80994` | M1: task watchdog panic + khởi động lại, 10 s |
| `74d0ff7` | M2: mức log thực địa trong `sdkconfig.defaults` |
| `de04743` | L1 + L2: áp chu kỳ mới ngay; kẹp thời gian chờ 1 h |
| `cebd3eb` | L5: sửa chú thích linh kiện |
| (commit phiên bản) | firmware 0.4.0 / 400, CHANGELOG, báo cáo này |

## 6. Kiểm tra sau sửa

Build sạch (`sdkconfig` của từng thư mục build được tạo lại từ defaults), ESP-IDF v5.5.5, cùng máy 4 nhân. ĐÃ XÁC MINH:

| Cấu hình | Kết quả | Cảnh báo trong mã dự án | Kiểm cấu hình | Ảnh app (slot 0x1E0000) |
|---|---|---|---|---|
| `battery` + `cr123a` | exit 0 | 0 | WDT panic 10 s, log WARN, OpenThread CRIT, bootloader WARN, guard 5 lần | 0x188FC0 (trống 18 %) |
| `debug` + `cr123a` | exit 0 | 0 | WDT panic 10 s, log INFO, OpenThread NOTE, bootloader INFO, guard tắt | 0x195850 (trống 16 %) |
| `battery` + `prod` | exit 0 | 0 (1 cảnh báo đã biết trong connectedhomeip, `BLEManagerImpl.cpp:1949`) | WDT panic 10 s, guard 2 lần (mặc định CR2450 của 0.4.0) | 0x18C6A0 (trống 17 %) |
| không profile (`sdkconfig.defaults`) | exit 0 | 0 | log WARN, OpenThread CRIT, bootloader WARN (trước sửa: INFO / INFO / INFO) | 0x188FC0 (trống 18 %) |

Cả bốn: 2 cảnh báo Kconfig của esp_matter (`SEC_CERT_DAC_PROVIDER`) như trước; chuỗi phiên bản "0.4.0" có trong ảnh. Unit test trên host: 48 test, 308 kiểm tra, 0 lỗi. Chạy trên bo thật: **CHƯA KIỂM THỬ** cho 0.4.0.

### 6.1. Firmware 0.5.0 (2026-11-30, chỉ bo CR123A)

Sau khi bỏ các bo khác (`docs/decisions.md` D28): không còn lớp `cr123a`, các giá trị của nó là mặc định. Build sạch (xoá thư mục build, `sdkconfig` tạo lại từ defaults), ESP-IDF v5.5.5. ĐÃ XÁC MINH:

| Cấu hình | Kết quả | Cảnh báo trong mã dự án | Kiểm cấu hình | Ảnh app (slot 0x1E0000) |
|---|---|---|---|---|
| `battery` | exit 0 | 0 | Warning 20 %, Critical 8 %, pin mới ≥ 2950 mV, radio ≥ 2200 mV, guard 5 lần / 120 s, WDT panic, log WARN, OpenThread CRIT, bootloader WARN | 0x188F70 (trống 18 %) |
| `debug` | exit 0 | 0 | cùng ngưỡng pin; guard tắt, log INFO, OpenThread NOTE, bootloader INFO | 0x195800 (trống 16 %) |
| `battery` + `prod` | exit 0 | 0 (1 cảnh báo đã biết trong connectedhomeip, `BLEManagerImpl.cpp:1949`) | guard 5 lần, WDT panic, factory data provider bật | 0x18C640 (trống 17 %) |

Ngoài ra chỉ có 2 cảnh báo Kconfig của esp_matter (`SEC_CERT_DAC_PROVIDER`) như trước. Chuỗi "0.5.0" và "CR17345" có trong ảnh. Unit test trên host: 47 test, 294 kiểm tra, 0 lỗi. Chạy 0.5.0 trên bo thật: **CHƯA KIỂM THỬ** (hành vi giống 0.4.0 build với lớp `cr123a`).
