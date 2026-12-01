# Phân tích và thiết kế: định dạng số tiền trên biên lai

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `format_money` | `amount` (`int`): số tiền nguyên (âm, 0 hoặc dương) | `str`: chuỗi số phân cách 3 chữ số từ phải sang bằng dấu `.` (VD: `1234567` -> `"1.234.567"`, `45000` -> `"45.000"`) | - Bẫy 1 (số < 1000): `0` -> `"0"`, `7` -> `"7"`, `950` -> `"950"`<br>- Bẫy 2 (nhóm có số 0 ở đầu): `1005` -> `"1.005"`, `1000005` -> `"1.000.005"`<br>- Bẫy 3 (số âm): `-1500000` -> `"-1.500.000"`, `-999` -> `"-999"`<br>- Bẫy 4 (số lớn): `2500000000` -> `"2.500.000.000"` |
| `receipt_line` | `name` (`str`): tên người nhận;<br>`amount` (`int`): số tiền | `str`: `"Chuyển tiền cho <tên>: <tiền>đ"` (VD: `"  Nguyễn   Văn An "`, `1005000` -> `"Chuyển tiền cho Nguyễn Văn An: 1.005.000đ"`) | - Bẫy 5 (tên trống / toàn dấu cách): `"   "`, `20000` -> `"Chuyển tiền cho Không rõ người nhận: 20.000đ"`<br>- Các bẫy về số tiền xử lý giống `format_money` |

## 2. Ba câu hỏi kiểm tra cho format_money

1. **Trường hợp cơ sở là gì?**
   Khi `0 <= amount < 1000` (số không âm có tối đa 3 chữ số), hàm dừng đệ quy và trả về thẳng `str(amount)`.
2. **Phần ghép từ kết quả nhỏ hơn ra sao?**
   Với `amount >= 1000`, ta lấy kết quả đệ quy của phần đầu (`amount // 1000`), nối thêm dấu `"."`, rồi nối tiếp 3 chữ số cuối (`amount % 1000`). Nếu 3 chữ số cuối nhỏ hơn 100 thì phải thêm số `'0'` ở trước cho đủ 3 ký tự.
3. **Mỗi lần gọi tiến về cơ sở thế nào?**
   Mỗi lần đệ quy truyền vào `amount // 1000`, tức là bỏ đi 3 chữ số cuối (giảm đi 1000 lần). Vì `amount` là số nguyên không âm nên giá trị sẽ giảm dần và chắc chắn rơi vào khoảng `0..999` sau hữu hạn bước.

## 3. Chạy tay format_money(1005000)

| Lời gọi | amount | Phần đầu | Ba chữ số cuối | Trả về |
|---|---|---|---|---|
| 1 | `1005000` | `1005` | `0` -> `"000"` | `"1.005" + "." + "000"` -> `"1.005.000"` |
| 2 | `1005` | `1` | `5` -> `"005"` | `"1" + "." + "005"` -> `"1.005"` |
| 3 | `1` | (cơ sở) | (cơ sở) | `"1"` |

**Bước làm cách viết nhanh ra 1.5.0:**
Lập trình viên trước đó đã ép thẳng `str(amount % 1000)` mà quên thêm số `0` cho đủ 3 chữ số ở các nhóm phía sau:
- Ở lời gọi 2: `1005 % 1000` bằng `5`, đổi thành `"5"` thay vì `"005"` nên ra `"1.5"`.
- Ở lời gọi 1: `1005000 % 1000` bằng `0`, đổi thành `"0"` thay vì `"000"` nên nối vào thành `"1.5.0"`.

## 4. Xử lý số âm ở đâu

Nên xử lý **trước khi đệ quy** (ngay đầu hàm: nếu `amount < 0` thì trả về `"-"` + `format_money(-amount)`).

**Vì sao:**
- Trong Python, phép chia lấy nguyên `//` với số âm làm tròn xuống (ví dụ `-999 // 1000` ra `-1`, `-1500 // 1000` ra `-2`). Nếu để số âm chạy vào đệ quy sẽ bị sai kết quả hoặc dính dấu chấm ngay sau dấu trừ (như `"-.999"`).
- Đổi dấu ngay từ đầu giúp toàn bộ phần đệ quy phía sau chỉ cần xử lý số dương, code gọn và không phải kiểm tra dấu âm ở từng tầng gọi.

## 5. Số lời gọi với số có d chữ số

- **Số lời gọi đệ quy:** Một số có $d$ chữ số sẽ cần $\lceil d / 3 \rceil$ lời gọi hàm (ví dụ số 10 chữ số hàng tỷ cần 4 lời gọi).
- **Có cần lo RecursionError không?** Không, vì giới hạn đệ quy mặc định của Python là 1000 lần. Để chạm tới mức này thì số tiền phải dài tới gần 3000 chữ số, thực tế không bao giờ xảy ra.
- **So sánh với cách đổi sang `str(amount)` rồi chèn dấu chấm từ phải sang:**
  - *Có cần đệ quy không?* Không cần, chỉ cần cắt chuỗi (slicing) hoặc duyệt chỉ số từ phải qua trái bằng vòng lặp là được.
  - *Ưu điểm:* Các nhóm ở giữa đã có sẵn chữ số `0` trong chuỗi nên không phải viết thêm đoạn kiểm tra để bù `"0"` hay `"00"`.
  - *Nhược điểm:* Tốn bộ nhớ tạo nhiều chuỗi con trung gian khi cắt ghép; với thiết bị đọc thẻ đời cũ chạy Python rút gọn thì thao tác chia số học nguyên (`//`, `%`) trực tiếp vẫn nhẹ và gọn hơn.

## 6. Bộ dữ liệu thử

| STT | Đầu vào | Bẫy kiểm thử | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | `format_money(0)` | Bẫy 1: số 0 | `"0"` | `"0"` |
| 2 | `format_money(950)` | Bẫy 1: số < 1000 | `"950"` | `"950"` |
| 3 | `format_money(1005)` | Bẫy 2: nhóm có số 0 ở đầu | `"1.005"` | `"1.005"` |
| 4 | `format_money(1000005)` | Bẫy 2: nhiều nhóm có số 0 | `"1.000.005"` | `"1.000.005"` |
| 5 | `format_money(-999)` | Bẫy 3: số âm < 1000 | `"-999"` | `"-999"` |
| 6 | `format_money(-1500000)` | Bẫy 3: số âm nhiều nhóm | `"-1.500.000"` | `"-1.500.000"` |
| 7 | `format_money(2500000000)` | Bẫy 4: số hàng tỷ | `"2.500.000.000"` | `"2.500.000.000"` |
| 8 | `receipt_line("   ", 20000)` | Bẫy 5: tên toàn dấu cách | `"Chuyển tiền cho Không rõ người nhận: 20.000đ"` | `"Chuyển tiền cho Không rõ người nhận: 20.000đ"` |

## 7. Độ phức tạp

- **Theo số chữ số $d$:** $O(d)$ (hoặc $O(d^2)$ nếu tính chi phí tạo chuỗi mới khi nối chuỗi ở mỗi tầng). Số lần gọi hàm là $\lceil d / 3 \rceil$, tỷ lệ thuận với $d$.
- **Theo giá trị $n$ của số tiền:** $O(\log n)$. Mỗi bước đệ quy chia $n$ cho $1000$ nên số bước chạy bằng $\log_{1000}(n)$.
- **Vì sao hai cách ghi đều đúng?** Vì số chữ số $d$ của số $n$ chính là $\lfloor \log_{10}(n) \rfloor + 1$, tức là $d$ và $\log n$ tỷ lệ thuận với nhau về bậc tăng trưởng.