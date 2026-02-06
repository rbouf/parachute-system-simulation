# Parachute Descent Optimization

A numerical physics simulation to determine the minimum parachute radius required for safe landing conditions.

## Problem Statement
Calculate the smallest parachute radius that ensures a landing velocity ≤ 3 m/s from 2000m altitude, considering:
- Time-varying drag coefficient during deployment
- Exponential atmospheric density decay
- Mass: 20 kg

## Methodology
1. **Physics Modeling**: Equations of motion with quadratic drag
2. **Numerical Integration**: Euler method for descent simulation
3. **Optimization**: Bisection search to find minimum radius
4. **Visualization**: Trajectory plots and deployment analysis

## Key Results
- **Optimal radius**: [X.XX] m
- **Impact velocity**: [X.XX] m/s (≤ 3 m/s target)
- **Descent time**: [XXX] seconds

## Technologies
- Python 3.x
- NumPy (numerical computations)
- Matplotlib (visualization)

## How to Run
```bash
python parachute_optimization.py
