"""Giao diện Terminal cho Logical Clock Simulator."""
import sys

from logical_clock import compare
from scenarios import SCENARIOS
from simulator import Simulator, conflict_text

LINE = "=" * 76
MENU = """1. Chạy kịch bản tự động
2. Mô phỏng thủ công
3. Xem trạng thái các tiến trình
4. Xem lịch sử sự kiện
5. So sánh hai sự kiện
6. Xem các sự kiện đồng thời
7. Vẽ Space-Time Diagram
8. Khởi tạo lại hệ thống
0. Thoát"""
MANUAL = """1. Local Event     2. Send Event      3. Receive Event
4. Xem trạng thái  5. Xem thông điệp đang chờ     0. Quay lại"""


def ask(prompt):
    answer = input(prompt).strip()
    if not sys.stdin.isatty():
        print(answer)
    return answer


def process_id(prompt):
    value = ask(prompt).upper().removeprefix("P")
    if value not in ("0", "1", "2"):
        raise ValueError("Process ID phải là P0, P1 hoặc P2.")
    return int(value)


def show_state(sim):
    print("TRẠNG THÁI    Lamport    Vector [P0, P1, P2]    Đang chờ")
    for state in sim.states():
        print(f"P{state.pid:<12} {state.stamp.lamport:<10} {str(list(state.stamp.vector)):<22} {len(state.pending)}")


def show_pending(sim):
    messages = [msg for state in sim.states() for msg in state.pending]
    if not messages:
        print("Không có thông điệp đang chờ.")
    for msg in messages:
        print(f"{msg.mid} | P{msg.sender} -> P{msg.receiver} | L={msg.stamp.lamport} "
              f"V={list(msg.stamp.vector)} | {msg.content}")


def manual(sim):
    while True:
        print(LINE, MANUAL, sep="\n")
        choice = ask("Thủ công > ")
        try:
            if choice == "0":
                return
            if choice == "1":
                sim.execute("LOCAL", process_id("Tiến trình: "))
            elif choice == "2":
                sender = process_id("Gửi từ: ")
                receiver = process_id("Đến: ")
                sim.execute("SEND", sender, receiver, ask("Nội dung: "))
            elif choice == "3":
                event = sim.execute("RECV", process_id("Tiến trình nhận: "))
                if event:
                    print("Nội dung:", event.message.content)
            elif choice == "4":
                show_state(sim)
            elif choice == "5":
                show_pending(sim)
            else:
                print("Lựa chọn không hợp lệ.")
        except ValueError as error:
            print(error)


def show_history(sim):
    if not sim.history:
        print("Chưa có sự kiện.")
        return
    print("Sự kiện   PID   Loại    Message   Lamport    Vector [P0, P1, P2]")
    for e in sim.history:
        mid = e.message.mid if e.message else "-"
        print(f"{e.eid:<9} P{e.pid:<4} {e.kind:<7} {mid:<9} {e.stamp.lamport:<10} {list(e.stamp.vector)}")


def compare_events(sim):
    events = {e.eid: e for e in sim.history}
    if not events:
        print("Chưa có sự kiện để so sánh.")
        return
    pair = []
    for label in ("A", "B"):
        eid = ask(f"Mã sự kiện {label} (ví dụ E1): ").upper()
        if eid not in events:
            raise ValueError("Mã sự kiện không tồn tại.")
        pair.append(events[eid])
    a, b = pair
    relation = compare(a.stamp.vector, b.stamp.vector)
    for e in pair:
        print(f"{e.eid} (P{e.pid}) | L={e.stamp.lamport} | V={list(e.stamp.vector)}")
    explanation = {"||": "Hai sự kiện đồng thời", "=": "Hai vector bằng nhau",
                   "->": "A xảy ra trước B", "<-": "B xảy ra trước A"}
    print(f"{a.eid} {relation} {b.eid} | {explanation[relation]}")


def choose_diagram(sim):
    if not sim.history:
        print("Chưa có sự kiện để vẽ.")
        return
    choice = ask("1. Lưu PNG   2. Lưu PNG và xem cửa sổ   0. Quay lại > ")
    if choice == "0":
        return
    if choice not in ("1", "2"):
        raise ValueError("Lựa chọn không hợp lệ.")
    from diagram import export
    path = export(sim.history, sim.scenario, show=choice == "2")
    print(f"Đã lưu screenshots/{path.name}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    sim = Simulator()
    try:
        while True:
            print(LINE, "LOGICAL CLOCK SIMULATOR  |  LAMPORT CLOCK & VECTOR CLOCK", LINE, MENU, sep="\n")
            choice = ask("Chọn chức năng: ")
            try:
                if choice == "0":
                    return
                if choice == "1":
                    for key, (name, _, _) in SCENARIOS.items():
                        print(f"{key}. {name}")
                    value = ask("Chọn kịch bản (khởi tạo lại hệ thống): ")
                    if value not in ("1", "2", "3", "4"):
                        raise ValueError("Kịch bản không hợp lệ.")
                    sim.run(int(value))
                    show_state(sim)
                elif choice == "2":
                    manual(sim)
                elif choice == "3":
                    show_state(sim)
                elif choice == "4":
                    show_history(sim)
                elif choice == "5":
                    compare_events(sim)
                elif choice == "6":
                    if not sim.conflicts:
                        print("Không có cặp sự kiện đồng thời.")
                    for a, b in sim.conflicts:
                        print(conflict_text(a, b))
                elif choice == "7":
                    choose_diagram(sim)
                elif choice == "8":
                    sim.reset()
                    print("Đã khởi tạo lại hệ thống.")
                    show_state(sim)
                else:
                    print("Lựa chọn không hợp lệ.")
            except (ValueError, OSError, ImportError) as error:
                print(f"[Lỗi] {error}")
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        sim.close()
        print("Đã dừng ba worker.")


if __name__ == "__main__":
    main()
