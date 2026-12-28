import unittest
from hosting_audit import select

class SelectTests(unittest.TestCase):
    def test_unique_allocation(self):
        a = {"allocation": {"ip": "192.0.2.1", "port": 25565}}
        b = {"allocation": {"ip": "192.0.2.1", "port": 25566}}
        self.assertIs(select([a,b], "192.0.2.1:25566"), b)
    def test_resolved_address(self):
        a = {"allocation": {"ip": "0.0.0.0", "resolved_ip": "192.0.2.1", "port": 25565}}
        self.assertIs(select([a], "192.0.2.1:25565"), a)
    def test_ambiguous_or_missing(self):
        a = {"allocation": {"ip": "192.0.2.1", "port": 25565}}
        for rows in ([], [a, a]):
            with self.assertRaises(RuntimeError):
                select(rows, "192.0.2.1:25565")
if __name__ == "__main__":
    unittest.main()
