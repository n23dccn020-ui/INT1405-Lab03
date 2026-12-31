import unittest
from queue import Queue
from threading import get_ident
from unittest.mock import patch

import matplotlib
matplotlib.use("Agg")
from diagram import draw, plt
from logical_clock import Timestamp, compare
from simulator import Simulator


class Clocks(unittest.TestCase):
    def setUp(self):
        self.logs = []
        self.sim = Simulator(self.logs.append)
        self.addCleanup(self.sim.close)
        self.do = self.sim.execute

    def test_01_initial(self):
        states = self.sim.states()
        self.assertEqual([s.pid for s in states], [0, 1, 2])
        self.assertTrue(all(s.stamp == Timestamp() and not s.pending for s in states))
        self.assertFalse(self.sim.history)

    def test_02_local(self):
        for pid in range(3):
            vector = [0, 0, 0]
            vector[pid] = 1
            self.assertEqual(self.do("LOCAL", pid).stamp, Timestamp(1, tuple(vector)))

    def test_03_send(self):
        e = self.do("SEND", 1, 2, "abc")
        self.assertEqual(e.stamp, Timestamp(1, (0, 1, 0)))
        state = self.sim.states()[2]
        self.assertEqual(state.pending, (e.message,))
        self.assertEqual(state.stamp, Timestamp())
        self.assertEqual(e.message.content, "abc")

    def test_04_sender_ahead(self):
        self.do("LOCAL", 0)
        self.do("SEND", 0, 1, "x")
        self.assertEqual(self.do("RECV", 1).stamp, Timestamp(3, (2, 1, 0)))

    def test_05_receiver_ahead(self):
        self.do("SEND", 0, 1, "x")
        for _ in range(3):
            self.do("LOCAL", 1)
        self.assertEqual(self.do("RECV", 1).stamp, Timestamp(4, (1, 4, 0)))

    def test_06_merge(self):
        result = Timestamp(3, (0, 2, 1)).tick(1, Timestamp(5, (3, 1, 2)))
        self.assertEqual(result, Timestamp(6, (3, 3, 2)))

    def test_07_before(self):
        self.assertEqual(compare((1, 0, 0), (2, 1, 0)), "->")

    def test_08_after(self):
        self.assertEqual(compare((2, 1, 0), (1, 0, 0)), "<-")

    def test_09_concurrent(self):
        self.assertEqual(compare((2, 1, 0), (0, 0, 1)), "||")

    def test_10_equal(self):
        self.assertEqual(compare((1, 2, 0), (1, 2, 0)), "=")

    def pairs(self):
        return [(a.eid, b.eid) for a, b in self.sim.conflicts]

    def test_11_lecture(self):
        self.sim.run(1)
        self.assertEqual(self.pairs(), [("E1", "E4"), ("E2", "E4"), ("E3", "E4")])
        self.assertEqual(sum("CONFLICT DETECTED" in line for line in self.logs), 3)

    def test_12_transitive(self):
        self.sim.run(2)
        for i, a in enumerate(self.sim.history):
            for b in self.sim.history[i+1:]:
                self.assertEqual(compare(a.stamp.vector, b.stamp.vector), "->")
        self.assertEqual(self.pairs(), [])

    def test_13_independent(self):
        self.sim.run(3)
        self.assertEqual(self.pairs(), [("E1", "E2"), ("E1", "E3"), ("E2", "E3")])

    def test_14_empty(self):
        before = self.sim.states()
        self.assertIsNone(self.do("RECV", 2))
        self.assertEqual(self.sim.states(), before)
        self.assertEqual(self.do("LOCAL", 2).eid, "E1")

    def test_15_snapshot(self):
        sent = self.do("SEND", 0, 1, "x")
        self.do("LOCAL", 0)
        old = self.sim.states()[1].pending[0]
        self.assertEqual(old.stamp, Timestamp(1, (1, 0, 0)))
        self.assertEqual(old.stamp, sent.stamp)
        self.assertIsInstance(old.stamp.vector, tuple)
        self.assertEqual(self.do("RECV", 1).stamp, Timestamp(2, (1, 1, 0)))

    def test_16_fifo(self):
        for pid in (0, 1, 0):
            self.do("SEND", pid, 2, "x")
        self.assertEqual([m.mid for m in self.sim.states()[2].pending], ["M1", "M2", "M3"])
        self.assertEqual([self.do("RECV", 2).message.mid for _ in range(3)], ["M1", "M2", "M3"])

    def test_17_reset(self):
        self.sim.run(3)
        old = self.sim.threads
        self.do("SEND", 0, 2, "x")
        self.sim.reset()
        self.assertFalse(any(t.is_alive() for t in old))
        self.assertFalse(self.sim.conflicts or self.sim.history)
        self.assertTrue(all(s.stamp == Timestamp() and not s.pending for s in self.sim.states()))
        sent = self.do("SEND", 0, 1, "x")
        self.assertEqual((sent.eid, sent.message.mid), ("E1", "M1"))

    def test_18_join(self):
        self.do("SEND", 0, 2, "x")
        workers = tuple(self.sim.threads)
        self.sim.close()
        self.assertFalse(any(t.is_alive() for t in workers))

    def test_19_diagram(self):
        with self.assertRaises(ValueError):
            draw([])
        self.sim.run(4)
        self.do("SEND", 2, 1, "Chưa nhận")
        fig = draw(self.sim.history)
        self.addCleanup(plt.close, fig)
        ax = fig.axes[0]
        self.assertEqual(len(ax.collections), 6)
        texts = [t.get_text() for t in ax.texts]
        self.assertIn("E5   L=3\nV=[1,2,2]", texts)
        self.assertEqual([s for s in texts if s.startswith("M")], ["M1", "M2"])
        arrows = [(a.xyann, a.xy) for a in ax.texts if getattr(a, "arrow_patch", None)
                  and a.xyann[1] != a.xy[1]]
        self.assertEqual(arrows, [((1, 2), (4, 0)), ((3, 1), (5, 0))])
        self.sim.reset()
        self.do("SEND", 0, 1, "a")
        self.do("SEND", 1, 0, "b")
        self.do("RECV", 0)
        self.do("RECV", 1)
        crossed = draw(self.sim.history)
        self.addCleanup(plt.close, crossed)
        positions = [t.get_position() for t in crossed.axes[0].texts if t.get_text() in ("M1", "M2")]
        self.assertEqual(len(set(positions)), 2)

    def test_20_lamport(self):
        self.sim.run(1)
        a, b = self.sim.history[2:]
        self.assertNotEqual(a.stamp.lamport, b.stamp.lamport)
        self.assertEqual(compare(a.stamp.vector, b.stamp.vector), "||")

    def test_21_scenarios(self):
        expected = [
            [(1,1,0,0), (2,2,0,0), (3,2,1,0), (1,0,0,1)],
            [(1,1,0,0), (2,2,0,0), (3,2,1,0), (4,2,2,0), (5,2,2,1)],
            [(1,1,0,0), (1,0,1,0), (1,0,0,1)],
            [(1,1,0,0), (1,0,1,0), (2,0,2,0), (2,1,0,1), (3,1,2,2)],
        ]
        for number, rows in enumerate(expected, 1):
            self.sim.run(number)
            actual = [(e.stamp.lamport, *e.stamp.vector) for e in self.sim.history]
            self.assertEqual(actual, rows)
        self.assertEqual(len(self.pairs()), 4)

    def test_22_threads(self):
        # Cả ba phải vào tick trước khi cho phép bất kỳ worker nào đi tiếp.
        arrived, release = Queue(), Queue()
        tick = Timestamp.tick

        def probe(clock, pid, incoming=None):
            arrived.put((pid, get_ident(), id(clock)))
            release.get()
            return tick(clock, pid, incoming)

        with patch.object(Timestamp, "tick", probe):
            for pid, commands in enumerate(self.sim.commands):
                commands.put(("LOCAL", f"E{pid+1}", None))
            try:
                records = [arrived.get(timeout=3) for _ in range(3)]
            finally:
                for _ in range(3):
                    release.put(True)
            events = [self.sim.results.get(timeout=3) for _ in range(3)]
        self.assertEqual({r[0] for r in records}, {0, 1, 2})
        self.assertEqual(len({r[1] for r in records}), 3)
        self.assertEqual(len({r[2] for r in records}), 3)
        self.assertEqual({e.stamp.vector for e in events}, {(1,0,0), (0,1,0), (0,0,1)})
