import unittest
from src.power_flow import compute_bus_voltages, compute_power_mismatches, compute_line_flows

class TestPowerFlow(unittest.TestCase):

    def setUp(self):
        # Sample data for testing
        self.bus_data = {
            'bus1': {'voltage': 1.0, 'angle': 0.0, 'load': 100},
            'bus2': {'voltage': 1.0, 'angle': 0.0, 'load': 150},
            'bus3': {'voltage': 1.0, 'angle': 0.0, 'load': 200},
        }
        self.line_data = {
            'line1': {'from_bus': 'bus1', 'to_bus': 'bus2', 'impedance': 0.01},
            'line2': {'from_bus': 'bus2', 'to_bus': 'bus3', 'impedance': 0.01},
        }

    def test_compute_bus_voltages(self):
        voltages = compute_bus_voltages(self.bus_data)
        self.assertEqual(len(voltages), len(self.bus_data))

    def test_compute_power_mismatches(self):
        mismatches = compute_power_mismatches(self.bus_data)
        self.assertIsInstance(mismatches, dict)

    def test_compute_line_flows(self):
        flows = compute_line_flows(self.line_data, self.bus_data)
        self.assertEqual(len(flows), len(self.line_data))

if __name__ == '__main__':
    unittest.main()