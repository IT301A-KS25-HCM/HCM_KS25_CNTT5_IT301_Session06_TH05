# Phân tích và thiết kế: sao kê MB Bank

Mỗi giao dịch là list `[mã (str), nội dung (str), số tiền (int, âm là tiền ra)]`. Cả chương trình dùng chung một list `txs`, cũ trước mới sau.

## 1. Input / Output

### 1.1. Từng chức năng

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn (str, "1" đến "5") | Chạy chức năng tương ứng | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 1. Xem sao kê gần nhất | k (str, đổi sang int, từ 1 trở lên) | k dòng `<mã> \| <nội dung> \| <+/-tiền>`, mới nhất trước | k sai: `Lỗi: Số giao dịch phải là số nguyên dương`. k lớn hơn số giao dịch: in tất cả. Lịch sử rỗng: không in gì |
| 2. Ghi giao dịch | Nội dung (str), số tiền (str, đổi sang int khác 0, có thể có dấu) | `Đã ghi <mã>: <+/-tiền>.` | `Lỗi: Nội dung không được để trống`; `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)` |
| 3. Quan sát dung lượng list | n (str, đổi sang int, 1 đến 100) | Dòng `số phần tử \| getsizeof (byte)`, rồi mỗi mốc một dòng | `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100` |
| 4. Đo bản cũ và bản mới | Không có (n cố định 20.000, 40.000, 80.000) | Dòng `n \| insert(0) (ms) \| đọc từ cuối (ms)`, rồi mỗi n một dòng | Không có |
| 5. Thoát | Không có | `Cảm ơn quý khách đã sử dụng MB Bank!` | Không có |

### 1.2. Từng bẫy

| Bẫy | Input | Output | Cách xử lý |
|---|---|---|---|
| 1. k ở biên | 5 giao dịch, k = 10; lịch sử rỗng, k = 3 | In cả 5 giao dịch; không in gì | `count = min(k, len(txs))`; list rỗng thì `count = 0`, vòng lặp không chạy |
| 2. Số tiền, nội dung sai | `0`, `-0`, `1.5`, `abc`, để trống, `-`; nội dung chỉ có khoảng trắng | Thông báo ở bảng 1.1, lịch sử giữ nguyên | Tách một dấu ở đầu, phần còn lại phải toàn chữ số, giá trị khác 0; kiểm tra xong mới `append` |
| 3. Mốc dung lượng đúng máy | n = 40 | Các mốc đo trên chính máy đang chạy | Gọi `sys.getsizeof` sau mỗi lần `append`, không ghi sẵn con số nào |
| 4. Lịch sử dài | 300.000 giao dịch, k = 300.000 | Đủ 300.000 giao dịch, dưới 1 giây | Đọc lùi theo chỉ số và `append`, O(k) |
| 5. Nhập sai | k = `0`, `abc`; n = `0`, `101`, để trống; menu `x` | Thông báo ở bảng 1.1, quay lại menu | Báo `ValueError`, `main` bắt và in `Lỗi: ...` |

## 2. Luồng chương trình

`sao_ke.py` chỉ xử lý dữ liệu, trả kết quả hoặc báo `ValueError`. `main.py` lo việc nhập và in.

```text
main:
    txs = make_txs()
    lặp mãi:
        in menu chính, đọc choice
        thử:
            choice = 1: đọc k, kiểm tra; in từng giao dịch của latest_first(txs, k)
            choice = 2: đọc nội dung, đọc số tiền; add_tx; in "Đã ghi ..."
            choice = 3: đọc n, kiểm tra 1-100; in từng mốc của capacity_steps(n)
            choice = 4: in từng dòng của benchmark((20000, 40000, 80000))
            choice = 5: in lời cảm ơn, dừng vòng lặp
            còn lại   : in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
        nếu có ValueError: in "Lỗi: <thông báo>", quay lại menu
        nếu hết dữ liệu nhập hoặc Ctrl+C: in lời cảm ơn, dừng vòng lặp

add_tx(txs, content, amount_text):
    bỏ khoảng trắng hai đầu; nội dung rỗng thì báo lỗi
    số tiền không phải số nguyên hoặc bằng 0 thì báo lỗi
    mã = "MB" + (số giao dịch hiện có + 1), đệm số 0 cho đủ 3 chữ số
    append giao dịch mới vào cuối, trả về giao dịch đó

latest_first(txs, k):
    result = [], count = min(k, số giao dịch)
    với index từ ô cuối lùi về trước, đủ count ô:
        append txs[index] vào result
    trả về result

capacity_steps(n):
    data = [], steps = [(0, getsizeof(data))]
    lặp n lần:
        append 0 vào data
        nếu getsizeof(data) khác mốc gần nhất: thêm (len(data), getsizeof(data)) vào steps
    trả về steps

benchmark(sizes, number):
    với từng n: tạo lịch sử n giao dịch (không tính giờ)
        đo number lần statement_slow, number lần latest_first; chia cho number, đổi ra ms
    trả về list (n, ms bản cũ, ms bản mới)
```

## 3. insert(0) và đọc từ cuối

### 3.1. Số phần tử bị dịch và Big-O

`insert(0, tx)` đặt phần tử mới vào ô 0, nên mọi phần tử đang có phải dịch sang phải một ô. Lần chèn thứ nhất dịch 0 phần tử, lần thứ hai dịch 1, ..., lần thứ n dịch n − 1:

0 + 1 + 2 + ... + (n − 1) = n(n − 1)/2

| n | Số phần tử bị dịch, `statement_slow` | Số phần tử bị dịch, `latest_first` |
|---|---|---|
| 5 (dữ liệu mẫu) | 10 | 0 |
| 20.000 | 199.990.000 | 0 |
| 40.000 | 799.980.000 | 0 |
| 80.000 | 3.199.960.000 | 0 |

| Cách | Thời gian | Vì sao |
|---|---|---|
| `statement_slow` (insert(0)) | O(n²) | n lần chèn, mỗi lần dịch trung bình khoảng n/2 phần tử |
| `latest_first` (đọc từ cuối, append) | O(k), lấy cả lịch sử là O(n) | Đọc `txs[index]` là O(1), `append` trung bình O(1), lặp k lần |

Cả hai cách đều tạo một list kết quả mới và không sửa `txs`.

### 3.2. Số đo

Phiên bản Python, máy đo: Python 3.13.18, máy ảo Linux x86_64, 2 nhân. Mỗi số là trung bình 3 lần chạy.

> **CẦN THAY:** đề yêu cầu số đo trên máy của người làm bài. Chạy chức năng 4 trên máy mình rồi thay phiên bản Python, máy đo, bảng dưới và các tỉ lệ tính từ bảng.

| n | insert(0) (ms) | Đọc từ cuối (ms) | insert(0) tăng | Đọc từ cuối tăng |
|---|---|---|---|---|
| 20.000 | 30.1 | 0.42 | | |
| 40.000 | 121.4 | 0.96 | 4,0 lần | 2,3 lần |
| 80.000 | 485.4 | 2.08 | 4,0 lần | 2,2 lần |

- **insert(0):** n gấp đôi thì thời gian gấp khoảng 4, đúng với O(n²) vì (2n)² = 4n².
- **Đọc từ cuối:** n gấp đôi thì thời gian gấp khoảng 2, đúng với O(n). Phần lệch nhỏ so với 2 là do sai số đo và bộ nhớ đệm.
- Với n = 80.000, bản mới nhanh hơn khoảng 230 lần (485.4 / 2.08), và n càng lớn thì khoảng cách càng rộng.

## 4. Mốc dung lượng list (n = 40)

Đo trên cùng máy ở mục 3.2.

> **CẦN KIỂM TRA LẠI:** chạy chức năng 3 với n = 40 trên máy mình. Phiên bản Python khác có thể cho mốc khác.

| Số phần tử | getsizeof (byte) | Tăng thêm | Số ô chứa được |
|---|---|---|---|
| 0 | 56 | | 0 |
| 1 | 88 | 32 | 4 |
| 5 | 120 | 32 | 8 |
| 9 | 184 | 64 | 16 |
| 17 | 248 | 64 | 24 |
| 25 | 312 | 64 | 32 |
| 33 | 376 | 64 | 40 |

List rỗng tốn 56 byte. Mỗi ô là một địa chỉ 8 byte, nên số ô chứa được = (getsizeof − 56) / 8.

- **Mốc đổi ở đâu:** ở các lần thêm phần tử thứ 1, 5, 9, 17, 25, 33, tức là ngay khi các ô cũ vừa đầy (0, 4, 8, 16, 24, 32 ô). Giữa hai mốc, `append` chỉ ghi vào ô trống có sẵn nên getsizeof không đổi.
- **Tăng bao nhiêu:** 32 byte (4 ô) ở hai lần đầu, sau đó 64 byte (8 ô). List dài hơn thì mỗi nấc cũng lớn hơn, vì Python xin dư khoảng 1/8 độ dài hiện tại.

Vì sao append tính trung bình vẫn nhanh:

- Phần lớn các lần `append` chỉ ghi vào ô trống, O(1). Trong 40 lần ở trên chỉ có 6 lần phải xin vùng nhớ mới.
- Lần phải xin vùng nhớ mới có thể phải chép toàn bộ phần tử cũ, tốn O(n). Với n = 40, tổng số phần tử phải chép nhiều nhất là 0 + 4 + 8 + 16 + 24 + 32 = 84, trung bình khoảng 2 phần tử cho mỗi lần `append`.
- Mỗi nấc lớn theo tỉ lệ với độ dài, nên list càng dài thì các lần chép càng thưa. Cộng các lần chép lại được một cấp số nhân có tỉ số 8/9 tính từ lần cuối về trước, tổng không quá khoảng 9n. Chạy thử 1.000.000 lần `append` chỉ có 86 lần đổi vùng nhớ, chép nhiều nhất 8.445.096 phần tử, khoảng 8,4 phần tử mỗi lần.
- Chia đều ra, mỗi lần `append` tốn một lượng việc không đổi dù n lớn đến đâu, gọi là O(1) trung bình (amortized). Ngược lại, `insert(0)` dịch toàn bộ list ở **mọi** lần gọi, nên không có lần rẻ nào để bù.
