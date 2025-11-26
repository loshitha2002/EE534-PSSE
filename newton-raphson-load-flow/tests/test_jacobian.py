import unittest
from src.jacobian import construct_jacobian

class TestJacobian(unittest.TestCase):
    
    def setUp(self):
        # Sample data for testing
        self.bus_data = {
            'bus1': {'type': 'slack', 'V': 1.0, 'theta': 0.0},
            'bus2': {'type': 'PV', 'V': 1.02, 'theta': 0.05},
            'bus3': {'type': 'PQ', 'V': 0.98, 'theta': -0.1},
            # Add more bus data as needed
        }
        self.line_data = [
            {'from_bus': 'bus1', 'to_bus': 'bus2', 'impedance': 0.01},
            {'from_bus': 'bus2', 'to_bus': 'bus3', 'impedance': 0.02},
            # Add more line data as needed
        ]
    
    def test_construct_jacobian(self):
        J = construct_jacobian(self.bus_data, self.line_data)
        self.assertIsNotNone(J)
        self.assertEqual(len(J), 3)  # Adjust based on expected Jacobian size
        # Add more assertions to validate the Jacobian structure and values

if __name__ == '__main__':
    unittest.main()