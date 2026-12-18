import unittest
from core import analyze,parse,percentile
CSV="""case_id,activity,timestamp
A,Done,2026-01-01T10:00:00Z
A,Start,2026-01-01T09:00:00Z
A,Review,2026-01-01T09:20:00Z
B,Start,2026-01-01T09:00:00+00:00
B,Done,2026-01-01T09:30:00+00:00"""
class ProcessTests(unittest.TestCase):
    def test_order_and_metrics(self):
        r=analyze(CSV)
        self.assertEqual(r["case_count"],2)
        self.assertEqual(r["baseline_median"],45)
        self.assertEqual(r["cases"][0]["events"][0]["activity"],"Start")
        self.assertEqual(r["edges"][0]["total"],40)
    def test_scenario(self):
        r=analyze(CSV,"Start",50)
        self.assertEqual(r["scenario_median"],32.5)
        self.assertLessEqual(r["scenario_p90"],r["baseline_p90"])
    def test_timezone(self):
        self.assertEqual(len(parse("case_id,activity,timestamp\nA,X,2026-01-01T10:00:00+01:00")["A"]),1)
    def test_invalid(self):
        for text in ["bad","case_id,activity,timestamp\nA,X,2026-01-01T10:00:00",
                     "case_id,activity,timestamp\nA,X,2026-01-01T10:00:00Z\nA,X,2026-01-01T10:00:00Z"]:
            with self.assertRaises(ValueError):parse(text)
        with self.assertRaises(ValueError):analyze(CSV,"Start",float("nan"))
    def test_percentile(self):
        self.assertEqual(percentile([0,10],.9),9)
if __name__=="__main__":unittest.main()
