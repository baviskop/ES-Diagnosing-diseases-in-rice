# Hệ chuyên gia lai chẩn đoán bệnh cây lúa

Ứng dụng desktop (Python, Experta, Tkinter) xây dựng theo mô hình **Hybrid Expert System** kết hợp **Hệ luật suy diễn tiến 4 tầng (Rule-Based Forward Chaining)**, **Hệ số chắc chắn MYCIN (Certainty Factor)** và **Logic mờ Mamdani (Fuzzy Logic)**. Cơ sở tri thức gồm **18 kết luận** (14 bệnh nấm/vi khuẩn/virus và 4 rối loạn phi sinh học), tách biệt hoàn toàn trong `data/diseases.json`.

## Cài đặt và chạy

Cần Python 3.10 trở lên và Tkinter.

```bash
pip install -r requirements.txt
python main.py
```

Trên Ubuntu/Debian, nếu báo thiếu `_tkinter`:

```bash
sudo apt install python3-tk
```

Python 3.10+ bỏ `collections.Mapping`. `engine.py` và `main.py` đã gán tương thích trước khi nạp Experta.

## Chạy bộ kiểm thử tự động

```bash
python tests/test_cases.py
```

Bộ kiểm thử gồm 17 nhóm test bao phủ toàn bộ 18 bệnh, toán học MYCIN CF, Logic mờ Mamdani, quy tắc cứng chặn mâu thuẫn sinh học & an toàn BVTV, đồng nhiễm, hỏi phân biệt động và toàn vẹn cơ sở tri thức.

## Kiến trúc Hệ chuyên gia lai

### 1. Suy diễn tiến 4 tầng (`engine.py`)
- **Tầng 1 (Quy tắc cứng mâu thuẫn & Ngữ cảnh — `salience 100..90`)**:
  - Tự động phát hiện và loại bỏ triệu chứng mâu thuẫn sinh học (ví dụ: lúa giai đoạn *Mạ / Đẻ nhánh* chưa trỗ bông thì loại bỏ triệu chứng cổ bông/hạt bằng `retract` và sinh cảnh báo `CanhBaoMauThuan`).
  - Tự suy diễn trạng thái `khong_co_vet` nếu người dùng không ghi nhận vết bệnh định hình trên lá/bẹ.
  - Suy diễn các fact trung gian `BoiCanh` (môi trường nấm, vi khuẩn, môi giới virus, áp lực đất/rễ).
- **Tầng 2 (Giả thuyết nhóm tác nhân — `salience 82..80`)**:
  - Suy diễn fact trung gian `NghiNhom` (*Nấm / Vi khuẩn / Virus / Phi sinh học*) kèm CF nhóm.
- **Tầng 3 (Ứng viên bệnh, MYCIN CF & Luật tách cặp — `salience 70..50`)**:
  - Quy tắc cứng bắt buộc (`required` và `required_any`) chạy trực tiếp trong Experta để kích hoạt `UngVien`.
  - Bằng chứng ủng hộ/loại trừ, cầu nối mờ `FuzzyFact` và 15 luật tách cặp `TACH_*` chỉ chạy cho các ứng viên hợp lệ.
  - Hỗ trợ nhận diện **đồng nhiễm** khi từ 2 bệnh khác nhóm tác nhân cùng thỏa mãn đầy đủ điều kiện bắt buộc.
- **Tầng 4 (Tổng hợp MYCIN CF & Quy tắc cứng an toàn — `salience 30..18`)**:
  - Kết hợp độ tin cậy theo công thức MYCIN chuẩn:
    - Cùng dương: $CF = CF_1 + CF_2(1 - CF_1)$
    - Cùng âm: $CF = CF_1 + CF_2(1 + CF_1)$
    - Trái dấu: $CF = (CF_1 + CF_2) / (1 - \min(|CF_1|, |CF_2|))$
  - Chỉ hiển thị tối đa 3 kết luận đạt ngưỡng `CF >= 0.50`.
  - Kích hoạt các **Hard Rules an toàn BVTV** (cấm thuốc nấm cho virus/vi khuẩn/phi sinh học, cảnh báo đạo ôn lá giai đoạn làm đòng dễ lên cổ bông, bắt buộc ngưng đạm khi thừa đạm, bắt buộc trừ rầy môi giới).

### 2. Hệ suy diễn Logic mờ Mamdani (`fuzzy.py`)
- **4 biến đầu vào mờ**: Tỷ lệ cây/lá bị hại (0–100%), Tốc độ lây lan (0–10), Độ ẩm tán lúa (40–100%), Mật độ rầy nâu (0–30 con/khóm) dùng hàm thuộc hình thang (`trapmf`) và tam giác (`trimf`).
- **Suy diễn MIN–MAX & Giải mờ Trọng tâm (Centroid)** ra 2 chỉ số:
  - **Mức độ nghiêm trọng (0–100)**: Nhẹ / Trung bình / Nặng / Rất nặng.
  - **Nguy cơ bùng phát dịch (0–100)**: Thấp / Trung bình / Cao.
- **Liên kết hai chiều (Hybrid)**: Các biến mờ vượt ngưỡng (như Độ ẩm cao, Mật độ rầy dày) tự nạp `FuzzyFact` vào Experta để bổ trợ CF, đồng thời kết quả giải mờ điều chỉnh trực tiếp ngưỡng hành động cho từng nhóm bệnh.

### 3. Song ngữ Việt – Anh, Hỏi đáp thích ứng & Giải thích thân thiện (`main.py`, `i18n.py`, `questions.py`)
- **Chuyển đổi ngôn ngữ tức thì (`Tiếng Việt | English`)**: Nút chuyển ngay trên thanh tiêu đề giúp đổi trọn vẹn giao diện, 59 triệu chứng, 18 bệnh, đánh giá mờ và giải thích mà không làm mất lựa chọn hiện tại.
- **Hiển thị thân thiện**: Ẩn mặc định toàn bộ mã luật kỹ thuật (`T4_HARD_*`, `DAO_ON_LA__req_*`, `FM_*`) bằng mô tả tiếng Việt/Anh tự nhiên; có tùy chọn nhỏ *"Hiện mã quy tắc kỹ thuật"* ở góc mục giải thích để bật khi cần trình bày kỹ thuật/bảo vệ đồ án.
- **Bỏ qua thông minh**: Chọn giai đoạn *Mạ* hoặc *Đẻ nhánh* sẽ tự bỏ qua bước *Bông và hạt*.
- **Hỏi phân biệt động**: Khi 2 bệnh bám sát điểm nhau hoặc chưa đủ điều kiện cứng, hệ thống tự chọn 1–4 triệu chứng then chốt còn thiếu để xác minh nhanh.
- **Giải thích 3 chiều**: Lý do đặt câu hỏi ngay trên từng bước, truy vết 4 bước suy luận kèm diễn biến độ tin cậy, và đối chiếu lý do loại trừ các bệnh dễ nhầm.

## Ảnh minh họa các bước hỏi

Các lựa chọn triệu chứng trên lá, thân, rễ, bông, ruộng gồm 59 ảnh trong `data/options/<mã>.png` do `draw_options.py` sinh. Muốn thay bằng ảnh chụp thật, đặt file `.jpg`/`.jpeg` cùng tên mã vào `data/options/`.

```bash
python draw_options.py   # vẽ lại toàn bộ 59 ảnh minh họa lựa chọn
```
