"""
Power Flow Calculation Module
Student: E21047
Description: Calculates power injections, line flows, and system losses
"""

import numpy as np

def construct_ybus(buses, transformers, lines):
    """
    Construct Y-bus matrix from line and transformer data
    Student: E21047
    
    Parameters:
    - buses: List of bus dictionaries
    - transformers: List of transformer dictionaries  
    - lines: List of transmission line dictionaries
    
    Returns:
    - Y_bus: Complex admittance matrix (n x n)
    """
    n_buses = len(buses)
    Y_bus = np.zeros((n_buses, n_buses), dtype=complex)
    
    # Process transformers
    for trans in transformers:
        i = trans['from_bus'] - 1  # Convert to 0-indexed
        j = trans['to_bus'] - 1
        
        r = trans['r_pu']
        x = trans['x_pu']
        g = trans['g_pu']
        b = trans['b_pu']
        
        # Series admittance
        z = complex(r, x)
        if abs(z) > 1e-10:
            y_series = 1.0 / z
        else:
            y_series = complex(0, 0)
        
        # Shunt admittance
        y_shunt = complex(g, b)
        
        # Fill Y-bus matrix
        Y_bus[i, i] += y_series + y_shunt / 2.0
        Y_bus[j, j] += y_series + y_shunt / 2.0
        Y_bus[i, j] -= y_series
        Y_bus[j, i] -= y_series
    
    # Process transmission lines
    for line in lines:
        i = line['from_bus'] - 1  # Convert to 0-indexed
        j = line['to_bus'] - 1
        
        r = line['r_pu']
        x = line['x_pu']
        g = line['g_pu']
        b = line['b_pu']
        
        # Series admittance
        z = complex(r, x)
        if abs(z) > 1e-10:
            y_series = 1.0 / z
        else:
            y_series = complex(0, 0)
        
        # Shunt admittance (half on each end)
        y_shunt = complex(g, b)
        
        # Fill Y-bus matrix
        Y_bus[i, i] += y_series + y_shunt / 2.0
        Y_bus[j, j] += y_series + y_shunt / 2.0
        Y_bus[i, j] -= y_series
        Y_bus[j, i] -= y_series
    
    return Y_bus


def calculate_power_injections(V, Y_bus):
    """
    Calculate power injections at all buses
    Student: E21047
    
    Parameters:
    - V: Complex voltage vector
    - Y_bus: Complex admittance matrix
    
    Returns:
    - P: Active power injections (array)
    - Q: Reactive power injections (array)
    """
    n = len(V)
    S = V * np.conj(Y_bus @ V)  # Complex power S = V * conj(I)
    P = np.real(S)
    Q = np.imag(S)
    return P, Q


def calculate_line_flows(V, Y_bus, buses, transformers, lines):
    """
    Calculate power flows through all lines and transformers
    Student: E21047
    
    Parameters:
    - V: Complex voltage vector
    - Y_bus: Complex admittance matrix
    - buses: List of bus dictionaries
    - transformers: List of transformer dictionaries
    - lines: List of transmission line dictionaries
    
    Returns:
    - flows: List of dictionaries containing line flow information
    """
    flows = []
    
    # Calculate flows through transformers
    for trans in transformers:
        i = trans['from_bus'] - 1
        j = trans['to_bus'] - 1
        
        r = trans['r_pu']
        x = trans['x_pu']
        g = trans['g_pu']
        b = trans['b_pu']
        
        z = complex(r, x)
        if abs(z) > 1e-10:
            y_series = 1.0 / z
        else:
            y_series = complex(0, 0)
        
        y_shunt = complex(g, b)
        
        # Current from i to j
        I_ij = (V[i] - V[j]) * y_series + V[i] * (y_shunt / 2.0)
        S_ij = V[i] * np.conj(I_ij)
        
        # Current from j to i
        I_ji = (V[j] - V[i]) * y_series + V[j] * (y_shunt / 2.0)
        S_ji = V[j] * np.conj(I_ji)
        
        flows.append({
            'type': 'Transformer',
            'from_bus': trans['from_bus'],
            'to_bus': trans['to_bus'],
            'P_from': np.real(S_ij),
            'Q_from': np.imag(S_ij),
            'P_to': np.real(S_ji),
            'Q_to': np.imag(S_ji),
            'P_loss': np.real(S_ij) + np.real(S_ji),
            'Q_loss': np.imag(S_ij) + np.imag(S_ji)
        })
    
    # Calculate flows through lines
    for line in lines:
        i = line['from_bus'] - 1
        j = line['to_bus'] - 1
        
        r = line['r_pu']
        x = line['x_pu']
        g = line['g_pu']
        b = line['b_pu']
        
        z = complex(r, x)
        if abs(z) > 1e-10:
            y_series = 1.0 / z
        else:
            y_series = complex(0, 0)
        
        y_shunt = complex(g, b)
        
        # Current from i to j
        I_ij = (V[i] - V[j]) * y_series + V[i] * (y_shunt / 2.0)
        S_ij = V[i] * np.conj(I_ij)
        
        # Current from j to i
        I_ji = (V[j] - V[i]) * y_series + V[j] * (y_shunt / 2.0)
        S_ji = V[j] * np.conj(I_ji)
        
        flows.append({
            'type': 'Line',
            'from_bus': line['from_bus'],
            'to_bus': line['to_bus'],
            'P_from': np.real(S_ij),
            'Q_from': np.imag(S_ij),
            'P_to': np.real(S_ji),
            'Q_to': np.imag(S_ji),
            'P_loss': np.real(S_ij) + np.real(S_ji),
            'Q_loss': np.imag(S_ij) + np.imag(S_ji)
        })
    
    return flows


def calculate_total_losses(flows):
    """
    Calculate total system losses
    Student: E21047
    
    Parameters:
    - flows: List of line flow dictionaries
    
    Returns:
    - total_P_loss: Total active power loss (MW)
    - total_Q_loss: Total reactive power loss (MVAr)
    """
    total_P_loss = sum(flow['P_loss'] for flow in flows)
    total_Q_loss = sum(flow['Q_loss'] for flow in flows)
    
    return total_P_loss, total_Q_loss
