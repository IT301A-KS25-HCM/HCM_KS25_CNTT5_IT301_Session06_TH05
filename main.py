"""Chương trình menu dòng lệnh sao kê MB Bank. Chạy: python main.py"""
from sao_ke import make_txs, money, add_tx, latest_first, capacity_steps, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MB BANK - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê gần nhất")
    print("2. Ghi giao dịch")
    print("3. Quan sát dung lượng list")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def parse_count(text, message, max_value=None):
    """Đổi text thành số nguyên từ 1 đến max_value (None là không giới hạn trên); sai thì báo ValueError(message)."""
    text = text.strip()
    if not (text.isascii() and text.isdigit()):
        raise ValueError(message)
    try:
        value = int(text)
    except ValueError:
        value = 0  # chuỗi dài hàng nghìn chữ số, Python từ chối đổi sang int
    if value < 1 or (max_value is not None and value > max_value):
        raise ValueError(message)
    return value


def show_statement(txs):
    """Chức năng 1: nhập k, in k giao dịch gần nhất, mới nhất trước; lịch sử rỗng thì không in gì."""
    k = parse_count(input("Số giao dịch: "), "Số giao dịch phải là số nguyên dương")
    for code, content, amount in latest_first(txs, k):
        print(f"{code} | {content} | {money(amount)}")


def record_tx(txs):
    """Chức năng 2: nhập nội dung và số tiền, ghi giao dịch vào cuối lịch sử."""
    content = input("Nội dung: ")
    amount_text = input("Số tiền (âm là tiền ra): ")
    code, _, amount = add_tx(txs, content, amount_text)
    print(f"Đã ghi {code}: {money(amount)}.")


def show_capacity():
    """Chức năng 3: nhập n, in các mốc mà dung lượng list thay đổi."""
    n = parse_count(input("Số phần tử (1-100): "), "Số phần tử phải là số nguyên từ 1 đến 100", 100)
    print("số phần tử | getsizeof (byte)")
    for length, size in capacity_steps(n):
        print(f"{length} | {size}")


def show_benchmark():
    """Chức năng 4: đo bản cũ và bản mới với các cỡ trong SIZES."""
    # In tiêu đề trước vì phép đo mất vài giây
    print("n | insert(0) (ms) | đọc từ cuối (ms)", flush=True)
    for n, slow_ms, fast_ms in benchmark(SIZES):
        print(f"{n} | {slow_ms:.1f} | {fast_ms:.2f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    txs = make_txs()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                show_statement(txs)
            elif choice == "2":
                record_tx(txs)
            elif choice == "3":
                show_capacity()
            elif choice == "4":
                show_benchmark()
            elif choice == "5":
                print("Cảm ơn quý khách đã sử dụng MB Bank!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            # Lỗi dữ liệu: in ra rồi quay lại menu
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            # Hết dữ liệu nhập hoặc bấm Ctrl+C: kết thúc gọn như chọn Thoát
            print("\nCảm ơn quý khách đã sử dụng MB Bank!")
            break


if __name__ == "__main__":
    main()
