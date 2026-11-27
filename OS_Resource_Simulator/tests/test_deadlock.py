import unittest, os, json
from tests.helpers import DATA
from ossim import deadlock as d
from ossim.utils import ValidationError

S = d.load_banker(os.path.join(DATA, "banker.json"))
A, M, V = S["allocation"], S["max"], S["available"]


class TestDeadlock(unittest.TestCase):
    def test_TC21_safe_state(self):
        safe, seq, _ = d.safety(A, M, V)
        self.assertTrue(safe)
        self.assertEqual(seq, ["P1", "P3", "P4", "P0", "P2"])

    def test_TC22_request_granted(self):
        ok, _ = d.request_resources(A, M, V, 1, [1, 0, 2])
        self.assertTrue(ok)

    def test_TC23_request_unsafe_denied(self):
        ok, msg = d.request_resources(A, M, V, 4, [3, 3, 0])
        self.assertFalse(ok); self.assertIn("UNSAFE", msg)

    def test_TC24_request_exceeds_need(self):
        ok, msg = d.request_resources(A, M, V, 0, [8, 0, 0])
        self.assertFalse(ok); self.assertIn("maximum", msg)

    def test_TC25_request_exceeds_available_waits(self):
        ok, msg = d.request_resources(A, M, [0, 0, 0], 1, [1, 0, 0])
        self.assertFalse(ok); self.assertIn("WAIT", msg)

    def test_TC26_unsafe_state(self):
        safe, seq, _ = d.safety([[1, 0], [0, 1]], [[2, 1], [1, 2]], [0, 0])
        self.assertFalse(safe); self.assertEqual(seq, [])

    def test_TC27_detection(self):
        with open(os.path.join(DATA, "deadlock_detect.json")) as f:
            x = json.load(f)
        self.assertEqual(d.detect_deadlock(x["allocation"], x["request"], x["available"]),
                         ["P1", "P2", "P3", "P4"])

    def test_TC28_no_deadlock_when_resources_free(self):
        self.assertEqual(d.detect_deadlock([[1], [1]], [[1], [1]], [2]), [])

    def test_TC29_invalid_states(self):
        with self.assertRaises(ValidationError):
            d.load_banker(os.path.join(DATA, "invalid_banker.json"))
        with self.assertRaises(ValidationError):
            d.validate_state([[1, 2]], [[3]], [1])          # dimension mismatch
        with self.assertRaises(ValidationError):
            d.validate_state([[-1]], [[3]], [1])            # negative
        with self.assertRaises(ValidationError):
            d.request_resources(A, M, V, 99, [0, 0, 0])     # bad pid
        with self.assertRaises(ValidationError):
            d.request_resources(A, M, V, 0, [1])            # bad length


if __name__ == "__main__":
    unittest.main()
