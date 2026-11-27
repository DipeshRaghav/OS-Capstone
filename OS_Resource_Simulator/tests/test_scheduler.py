import unittest, tempfile, os
from tests.helpers import DATA
from ossim import scheduler as s
from ossim.utils import ValidationError

P = lambda: s.load_processes(os.path.join(DATA, "processes.csv"))


class TestScheduler(unittest.TestCase):
    def test_TC01_fcfs_known_values(self):          # valid
        r = s.fcfs(P())
        self.assertAlmostEqual(r["avg_waiting"], 79 / 6, places=2)
        self.assertEqual(r["gantt"][-1][2], 34)

    def test_TC02_sjf_beats_fcfs(self):
        self.assertLess(s.sjf(P())["avg_waiting"], s.fcfs(P())["avg_waiting"])

    def test_TC03_srtf_optimal_waiting(self):
        res = s.run_all(P(), 3)
        self.assertEqual(min(res, key=lambda r: r["avg_waiting"])["algorithm"], "SRTF")

    def test_TC04_rr_conserves_burst_time(self):
        r = s.round_robin(P(), 3)
        run = sum(e - st for pid, st, e in r["gantt"] if pid != "IDLE")
        self.assertEqual(run, sum(p.burst for p in P()))

    def test_TC05_idle_gap_handled(self):            # boundary
        procs = [s.Process("A", 0, 2), s.Process("B", 10, 2)]
        r = s.fcfs(procs)
        self.assertIn("IDLE", [g[0] for g in r["gantt"]])
        self.assertEqual(r["gantt"][-1][2], 12)

    def test_TC06_single_process(self):
        r = s.round_robin([s.Process("A", 0, 5)], 2)
        self.assertEqual(r["avg_waiting"], 0)

    def test_TC07_quantum_larger_than_burst_equals_fcfs(self):
        a = s.round_robin(P(), 100)["avg_waiting"]
        self.assertAlmostEqual(a, s.fcfs(P())["avg_waiting"], places=2)

    def test_TC08_invalid_quantum(self):             # invalid
        for q in (0, -1, "x"):
            with self.assertRaises(ValidationError):
                s.round_robin(P(), q)

    def test_TC09_bad_csv_value(self):
        with self.assertRaises(ValidationError):
            s.load_processes(os.path.join(DATA, "invalid_processes.csv"))

    def test_TC10_missing_file(self):
        with self.assertRaises(ValidationError):
            s.load_processes("/no/such/file.csv")

    def test_TC11_duplicate_pid_and_zero_burst(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("pid,arrival,burst\nA,0,1\nA,1,1\n")
        with self.assertRaises(ValidationError):
            s.load_processes(f.name)
        with open(f.name, "w") as g:
            g.write("pid,arrival,burst\nA,0,0\n")
        with self.assertRaises(ValidationError):
            s.load_processes(f.name)
        os.unlink(f.name)


if __name__ == "__main__":
    unittest.main()
