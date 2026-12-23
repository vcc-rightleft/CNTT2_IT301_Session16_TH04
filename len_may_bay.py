"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    seat = text.strip().upper()
    message = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"
    if len(seat) not in (2, 3) or seat[-1] not in "ABCDEF":
        raise ValueError(message)
    row_text = seat[:-1]
    if not row_text.isascii() or not row_text.isdigit():
        raise ValueError(message)
    row = int(row_text)
    if not 1 <= row <= 40:
        raise ValueError(message)
    return row, seat[-1]


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    target = name.strip().casefold()
    for rank, group in enumerate(GROUPS):
        if group.casefold() == target:
            return rank
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    ticket = ticket.strip().upper()
    if (len(ticket) != 6 or not ticket.startswith("VJ")
            or not ticket.isascii() or not ticket[2:].isdigit()):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    if any(p[0] == ticket for p in passengers):
        raise ValueError(f"Hành khách đã check-in: {ticket}")

    # Chuẩn hóa trước khi kiểm tra trùng và lưu vào danh sách.
    group_name = GROUPS[group_rank(group)]
    row, letter = parse_seat(seat)
    seat_code = f"{row}{letter}"
    if any(p[2] == seat_code for p in passengers):
        raise ValueError(f"Ghế {seat_code} đã có người")

    passengers.append([ticket, group_name, seat_code])
    return ticket


def _boarding_key(passenger):
    """Đảo dấu số hàng để hàng lớn được ưu tiên khi so khóa tăng dần."""
    _, group, seat = passenger
    row, letter = parse_seat(seat)
    return group_rank(group), -row, letter


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    # Tính khóa một lần cho mỗi khách, chép riêng cả dòng dữ liệu.
    entries = [(_boarding_key(p), p.copy()) for p in passengers]
    for i in range(1, len(entries)):
        current = entries[i]
        j = i - 1
        # Dịch các khách có khóa lớn hơn sang phải để chèn khách hiện tại.
        while j >= 0 and entries[j][0] > current[0]:
            entries[j + 1] = entries[j]
            j -= 1
        entries[j + 1] = current
    return [passenger for key, passenger in entries]


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    n = len(passengers)
    digits = k_text.strip().lstrip("0")
    message = f"Số khách phải từ 1 đến {n}"
    if not digits.isdecimal() or len(digits) > len(str(n)):
        raise ValueError(message)
    k = int(digits)
    if not 1 <= k <= n:
        raise ValueError(message)

    tickets = [p[0] for p in boarding_order(passengers)[:k]]
    # Giữ nguyên thứ tự check-in của những người chưa được mời.
    invited = set(tickets)
    passengers[:] = [p for p in passengers if p[0] not in invited]
    return tickets
