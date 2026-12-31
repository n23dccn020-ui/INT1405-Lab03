"""Các phép toán trên timestamp bất biến, theo thứ tự P0, P1, P2."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Timestamp:
    lamport: int = 0
    vector: tuple[int, int, int] = (0, 0, 0)

    def tick(self, pid, incoming=None):
        lamport = self.lamport
        vector = list(self.vector)
        if incoming is not None:
            lamport = max(lamport, incoming.lamport)
            # Merge từng thành phần trước khi tăng đồng hồ của bên nhận.
            vector = [max(a, b) for a, b in zip(vector, incoming.vector)]
        vector[pid] += 1
        return Timestamp(lamport + 1, tuple(vector))


def compare(a, b):
    """Trả về quan hệ của vector a đối với b."""
    smaller = any(x < y for x, y in zip(a, b))
    larger = any(x > y for x, y in zip(a, b))
    if smaller and larger:
        return "||"
    if smaller:
        return "->"
    if larger:
        return "<-"
    return "="
