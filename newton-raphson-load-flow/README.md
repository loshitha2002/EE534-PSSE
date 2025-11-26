# Newton-Raphson Load Flow Analysis - IEEE 9-Bus System

**Student ID:** E21047  
**Course:** EE534 - Power System Analysis  
**Assignment:** Development and Comparative Analysis of Load Flow Algorithms

## Overview

This project implements a **Full Newton-Raphson load flow solver** from first principles for the IEEE 9-Bus test system. The implementation includes:

- Y-bus matrix construction from line and transformer data
- Jacobian matrix calculation (J1, J2, J3, J4 submatrices)
- Iterative Newton-Raphson solver with flat start initialization
- Power flow calculations (line flows and system losses)
- Voltage sensitivity analysis under load variations

## Installation

1. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

   Required packages:
   - numpy (for matrix operations)
   - pandas (for data handling)
   - matplotlib (for plotting)
   - scipy (for numerical methods)

## Usage

### Task 1: Run Load Flow Analysis

Run the main Newton-Raphson load flow program:

```bash
cd newton-raphson-load-flow
python src/main.py
```

This will:
- Load IEEE 9-bus data from `data/ieee_9_bus.json`
- Construct Y-bus matrix from line/transformer parameters
- Initialize voltages with flat start (1.0 p.u., 0°)
- Solve power flow using Newton-Raphson method
- Display iteration 2 detailed results (for assignment report)
- Show final bus voltages, line flows, and system losses
- Save results to `results/E21047_loadflow_results.json`

### Task 3: Voltage Sensitivity Analysis

Run the voltage sensitivity analysis:

```bash
python analysis/voltage_sensitivity.py
```

This will:
- Vary each load bus's P and Q by -10%, 0%, +10%
- Record voltage magnitudes at all buses for each case
- Calculate variance and standard deviation
- Rank load buses by their influence on system voltages
- Save results to `results/E21047_sensitivity_analysis.json`

## Key Implementation Details

### 1. Y-bus Matrix Construction

The Y-bus matrix is constructed programmatically from transformers and transmission lines using admittance calculations.

### 2. Jacobian Matrix

The Jacobian has four submatrices:
- **J1 = ∂P/∂δ:** Partial derivatives of active power w.r.t. angles
- **J2 = ∂P/∂V:** Partial derivatives of active power w.r.t. voltage magnitudes
- **J3 = ∂Q/∂δ:** Partial derivatives of reactive power w.r.t. angles
- **J4 = ∂Q/∂V:** Partial derivatives of reactive power w.r.t. voltage magnitudes

### 3. Newton-Raphson Algorithm

**Iteration Steps:**
1. Calculate power mismatches
2. Check convergence (tolerance: 1e-4 p.u.)
3. Construct Jacobian matrix
4. Solve linear system
5. Update voltages
6. Repeat until convergence

## Important Notes

1. **Understand the Code:** Read through each module and understand the algorithms
2. **Customize:** Personalize comments and add your understanding
3. **Flowchart:** Create a flowchart showing the program flow with line numbers
4. **Screenshots:** Run the program and take screenshots with student ID visible
5. **Report:** Use outputs to write analysis in your own words

## Academic Integrity

This code is provided to help you **learn and understand** the Newton-Raphson method. Make sure you:
- Understand every line of code
- Can explain the algorithms
- Write your report in your own words

**Student:** E21047  
**Assignment Deadline:** 6th February 2026
