import unittest
from src.newton_raphson import NewtonRaphson
from src.utils.bus_data import load_bus_data
from src.utils.line_data import load_line_data

class TestNewtonRaphson(unittest.TestCase):

    def setUp(self):
        self.bus_data = load_bus_data('data/ieee_9_bus.json')
        self.line_data = load_line_data('data/ieee_9_bus.json')
        self.nr = NewtonRaphson(self.bus_data, self.line_data)

    def test_initialization(self):
        self.assertIsNotNone(self.nr)
        self.assertEqual(len(self.nr.buses), len(self.bus_data))
        self.assertEqual(len(self.nr.lines), len(self.line_data))

    def test_power_flow_convergence(self):
        self.nr.run_load_flow()
        self.assertTrue(self.nr.converged, "Newton-Raphson did not converge")

    def test_voltage_magnitude(self):
        self.nr.run_load_flow()
        for bus in self.nr.buses:
            self.assertGreater(bus.voltage_magnitude, 0, "Voltage magnitude should be positive")

    def test_voltage_angle(self):
        self.nr.run_load_flow()
        for bus in self.nr.buses:
            self.assertIsInstance(bus.voltage_angle, float, "Voltage angle should be a float")

if __name__ == '__main__':
    unittest.main()