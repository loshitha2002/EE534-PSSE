"""
Voltage Sensitivity Analysis Module
Student: E21047
Description: Analyzes the impact of load variations on system voltages
"""

import json
import os
import sys
import numpy as np
from copy import deepcopy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))

from newton_raphson import NewtonRaphsonLoadFlow


def perform_voltage_sensitivity_analysis(base_data_file, output_dir='../results'):
    """
    Perform voltage sensitivity analysis by varying loads
    Student: E21047
    
    Parameters:
    - base_data_file: Path to base case JSON file
    - output_dir: Directory to save results
    
    Returns:
    - sensitivity_results: Dictionary containing all sensitivity analysis results
    """
    print("="*80)
    print("VOLTAGE SENSITIVITY ANALYSIS")
    print("Student ID: E21047")
    print("="*80)
    
    # Load base case data
    with open(base_data_file, 'r') as f:
        base_data = json.load(f)
    
    # Identify load buses
    load_buses = []
    for bus in base_data['buses']:
        if bus['load_mw'] > 0 or bus['load_mvar'] > 0:
            load_buses.append(bus['bus_id'])
    
    print(f"\nLoad buses identified: {load_buses}")
    print(f"Number of buses: {len(base_data['buses'])}")
    
    # Variation percentages
    variations = [-0.10, 0.0, 0.10]  # -10%, 0%, +10%
    
    # Storage for results
    sensitivity_results = {
        'load_buses': load_buses,
        'variations': variations,
        'results': {},
        'statistics': {}
    }
    
    # Run base case first
    print("\n" + "-"*80)
    print("Running BASE CASE (0% variation)")
    print("-"*80)
    solver_base = NewtonRaphsonLoadFlow(base_data, tolerance=1e-4, max_iterations=100)
    base_results = solver_base.solve()
    base_voltages = base_results['bus_voltages']['magnitude']
    
    # For each load bus, vary its load and record voltages
    for load_bus_id in load_buses:
        print(f"\n{'='*80}")
        print(f"ANALYZING LOAD BUS {load_bus_id}")
        print(f"{'='*80}")
        
        load_bus_results = {
            'bus_id': load_bus_id,
            'variations': {},
            'voltage_changes': []
        }
        
        for var_pct in variations:
            print(f"\n{'-'*80}")
            print(f"Load variation: {var_pct*100:+.1f}%")
            print(f"{'-'*80}")
            
            # Create modified data
            modified_data = deepcopy(base_data)
            
            # Find and modify the load bus
            for bus in modified_data['buses']:
                if bus['bus_id'] == load_bus_id:
                    original_p = bus['load_mw']
                    original_q = bus['load_mvar']
                    
                    bus['load_mw'] = original_p * (1 + var_pct)
                    bus['load_mvar'] = original_q * (1 + var_pct)
                    
                    print(f"Bus {load_bus_id}:")
                    print(f"  P_load: {original_p:.2f} → {bus['load_mw']:.2f} MW")
                    print(f"  Q_load: {original_q:.2f} → {bus['load_mvar']:.2f} MVAr")
                    break
            
            # Run load flow with modified data
            solver = NewtonRaphsonLoadFlow(modified_data, tolerance=1e-4, max_iterations=100)
            results = solver.solve()
            
            if results['converged']:
                voltages = results['bus_voltages']['magnitude']
                
                # Store results
                load_bus_results['variations'][var_pct] = {
                    'converged': True,
                    'voltages': voltages.tolist(),
                    'angles': results['bus_voltages']['angle_deg'].tolist(),
                    'num_iterations': results['num_iterations']
                }
                
                print(f"[OK] Converged in {results['num_iterations']} iterations")
                print("\nVoltage magnitudes (p.u.):")
                for i, v in enumerate(voltages):
                    print(f"  Bus {i+1}: {v:.6f}")
            else:
                print("[ERROR] Did not converge")
                load_bus_results['variations'][var_pct] = {
                    'converged': False
                }
        
        # Calculate statistics for this load bus
        voltages_matrix = []
        for var_pct in variations:
            if load_bus_results['variations'][var_pct]['converged']:
                voltages_matrix.append(load_bus_results['variations'][var_pct]['voltages'])
        
        if len(voltages_matrix) > 0:
            voltages_array = np.array(voltages_matrix)  # Shape: (num_variations, num_buses)
            
            # Calculate variance and std dev for each bus across variations
            variance = np.var(voltages_array, axis=0)
            std_dev = np.std(voltages_array, axis=0)
            
            load_bus_results['statistics'] = {
                'variance': variance.tolist(),
                'std_dev': std_dev.tolist(),
                'mean_variance': float(np.mean(variance)),
                'max_variance': float(np.max(variance)),
                'total_voltage_deviation': float(np.sum(std_dev))
            }
            
            print(f"\n{'='*80}")
            print(f"STATISTICS FOR LOAD BUS {load_bus_id}")
            print(f"{'='*80}")
            print("\nVoltage Variance and Standard Deviation at each bus:")
            print(f"{'Bus':<6} {'Variance':<15} {'Std Dev':<15}")
            print("-"*40)
            for i in range(len(variance)):
                print(f"{i+1:<6} {variance[i]:<15.8f} {std_dev[i]:<15.8f}")
            
            print(f"\nMean Variance: {load_bus_results['statistics']['mean_variance']:.8f}")
            print(f"Max Variance: {load_bus_results['statistics']['max_variance']:.8f}")
            print(f"Total Voltage Deviation: {load_bus_results['statistics']['total_voltage_deviation']:.8f}")
        
        sensitivity_results['results'][load_bus_id] = load_bus_results
    
    # Rank load buses by their impact on system voltages
    print(f"\n{'='*80}")
    print("SENSITIVITY RANKING")
    print(f"{'='*80}")
    
    ranking = []
    for load_bus_id in load_buses:
        if 'statistics' in sensitivity_results['results'][load_bus_id]:
            stats = sensitivity_results['results'][load_bus_id]['statistics']
            ranking.append({
                'bus_id': load_bus_id,
                'impact_score': stats['total_voltage_deviation']
            })
    
    # Sort by impact score (descending)
    ranking.sort(key=lambda x: x['impact_score'], reverse=True)
    sensitivity_results['ranking'] = ranking
    
    print("\nLoad buses ranked by impact on system voltages:")
    print(f"{'Rank':<6} {'Bus':<6} {'Impact Score':<20}")
    print("-"*40)
    for i, item in enumerate(ranking):
        print(f"{i+1:<6} {item['bus_id']:<6} {item['impact_score']:<20.8f}")
    
    if ranking:
        print(f"\n*** Bus {ranking[0]['bus_id']} has the HIGHEST influence on system voltages ***")
    
    # Save results
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, 'E21047_sensitivity_analysis.json')
    
    with open(output_file, 'w') as f:
        json.dump(sensitivity_results, f, indent=2)
    
    print(f"\n[OK] Sensitivity analysis results saved to: {output_file}")
    
    return sensitivity_results


def main():
    """
    Main function to run voltage sensitivity analysis
    Student: E21047
    """
    print("\n")
    print("*" * 80)
    print("VOLTAGE SENSITIVITY ANALYSIS")
    print("IEEE 9-Bus System")
    print("*" * 80)
    print("Student ID: E21047")
    print("*" * 80)
    print("\n")
    
    # Path to data file
    data_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                             'data', 'ieee_9_bus.json')
    
    results_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'results')
    
    # Perform sensitivity analysis
    sensitivity_results = perform_voltage_sensitivity_analysis(data_file, results_dir)
    
    print("\n" + "="*80)
    print("SENSITIVITY ANALYSIS COMPLETE")
    print("="*80)


if __name__ == "__main__":
    main()
