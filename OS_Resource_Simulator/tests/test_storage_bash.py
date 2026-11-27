import unittest, os
from tests.helpers import DATA
from ossim import storage as st, bash_bridge as bb
from ossim.utils import ValidationError

REQ, HEAD, CYL, DIR = st.load_disk(os.path.join(DATA, "disk.json"))


class TestStorage(unittest.TestCase):
    def test_TC30_fcfs_640(self):
        self.assertEqual(st.fcfs(REQ, HEAD, CYL)["movement"], 640)

    def test_TC31_sstf_236(self):
        self.assertEqual(st.sstf(REQ, HEAD, CYL)["movement"], 236)

    def test_TC32_scan_look_cscan(self):
        self.assertEqual(st.scan(REQ, HEAD, CYL, "up")["movement"], 331)
        self.assertEqual(st.look(REQ, HEAD, CYL, "up")["movement"], 299)
        self.assertEqual(st.cscan(REQ, HEAD, CYL, "up")["movement"], 382)

    def test_TC33_look_never_worse_than_scan(self):
        self.assertLessEqual(st.look(REQ, HEAD, CYL)["movement"], st.scan(REQ, HEAD, CYL)["movement"])

    def test_TC34_all_requests_served(self):
        for r in st.compare(REQ, HEAD, CYL):
            self.assertTrue(set(REQ).issubset(set(r["order"])))

    def test_TC35_boundary_head_at_edges(self):
        self.assertEqual(st.fcfs([0], 0, 10)["movement"], 0)
        self.assertEqual(st.scan([5], 9, 10, "up")["movement"], 4)

    def test_TC36_invalid_inputs(self):
        for args in (([], 5, 10), ([1], 99, 10), ([50], 5, 10), (["x"], 5, 10), ([1], -1, 10)):
            with self.assertRaises(ValidationError):
                st.validate(*args)
        with self.assertRaises(ValidationError):
            st.validate([1], 1, 10, "sideways")


class TestBash(unittest.TestCase):
    def test_TC37_sysinfo(self):
        rc, info = bb.system_info()
        self.assertEqual(rc, 0); self.assertIn("kernel", info)

    def test_TC38_top_procs_valid_and_invalid(self):
        rc, out = bb.top_processes(3)
        self.assertEqual(rc, 0); self.assertEqual(len(out.splitlines()), 4)
        rc, out = bb.top_processes("abc")
        self.assertNotEqual(rc, 0)

    def test_TC39_missing_script_is_graceful(self):
        rc, out = bb.run_script("does_not_exist.sh")
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
