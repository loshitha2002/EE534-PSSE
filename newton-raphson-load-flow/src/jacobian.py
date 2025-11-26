"""
Jacobian Matrix Construction Module
Student: E21047
Description: Constructs the Jacobian matrix (J1, J2, J3, J4) for Newton-Raphson method
"""

import numpy as np


def construct_jacobian(V, delta, Y_bus, pv_buses, pq_buses):
    """
    Construct Jacobian matrix for Newton-Raphson load flow
    Student: E21047
    
    The Jacobian has the structure:
    J = [ J1  J2 ]
        [ J3  J4 ]
    
    Where:
    - J1 = dP/d(delta) : Partial derivatives of P with respect to angles
    - J2 = dP/dV : Partial derivatives of P with respect to voltage magnitudes
    - J3 = dQ/d(delta) : Partial derivatives of Q with respect to angles
    - J4 = dQ/dV : Partial derivatives of Q with respect to voltage magnitudes
    
    Parameters:
    - V: Voltage magnitudes (array)
    - delta: Voltage angles in radians (array)
    - Y_bus: Complex admittance matrix
    - pv_buses: List of PV bus indices (0-indexed)
    - pq_buses: List of PQ bus indices (0-indexed)
    
    Returns:
    - J: Jacobian matrix
    """
    n = len(V)
    G = np.real(Y_bus)  # Conductance matrix
    B = np.imag(Y_bus)  # Susceptance matrix
    
    # Initialize submatrices
    J1 = np.zeros((n, n))
    J2 = np.zeros((n, n))
    J3 = np.zeros((n, n))
    J4 = np.zeros((n, n))
    
    # Calculate J1: dP/d(delta)
    for i in range(n):
        for j in range(n):
            if i == j:
                # Diagonal elements
                sum_val = 0.0
                for k in range(n):
                    if k != i:
                        sum_val += V[k] * (G[i,k] * np.sin(delta[i] - delta[k]) - 
                                           B[i,k] * np.cos(delta[i] - delta[k]))
                J1[i, i] = -V[i] * sum_val
            else:
                # Off-diagonal elements
                J1[i, j] = V[i] * V[j] * (G[i,j] * np.sin(delta[i] - delta[j]) - 
                                           B[i,j] * np.cos(delta[i] - delta[j]))
    
    # Calculate J2: dP/dV
    for i in range(n):
        for j in range(n):
            if i == j:
                # Diagonal elements
                sum_val = 0.0
                for k in range(n):
                    if k != i:
                        sum_val += V[k] * (G[i,k] * np.cos(delta[i] - delta[k]) + 
                                           B[i,k] * np.sin(delta[i] - delta[k]))
                J2[i, i] = V[i] * G[i,i] + sum_val
            else:
                # Off-diagonal elements
                J2[i, j] = V[i] * (G[i,j] * np.cos(delta[i] - delta[j]) + 
                                   B[i,j] * np.sin(delta[i] - delta[j]))
    
    # Calculate J3: dQ/d(delta)
    for i in range(n):
        for j in range(n):
            if i == j:
                # Diagonal elements
                sum_val = 0.0
                for k in range(n):
                    if k != i:
                        sum_val += V[k] * (G[i,k] * np.cos(delta[i] - delta[k]) + 
                                           B[i,k] * np.sin(delta[i] - delta[k]))
                J3[i, i] = V[i] * sum_val
            else:
                # Off-diagonal elements
                J3[i, j] = -V[i] * V[j] * (G[i,j] * np.cos(delta[i] - delta[j]) + 
                                            B[i,j] * np.sin(delta[i] - delta[j]))
    
    # Calculate J4: dQ/dV
    for i in range(n):
        for j in range(n):
            if i == j:
                # Diagonal elements
                sum_val = 0.0
                for k in range(n):
                    if k != i:
                        sum_val += V[k] * (G[i,k] * np.sin(delta[i] - delta[k]) - 
                                           B[i,k] * np.cos(delta[i] - delta[k]))
                J4[i, i] = -V[i] * B[i,i] + sum_val
            else:
                # Off-diagonal elements
                J4[i, j] = V[i] * (G[i,j] * np.sin(delta[i] - delta[j]) - 
                                   B[i,j] * np.cos(delta[i] - delta[j]))
    
    # Extract only the rows and columns for unknown variables
    # Rows: all buses except slack for P equations, only PQ buses for Q equations
    # Columns: all buses except slack for delta, only PQ buses for V
    
    # For P equations: exclude slack bus (bus 0)
    pv_pq_buses = sorted(pv_buses + pq_buses)
    
    # Extract J1: rows = PV+PQ buses, cols = PV+PQ buses
    J1_reduced = J1[np.ix_(pv_pq_buses, pv_pq_buses)]
    
    # Extract J2: rows = PV+PQ buses, cols = PQ buses
    J2_reduced = J2[np.ix_(pv_pq_buses, pq_buses)]
    
    # Extract J3: rows = PQ buses, cols = PV+PQ buses
    J3_reduced = J3[np.ix_(pq_buses, pv_pq_buses)]
    
    # Extract J4: rows = PQ buses, cols = PQ buses
    J4_reduced = J4[np.ix_(pq_buses, pq_buses)]
    
    # Construct full Jacobian
    n_pv_pq = len(pv_pq_buses)
    n_pq = len(pq_buses)
    
    J = np.zeros((n_pv_pq + n_pq, n_pv_pq + n_pq))
    J[0:n_pv_pq, 0:n_pv_pq] = J1_reduced
    J[0:n_pv_pq, n_pv_pq:n_pv_pq+n_pq] = J2_reduced
    J[n_pv_pq:n_pv_pq+n_pq, 0:n_pv_pq] = J3_reduced
    J[n_pv_pq:n_pv_pq+n_pq, n_pv_pq:n_pv_pq+n_pq] = J4_reduced
    
    return J
