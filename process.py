"""Mỗi worker giữ đồng hồ trong biến cục bộ của chính luồng đó."""
from dataclasses import dataclass
from queue import Empty, Queue
from threading import get_ident

from logical_clock import Timestamp


@dataclass(frozen=True)
class Message:
    mid: str
    sender: int
    receiver: int
    stamp: Timestamp
    content: str


@dataclass(frozen=True)
class Event:
    eid: str
    pid: int
    kind: str
    stamp: Timestamp
    message: Message | None = None

    @property
    def description(self):
        if self.kind == "SEND":
            return f"SEND {self.message.mid} to P{self.message.receiver}"
        if self.kind == "RECV":
            return f"RECV {self.message.mid} from P{self.message.sender}"
        return "LOCAL EVENT"


@dataclass(frozen=True)
class State:
    pid: int
    stamp: Timestamp
    pending: tuple[Message, ...]
    thread_id: int


class Inbox(Queue):
    def snapshot(self):
        # Chụp FIFO khi giữ khóa của Queue, không lấy message ra rồi xếp lại.
        with self.mutex:
            return tuple(self.queue)


def worker(pid, commands, inboxes, results):
    clock = Timestamp()
    inbox = inboxes[pid]
    while True:
        kind, eid, payload = commands.get()
        if kind == "STOP":
            return
        if kind == "STATE":
            results.put(State(pid, clock, inbox.snapshot(), get_ident()))
            continue

        message = None
        if kind == "RECV":
            try:
                message = inbox.get_nowait()
            except Empty:
                results.put(None)
                continue
            clock = clock.tick(pid, message.stamp)
        else:
            clock = clock.tick(pid)
            if kind == "SEND":
                mid, receiver, text = payload
                # Timestamp bất biến. Lần tick tiếp theo tạo đối tượng mới.
                message = Message(mid, pid, receiver, clock, text)
                inboxes[receiver].put(message)
        results.put(Event(eid, pid, kind, clock, message))
