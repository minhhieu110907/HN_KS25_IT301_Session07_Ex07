"""Nghiệp vụ lọc người chơi minigame "Lắc xu" của Shopee.

Mỗi lượt tham gia ghi mã người dùng là số nguyên từ 0 đến MAX_ID (người dùng có thể lắc nhiều lần).
Danh sách lượt tham gia là list số nguyên theo thứ tự thời gian. Không dùng dict, set.
"""
import timeit

MAX_ID = 999999
SAMPLE = [100245, 532001, 100245, 777777, 532001, 100245, 3, 888120]


def make_turns():
    """Có sẵn. Trả về bản sao các lượt mẫu."""
    return SAMPLE[:]


def make_big_turns(n):
    """Có sẵn. n lượt giả lập, khoảng một nửa là người chơi lặp lại."""
    return [(k * 7919) % (n // 2 + 1) * 37 % (MAX_ID + 1) for k in range(n)]


def parse_user_id(text):
    """Phân tích chuỗi mã người dùng thành số nguyên trong [0, MAX_ID]."""
    raw = str(text).strip()
    if not (raw.isascii() and raw.isdigit()):
        raise ValueError("Mã người dùng phải là số từ 0 đến 999999")
    user_id = int(raw)
    if user_id > MAX_ID:
        raise ValueError("Mã người dùng phải là số từ 0 đến 999999")
    return user_id


def add_turn(turns, text):
    """Ghi một lượt; mã là số nguyên 0..MAX_ID (gõ đủ 6 chữ số hoặc ít hơn), sai báo ValueError("Mã người dùng phải là số từ 0 đến 999999")."""
    user_id = parse_user_id(text)
    turns.append(user_id)
    return user_id


def unique_v1(turns):
    """Giải pháp 1. List mã người chơi, mỗi người một lần, theo thứ tự lượt đầu tiên của họ; không làm đổi turns."""
    result = []
    for t in turns:
        if t not in result:
            result.append(t)
    return result


def unique_v2(turns):
    """Giải pháp 2: cùng kết quả với giải pháp 1, cách làm khác, nhanh hơn rõ rệt; 300.000 lượt trong 1 giây. Không dùng dict, set."""
    # Mảng đánh dấu trực tiếp theo mã 0..MAX_ID (1 byte/mã) cho phép kiểm tra O(1) không cần dict/set
    seen = bytearray(MAX_ID + 1)
    result = []
    for t in turns:
        if not seen[t]:
            seen[t] = 1
            result.append(t)
    return result


def count_turns(turns, user):
    """Số lượt của một mã."""
    count = 0
    for t in turns:
        if user == t:
            count += 1
    return count


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_turns(n): đo bằng timeit một lần mỗi giải pháp (ms). Trả về list bộ (n, ms 1, ms 2)."""
    results = []
    for n in sizes:
        turns = make_big_turns(n)
        ms_v1 = (timeit.timeit(lambda: unique_v1(turns), number=number) / number) * 1000
        ms_v2 = (timeit.timeit(lambda: unique_v2(turns), number=number) / number) * 1000
        results.append((n, ms_v1, ms_v2))
    return results
