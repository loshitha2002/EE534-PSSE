import json
import numpy as np
import matplotlib.pyplot as plt

def load_psse_results(file_path):
    with open(file_path, 'r') as file:
        return json.load(file)

def compare_results(nr_results, psse_results):
    comparison = {
        'bus': [],
        'nr_voltage': [],
        'psse_voltage': [],
        'voltage_difference': [],
        'nr_angle': [],
        'psse_angle': [],
        'angle_difference': []
    }

    for bus in nr_results['buses']:
        bus_id = bus['id']
        nr_voltage = bus['voltage']
        nr_angle = bus['angle']

        psse_bus = next((b for b in psse_results['buses'] if b['id'] == bus_id), None)
        if psse_bus:
            psse_voltage = psse_bus['voltage']
            psse_angle = psse_bus['angle']

            comparison['bus'].append(bus_id)
            comparison['nr_voltage'].append(nr_voltage)
            comparison['psse_voltage'].append(psse_voltage)
            comparison['voltage_difference'].append(nr_voltage - psse_voltage)
            comparison['nr_angle'].append(nr_angle)
            comparison['psse_angle'].append(psse_angle)
            comparison['angle_difference'].append(nr_angle - psse_angle)

    return comparison

def plot_comparison(comparison):
    bus_ids = comparison['bus']
    x = np.arange(len(bus_ids))

    plt.figure(figsize=(12, 6))

    plt.subplot(1, 2, 1)
    plt.bar(x - 0.2, comparison['nr_voltage'], 0.4, label='NR Voltage')
    plt.bar(x + 0.2, comparison['psse_voltage'], 0.4, label='PSSE Voltage')
    plt.xticks(x, bus_ids)
    plt.xlabel('Bus ID')
    plt.ylabel('Voltage (p.u.)')
    plt.title('Voltage Comparison')
    plt.legend()

    plt.subplot(1, 2, 2)
    plt.bar(x - 0.2, comparison['nr_angle'], 0.4, label='NR Angle')
    plt.bar(x + 0.2, comparison['psse_angle'], 0.4, label='PSSE Angle')
    plt.xticks(x, bus_ids)
    plt.xlabel('Bus ID')
    plt.ylabel('Angle (degrees)')
    plt.title('Angle Comparison')
    plt.legend()

    plt.tight_layout()
    plt.show()

def main():
    nr_results_path = '../data/ieee_9_bus.json'  # Replace with actual NR results path
    psse_results_path = '../data/psse_results.json'

    nr_results = load_psse_results(nr_results_path)
    psse_results = load_psse_results(psse_results_path)

    comparison = compare_results(nr_results, psse_results)
    plot_comparison(comparison)

if __name__ == "__main__":
    main()