"""Vẽ từ các Event đã được worker trả về."""
from pathlib import Path
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

from scenarios import SCENARIOS

COLORS = {"LOCAL": "#126b63", "SEND": "#2056ae", "RECV": "#b34a14"}
OUTPUT = Path(__file__).resolve().parent / "screenshots"


def draw(history, scenario=None):
    if not history:
        raise ValueError("Chưa có sự kiện để vẽ.")
    title = SCENARIOS[scenario][0] if scenario else "Mô phỏng thủ công"
    count = len(history)
    fig, ax = plt.subplots(figsize=(max(11, 1.95 * count + 1), 5.8))
    fig.subplots_adjust(left=.09, right=.97, top=.84, bottom=.16)
    fig.suptitle(f"Space-Time Diagram   /   {title}", x=.04, ha="left",
                 fontsize=16, fontweight="bold", color="#18314f")
    ax.set(xlim=(.35, count + .72), ylim=(-.58, 2.58))
    ax.axis("off")
    for pid in range(3):
        y = 2 - pid
        ax.text(.31, y, f"P{pid}", ha="right", va="center", weight="bold", fontsize=13)
        ax.annotate("", (count + .68, y), (.38, y),
                    arrowprops=dict(arrowstyle="->", color="#899db2", lw=1.3))

    sends = {}
    for x, event in enumerate(history, 1):
        y = 2 - event.pid
        color = COLORS[event.kind]
        msg = event.message
        if event.kind == "SEND":
            sends[msg.mid] = (x, y)
        elif event.kind == "RECV":
            # Chỉ vẽ đường truyền sau khi đã có đủ hai đầu cùng Message ID.
            sx, sy = sends.pop(msg.mid)
            ax.annotate("", (x, y), (sx, sy), arrowprops=dict(
                arrowstyle="-|>", lw=1.8, color="#344862", shrinkA=7, shrinkB=7,
                mutation_scale=16))
            # Mỗi lần gửi có một cột riêng. Đặt mã tại nửa cột tiếp theo
            # để hai đường truyền cắt nhau không dùng chung vị trí nhãn.
            t = .5 / (x - sx)
            ax.text(sx + (x - sx) * t, sy + (y - sy) * t, msg.mid,
                    ha="center", va="center", weight="bold", color="#344862",
                    bbox=dict(facecolor="white", edgecolor="none", pad=2))
        ax.scatter(x, y, s=112, color=color, edgecolors="white", zorder=4)
        below = event.pid == 2 or (event.pid == 1 and
                                   (msg is None or 0 in (msg.sender, msg.receiver)))
        vector = ",".join(map(str, event.stamp.vector))
        label = f"{event.eid}   L={event.stamp.lamport}\nV=[{vector}]"
        ax.annotate(label, (x, y), xytext=(0, -12 if below else 12),
                    textcoords="offset points", ha="center", va="top" if below else "bottom",
                    color=color, fontsize=10, weight="bold", linespacing=1.4, zorder=5,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1))
    handles = [Line2D([], [], marker="o", ls="", color=color, label=name, markersize=8)
               for name, color in COLORS.items()]
    fig.legend(handles=handles, loc="upper right", ncol=3, frameon=False,
               bbox_to_anchor=(.98, .98), columnspacing=.8, handletextpad=.3)
    fig.text(.04, .095, "Thứ tự quan sát  →", color="#18314f", weight="bold")
    fig.text(.04, .043, "Vị trí ngang không xác định quan hệ nhân quả giữa các tiến trình.",
             color="#44566c")
    return fig


def export(history, scenario=None, show=False):
    fig = draw(history, scenario)
    filename = SCENARIOS[scenario][1] if scenario else "space-time-manual.png"
    try:
        OUTPUT.mkdir(exist_ok=True)
        path = OUTPUT / filename
        fig.savefig(path, dpi=160)
        if show:
            plt.show()
        return path
    finally:
        plt.close(fig)
