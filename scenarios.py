"""Chỉ mô tả lệnh. Các worker tính toàn bộ timestamp khi chạy."""
SCENARIOS = {
    1: ("Mẫu bài giảng", "10-space-time-lecture.png", (
        ("LOCAL", 0), ("SEND", 0, 1, "Chào P1"), ("RECV", 1), ("LOCAL", 2),
    )),
    2: ("Nhân quả bắc cầu", "11-space-time-causality.png", (
        ("LOCAL", 0), ("SEND", 0, 1, "Dữ liệu từ P0"), ("RECV", 1),
        ("SEND", 1, 2, "Chuyển tới P2"), ("RECV", 2),
    )),
    3: ("Các sự kiện đồng thời", "12-space-time-concurrency.png", (
        ("LOCAL", 0), ("LOCAL", 1), ("LOCAL", 2),
    )),
    4: ("Vector Clock Merge", "13-space-time-merge.png", (
        ("SEND", 0, 2, "Từ P0"), ("LOCAL", 1), ("SEND", 1, 2, "Từ P1"),
        ("RECV", 2), ("RECV", 2),
    )),
}
