import io
import unittest
from membrane_lab import read_trials, summarize

HEADER = "sample,area_cm2,volume_ml,duration_min,feed_mg_l,permeate_mg_l\n"


class MembraneLabTests(unittest.TestCase):
    def test_units_and_replicates(self):
        rows = list(summarize(read_trials(io.StringIO(HEADER + "A,10,20,30,100,10\nA,10,30,30,100,20\n"))))
        self.assertEqual(rows, [("A", 2, 50.0, 14.142, 85.0, 7.071)])

    def test_single_trial_and_negative_apparent_rejection(self):
        rows = list(summarize(read_trials(io.StringIO(HEADER + "A,10,0,10,100,110\n"))))
        self.assertEqual(rows, [("A", 1, 0.0, "", -10.0, "")])

    def test_invalid_inputs(self):
        for row in ("A,10,20,0,100,10", "A,10,nan,30,100,10", "A,10,20,30,100", ",10,20,30,100,10"):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "CSV line 2"):
                list(read_trials(io.StringIO(HEADER + row + "\n")))

    def test_empty_csv(self):
        with self.assertRaisesRegex(ValueError, "no trials"):
            list(summarize(read_trials(io.StringIO(HEADER))))


if __name__ == "__main__":
    unittest.main()
