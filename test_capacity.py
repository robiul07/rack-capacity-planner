import unittest
from capacity import Rack, Device, plan

class CapacityTests(unittest.TestCase):
    def setUp(self):
        self.racks = [Rack("R1", 42, 1000)]
    def test_clean(self):
        r = plan(self.racks, [Device("A","R1",1,2,300)])
        self.assertEqual(r["racks"][0]["free_u"], 40)
        self.assertEqual(r["status"], "OK")
    def test_overlap(self):
        r = plan(self.racks, [Device("A","R1",1,2,100),Device("B","R1",2,1,100)])
        self.assertIn("collision", r["issues"][0])
    def test_power(self):
        self.assertIn("budget exceeded", plan(self.racks,[Device("A","R1",1,1,1100)])["issues"][0])
    def test_height(self):
        self.assertIn("exceeds rack height", plan(self.racks,[Device("A","R1",42,2,100)])["issues"][0])
    def test_unknown_rack(self):
        self.assertIn("unknown rack", plan(self.racks,[Device("A","R2",1,1,100)])["issues"][0])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            plan(self.racks,[Device("A","R1",1,1,100)]*2)
    def test_bad_power(self):
        with self.assertRaises(ValueError):
            plan(self.racks,[Device("A","R1",1,1,float("nan"))])

if __name__ == "__main__":
    unittest.main()
