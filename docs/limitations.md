# Giới hạn đã biết và rủi ro — TH-SENSOR-H2W-123 Rev C

Đọc tài liệu này trước khi đặt sản xuất hay dùng thiết bị.

## 1. Mới có một bo chạy thử, chưa đo

Một bo do người dùng lắp đã chạy (2026-11-30, firmware 0.2.0/0.3.0): ghép Apple Home, báo nhiệt độ, độ ẩm và phần trăm pin; nút, LED, power guard phản ứng đúng (`docs/reports/firmware_review.md` mục 0). Những gì đã được kiểm (ĐÃ XÁC MINH):
- firmware build sạch cho ESP32-H2: profile battery, debug và battery + lớp phủ prod (`docs/reports/firmware_review.md` mục 6);
- chuỗi script phần cứng tái tạo schematic và board giống từng byte;
- 49 unit test / 314 kiểm tra logic thuần trên máy host, 0 lỗi (`docs/reports/host_tests.txt`);
- ERC 0 lỗi 0 cảnh báo; DRC 0 vi phạm, 0 pad chưa nối, schematic parity 0 lỗi (`hardware/wroom123/reports/`);
- pin map firmware ↔ schematic khớp (`tools/check_pinmap.py`).

Dòng tiêu thụ, tuổi thọ pin, tầm phủ RF, độ chính xác cảm biến, hành vi khi lạnh và khi pin yếu: **CHƯA KIỂM THỬ** (không có máy đo dòng).

## 2. Năng lượng (ƯỚC TÍNH)

Theo mô hình (`docs/power_budget.md`, `hardware/analysis/cr123a_study.py`):
- CR123A cấp được mọi dạng tải (poll, report, khởi động, commissioning) ở mọi trạng thái pin đã mô hình, kể cả −10 °C; rail 3V3 giữ 3.30 V;
- dòng trung bình ≈ 51.5 µA tại 3V3, ≈ 63 µA từ pin; tuổi thọ khoảng 2.3–2.6 năm;
- mô hình pin khớp theo đồ thị xả liên tục ở 20 °C của Panasonic; điện trở khi pin gần hết và khi lạnh là giả định (lấy khắt khe như pin đồng xu), không có số liệu công bố; không tính điện trở dây và tiếp điểm đế;
- đáy light sleep, điện tích một lần poll và dạng dòng khởi động lấy từ số đo của Espressif trên board khác hoặc là giả định (T-30…T-33);
- **không có tụ điện phân và không có chỗ đặt sẵn**: nếu đo thực tế cho thấy vẫn cần tụ đệm (pin hãng khác, nhiệt độ thấp, dây dài) thì phải sửa bo.

## 3. Bảo vệ pin sơ cấp

Panasonic khuyến nghị diode chặn ngược **và** điện trở bảo vệ nối tiếp khi pin lithium sơ cấp có thể bị nạp từ nguồn khác (Panasonic Lithium Handbook). Nguồn khác duy nhất trên bo là pad 3V3 của J1 (Rev C, nối thẳng rail +3V3); không có Schottky hay điện trở nối tiếp. Rủi ro nạp ngược chỉ còn khi người dùng cấp nguồn bench hay 3V3 của mạch nạp **trong khi pin vẫn nối** (tài liệu yêu cầu tháo pin trước): cấp vào TP VBAT hay VIN sẽ nạp thẳng vào pin (P-MOSFET đã mở dẫn theo cả hai chiều); cấp vào rail (VOUT/+3V3) thì chỉ còn bộ chuyển đổi chặn, vì nó không có đường dẫn ngược VOUT→VIN khi không đóng cắt (CHƯA KIỂM THỬ, T-05). Mức tuân thủ UL/IEC chưa được đánh giá.

**F1 không bảo vệ đoạn dây từ pin tới bo**: chập giữa hai dây hoặc giữa hai tiếp điểm của đế vẫn làm pin phóng hàng ampe. F1 thêm 0.15–0.7 Ω nối tiếp (số của trang JLC, chưa có datasheet đầy đủ của hãng); thời gian ngắt chưa đo (K-02).

## 4. Linh kiện và sản xuất

- **Module do người dùng tự mua và hàn** (không có trong BOM/CPL). Footprint và symbol vẽ theo datasheet v1.2; bo đầu tiên hàn được, nhưng mối hàn EPAD qua lỗ 0.8 mm chưa được kiểm có hệ thống (K-09). Miếng tản nhiệt nhỏ 2.8 × 0.55 mm không hàn được bằng mỏ.
- **Pin, đế pin và dây không thuộc bo**: không có trong BOM, chưa chọn loại cụ thể, chưa có đế thật nào được so với bản vẽ. Bo không có chỗ kẹp dây; mối hàn dây chịu lực nếu vỏ không giữ dây. Đấu ngược cực không làm hỏng mạch nhưng phải kiểm trước khi cấp điện (K-01).
- Góc xoay CPL chưa được đối chiếu với mô hình linh kiện của JLC: phải kiểm từng linh kiện có cực tính trong bản xem trước (`hardware/wroom123/production/orientation_check.md`).
- Tụ tải thạch anh 32 kHz (18 pF) là ước tính, chưa chỉnh (T-09). Firmware 0.6.1–0.6.5 dùng RC trong chip; 0.6.6 dùng lại Y1. ESP32-H2 không có watchdog thạch anh 32 kHz.
- Điện dung hiệu dụng của tụ MLCC 47 µF 6.3 V 0805 (C2, C21, Rev B) ở 3–3.3 V chưa được tra/đo: ước tính 17–21 µF mỗi tụ theo đường cong X5R điển hình (không tìm được đường cong của Samsung cho mã này). Rev B giữ ít điện tích dự trữ hơn Rev A: nếu firmware lại phát vượt mức bộ chuyển đổi cấp được (lỗi như 0.6.4), rail sụt sớm hơn (`docs/decisions.md` D36). Firmware phải từ 0.6.5, công suất ≤ +8 dBm.
- **U3 TPS3839K33DBZR không thay bằng TPS3839G33DBZR khi chưa kiểm** (người dùng hỏi ngày 2026-11-26). Theo datasheet SBVS193D hai mã chỉ khác ngưỡng: V(IT−) K33 2.857 / 2.93 / 2.974 V, hysteresis 29 mV; G33 3.003 / 3.08 / 3.126 V, hysteresis 31 mV. Vỏ SOT-23-3 (DBZ), chân, ngõ ra push-pull, trễ reset 120 / 200 / 350 ms và dòng 150 nA giống nhau; mã in trên thân K33 = PYYI, G33 = PYZI. Lắp lẫn được (không sửa bo hay firmware) nhưng G33 reset sớm hơn khoảng 0.15 V: biên tới rail 3.3 V còn khoảng 0.17 V thay vì 0.33 V (ngưỡng max). Kết luận: giữ K33; chỉ dùng G33 khi không mua được K33, kèm đo rail 3V3 bằng máy hiện sóng lúc phát và lúc commissioning (T-07 với ngưỡng 3.00–3.13 V). Tồn kho JLC của K33 (C96333): 733 lúc tra 2026-11-11, 385 lúc tra 2026-11-27; mã LCSC và tồn kho của G33 chưa tra.

## 5. Matter

- Bản build mặc định dùng dữ liệu thử nghiệm (VID 0xFFF1/PID 0x8000, passcode 20202021, DAC thử nghiệm): chỉ để phát triển và dùng thử tại nhà.
- Lớp phủ sản xuất `sdkconfig.defaults.prod` build được (ĐÃ XÁC MINH) nhưng chạy **CHƯA KIỂM THỬ**; cần dữ liệu factory riêng cho từng máy và chứng nhận Matter (ngoài phạm vi).
- Đã thử với Apple Home (một bo); chưa thử hệ sinh thái nào khác.
- **OTA**: Matter OTA Requestor bật từ firmware 0.6.8 (bản đầu tiên có OTA phải nạp bằng dây). Cần một OTA provider (Home Assistant Matter Server, chip-tool `ota-provider-app`); Apple Home không cập nhật thiết bị dùng VID thử nghiệm. Ảnh `.ota` chưa ký (chỉ có digest SHA-256), không có Secure Boot: ai gửi được ảnh qua provider đã được tin cậy thì cài được firmware. Quá trình cập nhật qua Thread chưa kiểm thử (thời gian tải, pin, khôi phục khi mất nguồn giữa chừng).
- **Secure Boot V2, Flash Encryption và NVS encryption đều tắt** trong mọi profile (kể cả lớp phủ prod). Với thiết bị thật chứa DAC và passcode riêng, cần bật và kiểm thử chúng trước khi sản xuất; việc ghi eFuse **không đảo ngược được**, nên không bật thử trên bo duy nhất.
- Mặt sau in tên sản phẩm. Sản phẩm **chưa có chứng nhận Matter**; tên và logo Matter là nhãn hiệu của CSA, dùng trên sản phẩm bán ra thường đòi hỏi chứng nhận — cần kiểm chính sách của CSA trước khi bán.
- Không có chứng nhận Matter, FCC, CE, an toàn pin nào được tuyên bố.

## 6. Cảm biến

- Hiệu quả cách nhiệt của lưỡi SHT40 và độ chính xác trên bo này chưa được đo (T-11, T-12). SHT40 cách U1 10.5 mm và L1 8.3 mm (Rev A: 14 mm); tự sưởi chưa đo (K-08).
- Thiết kế giả định gắn tường với cạnh có SW1 quay xuống đất. Vỏ cần lỗ thông khí ở cạnh dưới gần lưỡi cảm biến và một nút đẩy cho SW1; độ chính xác và thời gian đáp ứng ở tư thế này chưa đo (K-07).
- Heater chỉ chạy bằng lệnh bảo trì; không có quy trình tự động chống ngưng tụ.

## 7. Đo pin

- **Phần trăm pin không cho biết dung lượng ở đoạn phẳng**: đường xả CR123A phẳng (khoảng 2.92 V từ vài phần trăm tới quá nửa dung lượng), bảng điện áp → phần trăm đọc từ một đồ thị 20 mA. Từ firmware 0.6.0 cả đoạn phẳng (≥ 2900 mV) hiện 100 %, nên một pin đã dùng gần hai phần ba vẫn hiện 100 %; dưới 2900 mV số giảm theo phần còn lại của đồ thị, co giãn thành 100…0 %. Chỉ mức Warning/Critical ở cuối đời pin có ý nghĩa; các ngưỡng 20 % (khoảng 2560 mV) / 8 % / 2500 mV / 2200 mV là ƯỚC TÍNH (K-05). Pin lạnh đọc thấp hơn.
- Từ firmware 0.5.1 power guard không còn chặn vòng reset (`APP_GUARD_RESET_LOOP=n`): nếu bo có lỗi phần cứng làm nó reset liên tục khi pin còn tốt (mối hàn, bộ chuyển đổi, supervisor), thiết bị sẽ khởi động lại mãi và làm cạn pin thay vì ngủ. Dấu hiệu: mất kết nối, số "unstable boots" trong `status` tăng dần. Mô hình không thấy vòng reset nào do pin CR123A gây ra (ƯỚC TÍNH).
- Sai số ADC và dòng rò đầu vào trên cầu chia chưa được đo (T-13).
- Mỗi lần đo lấy hai mẫu cách nhau 1.5 s và giữ mẫu cao hơn. Cách này lọc được một xung phát đơn lẻ, không lọc được tải kéo dài hơn 1.5 s (commissioning, tìm lại mạng); chưa kiểm trên phần cứng (T-16e).

## 8. PCB và RF

- **Rev C chưa được làm và chưa đo**: pin nằm cạnh mép phải, cách vùng ăng-ten 19 mm (Espressif khuyên ≥ 15 mm) nhưng chỉ cách thân module 5 mm (Rev B: 8 mm). Ăng-ten nhô ra khỏi mép trái của bo, bên dưới nó không có bo (FR-4 gần nhất phía dưới là lưỡi cảm biến, cách 17.8 mm); vỏ và tường vẫn có thể kéo lệch tần số cộng hưởng. Tầm phủ thật chưa đo (K-04). Ăng-ten nằm ngang khi gắn tường (SW1 quay xuống).
- **Cách hiểu yêu cầu bố trí chưa được người dùng xác nhận lại**: pin ngoài bo, nối bằng dây; bo Rev C 25.5 × 42.0 mm, pin bên phải; SHT40 ở góc dưới trái; J1 và test pad ở mặt sau (`docs/decisions.md` D25, D37, D38).
- **Khung 42 × 42 mm** là bo 25.5 mm luồn 0.5 mm dưới phần cong của pin Ø17 (ở đó mặt pin cao hơn đường thấp nhất của pin 5.6 mm; đáy bo không được cao hơn đường thấp nhất của pin quá khoảng 2 mm), chưa tính thành vỏ và chưa có vỏ thật: vỏ có tiếp điểm riêng cho Rev C chưa vẽ; `hardware/enclosure/` vẫn là vỏ của Rev A, không lắp được Rev B/C. Chiều dài pin 34.5 mm để 7.5 mm cho hai tiếp điểm và lò xo.
- **Đo dòng pin phải tháo R1**: R1 0 Ω nằm sau F1; tháo R1, nối ampe kế giữa TP5 (IBAT) và TP1 (VBAT), đo xong hàn lại. Thang µA của đồng hồ vạn năng có điện trở shunt lớn, sẽ làm sụt áp ở xung 100 mA (chip reset); nên dùng PPK2, Joulescope hoặc µCurrent.
- **Không còn pad USB**: chỉ nạp và xem log qua UART0. Bản `battery` để console ở USB-Serial/JTAG (dùng chung với Rev A/B), nên trên Rev C console bảo trì (`status`, `config`, `xtal32k`) chỉ có ở bản `uartlog`.
- **Bo 2 lớp**: mặt GND bị dây cắt thành nhiều mảng nối với nhau qua via (đồng GND phủ 54 % mặt trên, 70 % mặt dưới). Đường hồi dòng của bộ chuyển đổi và của module dài hơn so với bo 4 lớp; ảnh hưởng tới nhiễu, dòng ngủ và tầm phủ chưa đo (K-04, K-06).
- **J1 và test pad ở mặt sau**: nạp firmware và đo đều phải lật bo; khi bo đã gắn tường thì không tới được. Pad trần mang điện áp pin và 3.3 V nằm ở mặt áp vào tường: cần vỏ hoặc lớp cách điện. J1 là pad trần: không cắm header được. Pad 3V3 của J1 chỉ được cấp nguồn khi đã tháo pin (nạp ngược qua đầu ra TPS63900 đang tắt: CHƯA KIỂM THỬ, K-10).
- **Không có nút RST**: reset cần chập TP4 (EN) xuống GND hoặc tháo/lắp pin. SW1 bấm cạnh chỉ cao 1.35 mm, núm nhô 0.5 mm khỏi mép bo: dễ bấm nhầm khi cầm bo trần.
- Layout sinh bằng script và router tự viết; các đường dài ở mặt sau vạch tay (`docs/hardware.md` mục 10). Kết quả đạt DRC.
- 24 ký hiệu linh kiện mặt trên chỉ có trên lớp Fab (`assembly_top.pdf`). Chữ silkscreen 0.8 mm, nhỏ hơn mức JLC khuyến nghị.
- Render 3D không có mô hình của module; các linh kiện khác là footprint trần nếu gói mô hình 3D của KiCad không có trong môi trường sinh file.

## 9. Công cụ

- Tái tạo phần cứng cần KiCad 9 (pcbnew Python) với thư viện chuẩn; máy làm việc hiện tại không có KiCad, nên các thay đổi script ngày 2026-11-30 (bỏ các bo khác) chỉ được kiểm bằng cách import `design.py` và sinh netlist, chưa chạy lại toàn bộ chuỗi.
- `design.py` vẫn còn các nhánh mã của các bo đã bỏ (không chạy tới được: script từ chối mọi `TH_VARIANT` khác `wroom123`); để nguyên vì không kiểm được việc xoá chúng khi không có KiCad.
- Vùng đổ đồng được KiCad tính lại trong script sau khi ghi file cuối cùng, nên DRC kiểm đúng vùng đồng nằm trong file; kicad-cli 9.0.9 không có tùy chọn `--refill-zones`.

## 10. Điểm còn mở

- GPIO9 vừa là nút USER vừa là chân strap BOOT: giữ nút khi cấp nguồn/reset ⇒ vào chế độ download, thiết bị đứng yên tới lần reset sau.
- Datasheet WROOM-02C không nhất quán về mạch RC trên EN trong module: đo điện trở EN–3V3 trên module thật trước khi quyết định giữ hay bỏ R22/C25.
- Firmware: kết quả publish không được đưa ngược về chính sách báo cáo; mã hoá flash chưa bật, OTA chưa kiểm thử (mục 5). Các điểm khác của bản đánh giá firmware: `docs/reports/firmware_review.md` mục 3.
- `gen_reports.py` không xóa báo cáo cũ khi một bước lỗi.
