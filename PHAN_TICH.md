# Phân tích và thiết kế: minigame Shopee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1 (Ghi lượt tham gia)** | `text` (`str` chuyển thành `int` trong `0..999999`, chấp nhận `000003`, khoảng trắng hai đầu). | `Đã ghi lượt của <MÃ 6 chữ số>. Tổng <n> lượt.` | Mã âm, vượt `999999`, có chữ hoặc rỗng: `Lỗi: Mã người dùng phải là số từ 0 đến 999999` |
| **2 (Danh sách người chơi)** | `sub_choice` (`str`: `"1"` hoặc `"2"`). | `<k> người chơi: <tối đa 10 mã đầu, mỗi mã 6 chữ số>` (giữ đúng thứ tự lượt đầu tiên). | - Menu phụ sai: `Lựa chọn không hợp lệ.`<br>- Danh sách rỗng: `0 người chơi: ` (hàm trả `[]`).<br>- Mã `0` và `999999`: xử lý bình thường. |
| **3 (Số lượt của một người)** | `text` (`str` mã người dùng `0..999999`). | `<MÃ 6 chữ số> đã lắc <số lượt> lượt.` | Mã không hợp lệ: `Lỗi: Mã người dùng phải là số từ 0 đến 999999`; mã hợp lệ nhưng chưa lắc: `0 lượt`. |
| **4 (Đo so sánh hai giải pháp)** | Không cần nhập thêm. | Bảng 3 dòng ứng với $n = 2.000, 4.000, 8.000$: `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)`. | Không có bẫy nhập liệu. |
| **5 (Thoát) & Menu chính** | `choice` (`str`: `"1"`..`"5"`). | Chọn `"5"`: `Đã khóa minigame. Tạm biệt!` và thoát. | Nhập ngoài `"1"`..`"5"`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `turns = make_turns()` (8 lượt mẫu).
2. Vào vòng lặp `while True`:
   - In menu chính qua `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - `choice == "1"`: gọi `_add_menu(turns)` $\rightarrow$ `add_turn(turns, text)`, bắt `ValueError` in `Lỗi: <thông báo>`.
   - `choice == "2"`: gọi `_players_menu(turns)` $\rightarrow$ chọn giải pháp `1` (`unique_v1`) hoặc `2` (`unique_v2`), in số người chơi và tối đa 10 mã đầu (6 chữ số).
   - `choice == "3"`: gọi `_count_menu(turns)` $\rightarrow$ kiểm tra mã qua `parse_user_id(text)`, đếm bằng `count_turns(turns, user_id)`.
   - `choice == "4"`: gọi `_benchmark_menu()` $\rightarrow$ chạy `benchmark((2000, 4000, 8000))` và in bảng.
   - `choice == "5"`: in `Đã khóa minigame. Tạm biệt!` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Hai giải pháp

### Giải pháp 1 (`unique_v1` — Dò tuyến tính trên `result`)

- **Ý tưởng**: Tạo list `result = []`. Duyệt từng mã `t` trong `turns`; kiểm tra `if t not in result:` (dò tuần tự từ đầu `result` đến cuối) rồi `result.append(t)`. Giữ nguyên `turns` và đúng thứ tự lượt đầu tiên.
- **Minh họa trên 8 lượt mẫu `[100245, 532001, 100245, 777777, 532001, 100245, 3, 888120]`**:
  - `100245`: chưa có $\rightarrow$ `[100245]`
  - `532001`: chưa có $\rightarrow$ `[100245, 532001]`
  - `100245`: đã có (dừng ở ô 0) $\rightarrow$ bỏ qua
  - `777777`: chưa có $\rightarrow$ `[100245, 532001, 777777]`
  - `532001`: đã có (gặp ở ô 1) $\rightarrow$ bỏ qua
  - `100245`: đã có (gặp ở ô 0) $\rightarrow$ bỏ qua
  - `3`: chưa có $\rightarrow$ `[100245, 532001, 777777, 3]`
  - `888120`: chưa có $\rightarrow$ `[100245, 532001, 777777, 3, 888120]`
- **Mã giả**:

```text
HÀM unique_v1(turns):
    result = []
    VỚI MỖI t TRONG turns:
        NẾU t KHÔNG TRONG result:
            result.append(t)
    TRẢ VỀ result
```

- **Trường hợp xấu nhất của Giải pháp 1**: Khi tất cả $n$ lượt đều là người chơi khác nhau, phần tử thứ $i$ phải so sánh với cả $i$ phần tử đã có trong `result`. Tổng số phần tử phải xét là $\sum_{i=0}^{n-1} i = \frac{n(n-1)}{2}$ ($O(n^2)$).

### Giải pháp 2 (`unique_v2` — Mảng đánh dấu `bytearray(MAX_ID + 1)`)

- **Ý tưởng**: Dựa vào đặc điểm **mã người dùng là số nguyên nằm gọn trong khoảng cố định `0..999999`** (`MAX_ID = 999999`), ta cấp phát một mảng byte `seen = bytearray(MAX_ID + 1)` khởi tạo toàn `0`. Khi duyệt từng lượt `t`, chỉ cần kiểm tra `seen[t]` trong $O(1)$: nếu bằng `0` thì đánh dấu `seen[t] = 1` và thêm `t` vào `result`. Không dùng `dict` hay `set`.
- **Minh họa trên 8 lượt mẫu**:
  - `seen[100245] == 0` $\rightarrow$ đặt `seen[100245] = 1`, `result = [100245]`
  - `seen[532001] == 0` $\rightarrow$ đặt `seen[532001] = 1`, `result = [100245, 532001]`
  - `100245` $\rightarrow$ `seen[100245] == 1` $\rightarrow$ bỏ qua ngay trong 1 bước
  - Tiếp tục tương tự với `777777`, `532001` (bỏ), `100245` (bỏ), `3`, `888120` $\rightarrow$ `result = [100245, 532001, 777777, 3, 888120]`.
- **Mã giả**:

```text
HÀM unique_v2(turns):
    seen = bytearray(MAX_ID + 1)
    result = []
    VỚI MỖI t TRONG turns:
        NẾU seen[t] == 0:
            seen[t] = 1
            result.append(t)
    TRẢ VỀ result
```

## 4. So sánh

Gọi $n$ là số lượt lắc, $u$ là số người chơi khác nhau ($u \le n$), $M = \text{MAX\_ID} + 1 = 1.000.000$.

| Tiêu chí | Giải pháp 1 (`unique_v1`) | Giải pháp 2 (`unique_v2`) |
|---|---|---|
| Tốc độ (Big-O, số đo) | $O(n \cdot u)$ (xấu nhất $O(n^2)$). Khi $n$ gấp đôi, thời gian tăng ~4 lần (`4.96 ms` $\rightarrow$ `19.19 ms` $\rightarrow$ `75.29 ms`). | $O(n + M)$ — mỗi lượt kiểm tra $O(1)$ (`0.15 ms` $\rightarrow$ `0.46 ms` $\rightarrow$ `0.52 ms`, xử lý `300.000` lượt dưới 1 giây). |
| Bộ nhớ phụ (`getsizeof`) | $O(u)$ cho `result` (không có mảng đánh dấu). | `sys.getsizeof(bytearray(1000000)) = 1.000.057` byte ($\approx 0.95$ MB) cố định cho `seen`, cộng $O(u)$ cho `result`. |
| Độ dễ đọc | Rất trực quan, ngắn 5 dòng. | Ngắn gọn, rõ ràng; chỉ cần hiểu kỹ thuật ánh xạ trực tiếp chỉ số `seen[t]`. |
| Dễ bảo trì | Không phụ thuộc giới hạn `MAX_ID`, nhưng không mở rộng được cho dữ liệu lớn. | Rất dễ bảo trì nếu `MAX_ID` giữ ở mức vài triệu; nếu `MAX_ID` tăng lên hàng tỷ thì không dùng mảng trực tiếp được nữa. |
| Phù hợp đợt 12.12 | **Không phù hợp**: với 300.000 lượt, $O(n^2)$ mất hàng chục giây đến hàng phút. | **Rất phù hợp**: tốn chưa tới 1 MB RAM mà xử lý 300.000 lượt trong tích tắc (< 0.05 giây). |

Phiên bản Python, máy đo: Python 3.14.2 (AMD64, Windows), đo qua `lac_xu.benchmark((2000, 4000, 8000), number=3)`:

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 2.000 | 4.96 | 0.15 |
| 4.000 | 19.19 (x3.9) | 0.46 (x3.0) |
| 8.000 | 75.29 (x3.9) | 0.52 (x1.1) |

**Lựa chọn và lý do:** Chọn **Giải pháp 2 (`unique_v2`)** cho đợt 12.12. Giải pháp 1 tăng theo bậc hai ($4.96 \to 19.19 \to 75.29$ ms), không thể đáp ứng 300.000 lượt. Giải pháp 2 tận dụng miền giá trị cố định `0..999999` với `bytearray` chỉ tốn đúng **1.000.057 byte** ($\approx 0.95$ MB) để đạt tốc độ tra cứu $O(1)$ mỗi lượt mà vẫn tuân thủ ràng buộc không dùng `dict`, `set`.
