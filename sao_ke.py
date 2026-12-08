"""Nghiệp vụ sao kê tài khoản trên ứng dụng MB Bank.

Lịch sử giao dịch là list, cũ trước mới sau; mỗi giao dịch là [mã, nội dung, số tiền] (số tiền âm là tiền ra).
Sao kê hiển thị mới nhất trước.
"""
import sys
import timeit

SAMPLE = [
    ["MB001", "Lương tháng 10", 15000000], ["MB002", "Tiền điện", -650000], ["MB003", "Chuyển khoản cho mẹ", -2000000],
    ["MB004", "Hoàn tiền Shopee", 120000], ["MB005", "Tiền nhà", -4500000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"MB{k + 1:06d}", "Giao dịch", (k % 7 - 3) * 10000] for k in range(n)]


def money(amount):
    """Có sẵn. -650000 -> "-650.000đ", 120000 -> "+120.000đ"."""
    return ("+" if amount > 0 else "-") + f"{abs(amount):,}".replace(",", ".") + "đ"


def statement_slow(txs):
    """Có sẵn. Bản cũ: list mọi giao dịch, mới nhất trước, dựng bằng insert(0, ...)."""
    result = []
    for tx in txs:
        result.insert(0, tx)
    return result


def add_tx(txs, content, amount_text):
    """Ghi giao dịch vào cuối, mã "MB" + số thứ tự 3 chữ số (ít nhất). Lỗi (lịch sử giữ nguyên):
    "Nội dung không được để trống", "Số tiền phải là số nguyên khác 0 (âm là tiền ra)"."""
    content = content.strip()
    if not content:
        raise ValueError("Nội dung không được để trống")

    amount_text = amount_text.strip()
    # Tách tối đa một dấu ở đầu, phần còn lại phải toàn chữ số 0-9 (loại "1.5", "-", "+-5", "1_000")
    digits = amount_text[1:] if amount_text[:1] in ("+", "-") else amount_text
    amount = 0  # giữ 0 nếu chuỗi không phải số, để dùng chung một lần kiểm tra bên dưới
    if digits.isascii() and digits.isdigit():
        try:
            amount = int(amount_text)
        except ValueError:
            pass  # chuỗi dài hàng nghìn chữ số, Python từ chối đổi sang int
    if amount == 0:
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")

    # Kiểm tra xong hết mới ghi, nên khi có lỗi lịch sử giữ nguyên
    tx = [f"MB{len(txs) + 1:03d}", content, amount]
    txs.append(tx)
    return tx


def latest_first(txs, k):
    """List k giao dịch gần nhất, mới nhất trước (k lớn hơn số giao dịch thì trả tất cả). Đọc theo chỉ số từ cuối, dùng append;
    không dùng insert, reverse, [::-1], reversed. Không làm đổi txs."""
    result = []
    last_index = len(txs) - 1
    count = min(k, len(txs))  # k lớn hơn số giao dịch thì lấy tất cả
    # Đi lùi từ giao dịch mới nhất; append vào cuối nên không phải dịch phần tử nào
    for index in range(last_index, last_index - count, -1):
        result.append(txs[index])
    return result


def capacity_steps(n):
    """Thêm lần lượt n phần tử (số 0) vào một list rỗng; trả về list bộ (số phần tử, sys.getsizeof) tại lúc bắt đầu
    và mỗi khi getsizeof thay đổi (tức là list vừa chuyển sang vùng nhớ lớn hơn)."""
    data = []
    last_size = sys.getsizeof(data)
    steps = [(0, last_size)]
    for _ in range(n):
        data.append(0)
        current_size = sys.getsizeof(data)
        # Kích thước chỉ đổi khi list hết chỗ trống và phải xin vùng nhớ lớn hơn
        if current_size != last_size:
            steps.append((len(data), current_size))
            last_size = current_size
    return steps


def benchmark(sizes, number=3):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần statement_slow và một lần latest_first(txs, n) (ms).
    Trả về list bộ (n, ms bản cũ, ms bản mới)."""
    rows = []
    for n in sizes:
        txs = make_big_txs(n)  # tạo dữ liệu trước, không tính vào thời gian đo
        slow_seconds = timeit.timeit(lambda: statement_slow(txs), number=number)
        fast_seconds = timeit.timeit(lambda: latest_first(txs, n), number=number)
        # timeit trả tổng số giây của number lần chạy; đổi ra ms cho một lần
        rows.append((n, slow_seconds / number * 1000, fast_seconds / number * 1000))
    return rows
