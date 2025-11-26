"""
Main Program - Newton-Raphson Load Flow Analysis
Student: E21047
Course: EE534 - Power System Analysis
Assignment: Development and Comparative Analysis of Load Flow Algorithms
System: IEEE 9-Bus Test System

Description: This program implements a Full Newton-Raphson load flow solver
from first principles. It constructs the Y-bus matrix and Jacobian matrix
programmatically and solves the power flow equations iteratively.
"""

import json
import sys
import os
from datetime import datetime

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from newton_raphson import NewtonRaphsonLoadFlow


def main():
    """
    Main function to run Newton-Raphson load flow analysis
    Student: E21047
    """
    print("\n")
    print("*" * 80)
    print("IEEE 9-BUS LOAD FLOW ANALYSIS")
    print("Full Newton-Raphson Method")
    print("*" * 80)
    print(f"Student ID: E21047")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("*" * 80)
    print("\n")
    
    # Load system data from JSON file
    data_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                             'data', 'ieee_9_bus.json')
    
    try:
        with open(data_file, 'r') as f:
            system_data = json.load(f)
        print(f"[OK] System data loaded successfully from: {data_file}\n")
    except FileNotFoundError:
        print(f"ERROR: Data file not found: {data_file}")
        return
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON format: {e}")
        return
    
    # Get convergence tolerance from data file or use default
    tolerance = system_data.get('convergence_tolerance', 1e-4)
    
    # Create Newton-Raphson solver instance
    solver = NewtonRaphsonLoadFlow(system_data, tolerance=tolerance, max_iterations=100)
    
    # Run load flow analysis
    results = solver.solve()
    
    # Save results to file
    results_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'results')
    os.makedirs(results_dir, exist_ok=True)
    
    results_file = os.path.join(results_dir, 'E21047_loadflow_results.json')
    
    # Convert numpy arrays to lists for JSON serialization
    results_json = {
        'student_id': 'E21047',
        'timestamp': datetime.now().isoformat(),
        'converged': results['converged'],
        'num_iterations': results['num_iterations'],
        'tolerance': tolerance,
        'bus_voltages': {
            'magnitude': results['bus_voltages']['magnitude'].tolist(),
            'angle_deg': results['bus_voltages']['angle_deg'].tolist()
        },
        'power_generation': {
            'P_mw': results['power_generation']['P_mw'].tolist(),
            'Q_mvar': results['power_generation']['Q_mvar'].tolist()
        },
        'line_flows': results['line_flows'],
        'total_losses': results['total_losses']
    }
    
    with open(results_file, 'w') as f:
        json.dump(results_json, f, indent=2)
    
    print(f"\n[OK] Results saved to: {results_file}")
    
    # Print summary
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)
    if results['converged']:
        print(f"[OK] Solution converged in {results['num_iterations']} iterations")
        print(f"[OK] Maximum mismatch < {tolerance} p.u.")
    else:
        print("[ERROR] Solution did not converge")
    print("="*80)


if __name__ == "__main__":
    main()
