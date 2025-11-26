"""
Newton-Raphson Load Flow Solver
Student: E21047
Description: Implements Full Newton-Raphson method for power flow analysis
"""

import numpy as np
from jacobian import construct_jacobian
from power_flow import construct_ybus, calculate_power_injections, calculate_line_flows, calculate_total_losses


class NewtonRaphsonLoadFlow:
    """
    Full Newton-Raphson Load Flow Solver
    Student: E21047
    """
    
    def __init__(self, data, tolerance=1e-4, max_iterations=100):
        """
        Initialize Newton-Raphson load flow solver
        
        Parameters:
        - data: Dictionary containing bus, transformer, and line data
        - tolerance: Convergence tolerance (default: 1e-4 p.u.)
        - max_iterations: Maximum number of iterations (default: 100)
        """
        self.data = data
        self.tolerance = tolerance
        self.max_iterations = max_iterations
        
        # Extract data
        self.buses = data['buses']
        self.transformers = data['transformers']
        self.lines = data['lines']
        self.base_mva = data.get('base_mva', 100.0)
        
        self.n_buses = len(self.buses)
        
        # Initialize voltage vectors
        self.V = np.ones(self.n_buses)  # Voltage magnitudes (p.u.)
        self.delta = np.zeros(self.n_buses)  # Voltage angles (radians)
        
        # Identify bus types
        self.slack_bus = None
        self.pv_buses = []
        self.pq_buses = []
        
        for i, bus in enumerate(self.buses):
            if bus['type'] == 'slack':
                self.slack_bus = i
            elif bus['type'] == 'PV':
                self.pv_buses.append(i)
            elif bus['type'] == 'PQ':
                self.pq_buses.append(i)
        
        # Y-bus matrix
        self.Y_bus = None
        
        # Results storage
        self.converged = False
        self.num_iterations = 0
        self.iteration_history = []
        
    def initialize_voltages(self):
        """
        Initialize voltages with flat start (except slack and PV buses)
        Student: E21047
        """
        for i, bus in enumerate(self.buses):
            if bus['type'] == 'slack':
                # Slack bus: fixed voltage magnitude and angle
                self.V[i] = bus['voltage_magnitude']
                self.delta[i] = np.deg2rad(bus['voltage_angle'])
            elif bus['type'] == 'PV':
                # PV bus: fixed voltage magnitude, flat start angle
                self.V[i] = bus['gen_voltage_setpoint']
                self.delta[i] = 0.0  # Flat start
            elif bus['type'] == 'PQ':
                # PQ bus: flat start for both magnitude and angle
                self.V[i] = 1.0
                self.delta[i] = 0.0
    
    def calculate_power_mismatches(self):
        """
        Calculate power mismatches at all buses
        Student: E21047
        
        Returns:
        - delta_P: Active power mismatches (array)
        - delta_Q: Reactive power mismatches (array)
        """
        # Calculate power injections
        V_complex = self.V * np.exp(1j * self.delta)
        P_calc, Q_calc = calculate_power_injections(V_complex, self.Y_bus)
        
        # Convert to per-unit (already in p.u. from Y-bus calculations)
        P_calc_pu = P_calc
        Q_calc_pu = Q_calc
        
        # Scheduled powers (convert from MW/MVAr to p.u.)
        P_sched = np.zeros(self.n_buses)
        Q_sched = np.zeros(self.n_buses)
        
        for i, bus in enumerate(self.buses):
            P_gen = bus.get('gen_mw', 0.0) / self.base_mva
            P_load = bus.get('load_mw', 0.0) / self.base_mva
            Q_gen = 0.0  # Calculated for PV and slack buses
            Q_load = bus.get('load_mvar', 0.0) / self.base_mva
            
            P_sched[i] = P_gen - P_load
            
            if bus['type'] == 'PQ':
                Q_sched[i] = Q_gen - Q_load
        
        # Power mismatches
        delta_P = P_sched - P_calc_pu
        delta_Q = Q_sched - Q_calc_pu
        
        return delta_P, delta_Q
    
    def solve(self):
        """
        Main Newton-Raphson solver loop
        Student: E21047
        
        Returns:
        - results: Dictionary containing voltage solutions and convergence info
        """
        print("="*80)
        print("Newton-Raphson Load Flow Analysis")
        print("Student ID: E21047")
        print("="*80)
        print(f"System: IEEE {self.n_buses}-Bus")
        print(f"Convergence Tolerance: {self.tolerance} p.u.")
        print(f"Base MVA: {self.base_mva}")
        print("="*80)
        
        # Step 1: Construct Y-bus matrix
        print("\nStep 1: Constructing Y-bus matrix...")
        self.Y_bus = construct_ybus(self.buses, self.transformers, self.lines)
        print("Y-bus matrix constructed successfully.")
        print(f"Y-bus size: {self.Y_bus.shape}")
        
        # Step 2: Initialize voltages (flat start)
        print("\nStep 2: Initializing voltages (flat start)...")
        self.initialize_voltages()
        print("Initial voltages:")
        for i in range(self.n_buses):
            print(f"  Bus {i+1}: V = {self.V[i]:.4f} p.u., angle = {np.rad2deg(self.delta[i]):.4f} deg")
        
        # Step 3: Iterative solution
        print("\nStep 3: Starting Newton-Raphson iterations...")
        print("-"*80)
        
        for iteration in range(self.max_iterations):
            # Calculate power mismatches
            delta_P, delta_Q = self.calculate_power_mismatches()
            
            # Build mismatch vector (exclude slack bus for P, exclude slack and PV for Q)
            pv_pq_buses = sorted(self.pv_buses + self.pq_buses)
            delta_P_vec = delta_P[pv_pq_buses]
            delta_Q_vec = delta_Q[self.pq_buses]
            
            mismatch = np.concatenate([delta_P_vec, delta_Q_vec])
            max_mismatch = np.max(np.abs(mismatch))
            
            # Store iteration data
            self.iteration_history.append({
                'iteration': iteration + 1,
                'max_mismatch': max_mismatch,
                'V': self.V.copy(),
                'delta': self.delta.copy()
            })
            
            print(f"Iteration {iteration + 1}: Max mismatch = {max_mismatch:.6f} p.u.")
            
            # Check convergence
            if max_mismatch < self.tolerance:
                self.converged = True
                self.num_iterations = iteration + 1
                print(f"\n*** Converged in {self.num_iterations} iterations ***")
                break
            
            # Construct Jacobian matrix
            J = construct_jacobian(self.V, self.delta, self.Y_bus, 
                                   self.pv_buses, self.pq_buses)
            
            # Solve for corrections: J * dx = mismatch
            try:
                dx = np.linalg.solve(J, mismatch)
            except np.linalg.LinAlgError:
                print("ERROR: Jacobian matrix is singular!")
                break
            
            # Update voltage angles and magnitudes
            n_pv_pq = len(pv_pq_buses)
            delta_delta = dx[0:n_pv_pq]
            delta_V = dx[n_pv_pq:]
            
            # Update angles for PV and PQ buses
            for idx, bus_idx in enumerate(pv_pq_buses):
                self.delta[bus_idx] += delta_delta[idx]
            
            # Update magnitudes for PQ buses only
            for idx, bus_idx in enumerate(self.pq_buses):
                self.V[bus_idx] += delta_V[idx]
            
            # Print details for iteration 2
            if iteration + 1 == 2:
                print("\n" + "="*80)
                print("DETAILED OUTPUT FOR ITERATION 2 (For Assignment Report)")
                print("="*80)
                print("\nBus Voltages after Iteration 2:")
                for i in range(self.n_buses):
                    print(f"  Bus {i+1} ({self.buses[i]['type']:>5}): " +
                          f"V = {self.V[i]:.6f} p.u., angle = {np.rad2deg(self.delta[i]):8.4f} deg")
                
                print("\nPower Mismatches (p.u.):")
                for i, bus_idx in enumerate(pv_pq_buses):
                    print(f"  Bus {bus_idx+1}: dP = {delta_P_vec[i]:9.6f}")
                for i, bus_idx in enumerate(self.pq_buses):
                    print(f"  Bus {bus_idx+1}: dQ = {delta_Q_vec[i]:9.6f}")
                
                print("\nJacobian Matrix (truncated to 5 decimal places):")
                print(np.array2string(J, precision=5, suppress_small=True))
                print("="*80 + "\n")
        
        if not self.converged:
            print(f"\nWARNING: Did not converge within {self.max_iterations} iterations")
        
        # Calculate final results
        return self.calculate_final_results()
    
    def calculate_final_results(self):
        """
        Calculate final power flows, losses, and prepare results
        Student: E21047
        
        Returns:
        - results: Complete results dictionary
        """
        print("\n" + "="*80)
        print("FINAL RESULTS")
        print("="*80)
        
        # Convert voltages to complex form
        V_complex = self.V * np.exp(1j * self.delta)
        
        # Calculate power injections
        P_calc, Q_calc = calculate_power_injections(V_complex, self.Y_bus)
        
        # Convert to MW/MVAr
        P_calc_mw = P_calc * self.base_mva
        Q_calc_mvar = Q_calc * self.base_mva
        
        # Calculate line flows
        flows = calculate_line_flows(V_complex, self.Y_bus, self.buses, 
                                     self.transformers, self.lines)
        
        # Convert flows to MW/MVAr
        for flow in flows:
            flow['P_from'] *= self.base_mva
            flow['Q_from'] *= self.base_mva
            flow['P_to'] *= self.base_mva
            flow['Q_to'] *= self.base_mva
            flow['P_loss'] *= self.base_mva
            flow['Q_loss'] *= self.base_mva
        
        # Calculate total losses
        total_P_loss, total_Q_loss = calculate_total_losses(flows)
        
        # Print bus voltages
        print("\nBus Voltages:")
        print(f"{'Bus':<5} {'Type':<8} {'V (p.u.)':<12} {'Angle (deg)':<15} " +
              f"{'P_gen (MW)':<15} {'Q_gen (MVAr)':<15}")
        print("-"*80)
        
        for i in range(self.n_buses):
            bus = self.buses[i]
            p_gen = P_calc_mw[i] + bus['load_mw']
            q_gen = Q_calc_mvar[i] + bus['load_mvar']
            
            print(f"{i+1:<5} {bus['type']:<8} {self.V[i]:<12.6f} " +
                  f"{np.rad2deg(self.delta[i]):<15.6f} " +
                  f"{p_gen:<15.4f} {q_gen:<15.4f}")
        
        # Print line flows
        print("\nLine/Transformer Power Flows:")
        print(f"{'Type':<12} {'From':<6} {'To':<6} {'P_from (MW)':<15} " +
              f"{'Q_from (MVAr)':<15} {'P_to (MW)':<15} {'Q_to (MVAr)':<15} " +
              f"{'Loss (MW)':<12}")
        print("-"*120)
        
        for flow in flows:
            print(f"{flow['type']:<12} {flow['from_bus']:<6} {flow['to_bus']:<6} " +
                  f"{flow['P_from']:<15.4f} {flow['Q_from']:<15.4f} " +
                  f"{flow['P_to']:<15.4f} {flow['Q_to']:<15.4f} " +
                  f"{flow['P_loss']:<12.6f}")
        
        # Print total losses
        print("\n" + "="*80)
        print(f"Total System Losses:")
        print(f"  Active Power Loss   : {total_P_loss:.6f} MW")
        print(f"  Reactive Power Loss : {total_Q_loss:.6f} MVAr")
        print("="*80)
        
        # Prepare results dictionary
        results = {
            'converged': self.converged,
            'num_iterations': self.num_iterations,
            'bus_voltages': {
                'magnitude': self.V.copy(),
                'angle_deg': np.rad2deg(self.delta.copy())
            },
            'power_generation': {
                'P_mw': P_calc_mw + np.array([bus['load_mw'] for bus in self.buses]),
                'Q_mvar': Q_calc_mvar + np.array([bus['load_mvar'] for bus in self.buses])
            },
            'line_flows': flows,
            'total_losses': {
                'P_loss_mw': total_P_loss,
                'Q_loss_mvar': total_Q_loss
            },
            'iteration_history': self.iteration_history
        }
        
        return results
