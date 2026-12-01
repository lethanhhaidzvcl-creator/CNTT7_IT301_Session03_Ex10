"""Định dạng số tiền hiển thị trên biên lai chuyển tiền ví MoMo."""


def format_money(amount):
    """Chuỗi số tiền nguyên amount có dấu chấm ngăn cách hàng nghìn, ví dụ 1234567 thành "1.234.567"; số âm có dấu "-" ở đầu."""
    if amount < 0:
        return "-" + format_money(-amount)

    # Trường hợp cơ sở: số dưới 1.000 giữ nguyên
    if amount < 1000:
        return str(amount)

    # Phần ghép: định dạng phần đầu rồi nối dấu chấm và 3 chữ số cuối
    head = amount // 1000
    tail = amount % 1000

    if tail < 10:
        tail_str = "00" + str(tail)
    elif tail < 100:
        tail_str = "0" + str(tail)
    else:
        tail_str = str(tail)

    return format_money(head) + "." + tail_str


def receipt_line(name, amount):
    """Dòng biên lai: tên người nhận đã bỏ khoảng trắng thừa và số tiền kèm "đ"; tên trống ghi "Không rõ người nhận"."""
    clean_name = " ".join(name.split())
    if clean_name == "":
        clean_name = "Không rõ người nhận"

    return f"Chuyển tiền cho {clean_name}: {format_money(amount)}đ"


if __name__ == "__main__":
    for amount in (0, 950, 1000, 1005, 45000, 1234567, 1000005, 2500000000):
        print(format_money(amount))
    print(format_money(-1500000))
    print(receipt_line("  Nguyễn   Văn An ", 1005000))
    print(receipt_line("   ", 20000))