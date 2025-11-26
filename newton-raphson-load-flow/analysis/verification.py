import json
import numpy as np

def load_results(file_path):
    with open(file_path, 'r') as file:
        return json.load(file)

def verify_results(calculated_results, expected_results, tolerance=1e-5):
    for bus in calculated_results['buses']:
        bus_id = bus['id']
        calculated_voltage = bus['voltage']
        expected_voltage = expected_results['buses'][bus_id]['voltage']
        if not np.isclose(calculated_voltage, expected_voltage, atol=tolerance):
            print(f"Voltage mismatch at Bus {bus_id}: "
                  f"Calculated = {calculated_voltage}, Expected = {expected_voltage}")
            return False

    print("All bus voltages verified successfully.")
    return True

def main():
    calculated_results = load_results('../results/calculated_results.json')
    expected_results = load_results('../data/psse_results.json')

    verification_success = verify_results(calculated_results, expected_results)
    if verification_success:
        print("Verification passed.")
    else:
        print("Verification failed.")

if __name__ == "__main__":
    main()