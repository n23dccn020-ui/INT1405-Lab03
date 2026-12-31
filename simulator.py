"""Bộ điều khiển và nhật ký chỉ chạy ở luồng chính."""
from queue import Queue
from threading import Thread

from logical_clock import compare
from process import Inbox, worker
from scenarios import SCENARIOS


def conflict_text(a, b):
    return (f"[CONFLICT DETECTED] {a.eid} (P{a.pid}) || {b.eid} (P{b.pid})"
            f"    {list(a.stamp.vector)} || {list(b.stamp.vector)}")


def event_text(event):
    return (f"[{event.eid}][P{event.pid}] {event.description:<16} | "
            f"Lamport: {event.stamp.lamport} | Vector: {list(event.stamp.vector)}")


class Simulator:
    def __init__(self, log=print):
        self.log = log
        self.threads = []
        self.reset()

    def close(self):
        for commands in getattr(self, "commands", ()):
            commands.put(("STOP", None, None))
        for thread in self.threads:
            thread.join()
        self.commands = ()

    def reset(self):
        self.close()
        self.history = []
        self.conflicts = []
        self.sent = 0
        self.scenario = None
        self.commands = tuple(Queue() for _ in range(3))
        inboxes = tuple(Inbox() for _ in range(3))
        self.results = Queue()
        self.threads = []
        for pid in range(3):
            thread = Thread(target=worker, name=f"P{pid}",
                            args=(pid, self.commands[pid], inboxes, self.results))
            thread.start()
            self.threads.append(thread)

    def states(self):
        # Ba truy vấn độc lập, thứ tự phản hồi không nhất thiết là P0, P1, P2.
        for commands in self.commands:
            commands.put(("STATE", None, None))
        replies = [self.results.get() for _ in self.commands]
        return sorted(replies, key=lambda state: state.pid)

    def execute(self, kind, pid, receiver=None, text=""):
        if kind not in ("LOCAL", "SEND", "RECV") or pid not in range(3):
            raise ValueError("Lệnh hoặc Process ID không hợp lệ.")
        payload = None
        if kind == "SEND":
            if receiver not in range(3) or pid == receiver:
                raise ValueError("Cần chọn tiến trình nhận khác tiến trình gửi.")
            if not text.strip():
                raise ValueError("Nội dung không được để trống.")
            self.sent += 1
            payload = (f"M{self.sent}", receiver, text.strip())

        eid = f"E{len(self.history) + 1}"
        self.commands[pid].put((kind, eid, payload))
        event = self.results.get()  # Phản hồi hoàn thành cũng là bản ghi sự kiện.
        if event is None:
            self.log(f"[P{pid}] Không có thông điệp đang chờ.")
            return None
        self.scenario = None
        self.log(event_text(event))
        for previous in self.history:
            if previous.pid != pid and compare(previous.stamp.vector, event.stamp.vector) == "||":
                self.conflicts.append((previous, event))
                self.log(conflict_text(previous, event))
        self.history.append(event)
        return event

    def run(self, number):
        title, _, steps = SCENARIOS[number]
        self.reset()
        self.log(f"KỊCH BẢN {number} | {title}")
        for step in steps:
            self.execute(*step)
        self.scenario = number
        self.log(f"Tổng: {len(self.history)} sự kiện, {len(self.conflicts)} cặp đồng thời.")
