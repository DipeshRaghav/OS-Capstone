import unittest, os
from tests.helpers import DATA
from ossim import memory as m
from ossim.utils import ValidationError

REFS = m.load_page_refs(os.path.join(DATA, "page_refs.txt"))
BEL = m.load_page_refs(os.path.join(DATA, "belady_refs.txt"))


class TestMemory(unittest.TestCase):
    def test_TC12_known_fault_counts(self):
        self.assertEqual(m.fifo(REFS, 3)["faults"], 15)
        self.assertEqual(m.lru(REFS, 3)["faults"], 12)
        self.assertEqual(m.optimal(REFS, 3)["faults"], 9)

    def test_TC13_opt_is_lower_bound(self):
        for f in range(1, 8):
            o = m.optimal(REFS, f)["faults"]
            self.assertLessEqual(o, m.lru(REFS, f)["faults"])
            self.assertLessEqual(o, m.fifo(REFS, f)["faults"])

    def test_TC14_belady_anomaly_detected(self):
        d = dict(m.belady_series(BEL, 5))
        self.assertGreater(d[4], d[3])

    def test_TC15_one_frame_all_distinct_changes(self):   # boundary
        self.assertEqual(m.fifo([1, 2, 1, 2], 1)["faults"], 4)

    def test_TC16_frames_ge_unique_pages(self):
        self.assertEqual(m.lru([1, 2, 3, 1, 2, 3], 3)["faults"], 3)

    def test_TC17_hits_plus_faults(self):
        r = m.lru(REFS, 4)
        self.assertEqual(r["hits"] + r["faults"], len(REFS))

    def test_TC18_invalid_frames_and_refs(self):
        for f in (0, -2, "abc", 65):
            with self.assertRaises(ValidationError):
                m.fifo(REFS, f)
        with self.assertRaises(ValidationError):
            m.parse_refs(["1", "x"])
        with self.assertRaises(ValidationError):
            m.parse_refs([])

    def test_TC19_allocation_strategies(self):
        b, r = m.load_partitions(os.path.join(DATA, "partitions.json"))
        self.assertEqual(m.allocate(b, r, "first")["unallocated"], 1)
        self.assertEqual(m.allocate(b, r, "best")["unallocated"], 0)

    def test_TC20_allocation_invalid(self):
        with self.assertRaises(ValidationError):
            m.allocate([100], [10], "magic")
        with self.assertRaises(ValidationError):
            m.load_partitions("/nope.json")


if __name__ == "__main__":
    unittest.main()
