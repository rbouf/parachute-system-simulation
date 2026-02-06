import numpy as np
import matplotlib.pyplot as plt

#==============================
#Physical parameters
#==============================
m = 20.0             #kg, total mass
g = 9.81             #m/s², gravitational acceleration
rho0 = 1.225         #kg/m³, air density at sea level
H = 8500.0           #m, atmospheric scale height
deploy_time = 30.0   #s, linear parachute deployment time
y0 = 2000.0          #m, deployment altitude
v_max = 3.0          #m/s, maximum acceptable landing speed

#==============================
#Simulation parameters
#==============================
dt = 0.01            #s, time step
t_max = 500          #s, maximum simulation time
n_steps = int(t_max/dt)  #total number of time steps

#==============================
#Linear drag coefficient function
#==============================
def cd_function(time):
    """
    Drag coefficient increases linearly from 0.5 to 1.4 during deployment.
    
    Parameters:
    -----------
    time : float
        Current simulation time in seconds
        
    Returns:
    --------
    cd : float
        Current drag coefficient
    """
    cd_min = 0.5
    cd_max = 1.4
    if time < deploy_time:
        #Linear interpolation during deployment
        return cd_min + (cd_max - cd_min)*(time/deploy_time)
    else:
        #Fully deployed parachute
        return cd_max

#==============================
#Fall simulation for a given radius
#==============================
def simulate_fall(radius):
    """
    Simulate parachute descent for a given parachute radius.
    
    Parameters:
    -----------
    radius : float
        Parachute radius in meters
        
    Returns:
    --------
    final_velocity : float
        Velocity at ground impact in m/s
    """
    area = np.pi*radius**2
    velocity = 0.0
    altitude = y0
    time = 0.0
    
    for _ in range(n_steps):
        cd = cd_function(time)
        #Exponential air density decay with altitude
        air_density = rho0*np.exp(-altitude/H)
        #Net acceleration: gravity - drag
        acceleration = g - 0.5*air_density*area*cd*velocity**2/m
        velocity += acceleration*dt
        altitude -= velocity*dt
        time += dt
        
        if altitude <= 0:
            break
            
    return velocity  #impact velocity

#==============================
#Minimum radius search (bisection method)
#==============================
R_min = 0.1   #m, minimum radius to test
R_max = 50.0  #m, maximum radius to test
tolerance = 0.001  #m, solution tolerance

print("Searching for minimum parachute radius...")
print(f"Target impact velocity: {v_max} m/s")
print(f"Bisection tolerance: {tolerance} m")

iteration = 0
while R_max - R_min > tolerance:
    iteration += 1
    R_mid = (R_min + R_max)/2
    v_final = simulate_fall(R_mid)
    
    if v_final > v_max:
        #Too fast - need larger parachute
        R_min = R_mid
    else:
        #Acceptable speed - try smaller parachute
        R_max = R_mid

R_solution = (R_min + R_max)/2
v_final_solution = simulate_fall(R_solution)

print("\n"+"="*50)
print(f"OPTIMAL SOLUTION FOUND:")
print(f"Minimum parachute radius: {R_solution:.3f} m")
print(f"Final impact velocity: {v_final_solution:.3f} m/s")
print(f"Parachute area: {np.pi*R_solution**2:.3f} m²")
print("="*50)

#==============================
#Final simulation with optimal radius
#==============================
A_solution = np.pi*R_solution**2
velocity = np.zeros(n_steps+1)
altitude = np.zeros(n_steps+1)
time_array = np.zeros(n_steps+1)

velocity[0] = 0.0
altitude[0] = y0

#Run full simulation storing all values
for i in range(n_steps):
    cd = cd_function(time_array[i])
    air_density = rho0*np.exp(-altitude[i]/H)
    acceleration = g - 0.5*air_density*A_solution*cd*velocity[i]**2/m
    
    velocity[i+1] = velocity[i] + acceleration*dt
    altitude[i+1] = altitude[i] - velocity[i]*dt
    time_array[i+1] = time_array[i] + dt
    
    if altitude[i+1] <= 0:
        #Ground impact - trim arrays
        altitude[i+1] = 0
        time_array = time_array[:i+2]
        velocity = velocity[:i+2]
        altitude = altitude[:i+2]
        break

#==============================
#Calculate additional metrics
#==============================
total_fall_time = time_array[-1]
max_velocity = np.max(velocity)
terminal_velocity = velocity[-1]  #Approximately terminal velocity

print(f"\nSIMULATION METRICS:")
print(f"Total fall time: {total_fall_time:.1f} s")
print(f"Maximum velocity: {max_velocity:.2f} m/s")
print(f"Terminal velocity: {terminal_velocity:.2f} m/s")

#==============================
#Plotting results
#==============================
plt.figure(figsize=(15,5))

#1. Velocity profile (full trajectory)
plt.subplot(1,3,1)
plt.plot(time_array, velocity, color='blue', linewidth=2)
plt.xlabel("Time (s)", fontsize=11)
plt.ylabel("Velocity (m/s)", fontsize=11)
plt.title("Velocity vs Time (Full Trajectory)", fontsize=12, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.axhline(y=v_max, color='red', linestyle='--', alpha=0.7, label=f'Target: {v_max} m/s')
plt.legend()

#2. Deployment phase (first 30 seconds)
plt.subplot(1,3,2)
deployment_mask = time_array <= 30
plt.plot(time_array[deployment_mask], velocity[deployment_mask], color='red', linewidth=2)
plt.xlabel("Time (s)", fontsize=11)
plt.ylabel("Velocity (m/s)", fontsize=11)
plt.title("Deployment Phase (First 30 s)", fontsize=12, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.axvline(x=deploy_time, color='green', linestyle='--', alpha=0.7, label=f'Deployment complete: {deploy_time}s')
plt.legend()

#3. Altitude profile
plt.subplot(1,3,3)
plt.plot(time_array, altitude, color='green', linewidth=2)
plt.xlabel("Time (s)", fontsize=11)
plt.ylabel("Altitude (m)", fontsize=11)
plt.title("Altitude vs Time", fontsize=12, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.axhline(y=0, color='black', linestyle='-', alpha=0.5)

plt.suptitle(f"Parachute Descent Simulation | Optimal Radius: {R_solution:.2f} m", fontsize=14, fontweight='bold')
plt.tight_layout()
plt.show()

#==============================
#Deployment visualization
#==============================
plt.figure(figsize=(10,4))

#Drag coefficient during deployment
time_plot = np.linspace(0, deploy_time*1.5, 200)
cd_plot = [cd_function(t) for t in time_plot]

plt.plot(time_plot, cd_plot, color='purple', linewidth=2)
plt.xlabel("Time (s)", fontsize=11)
plt.ylabel("Drag Coefficient Cd", fontsize=11)
plt.title("Parachute Deployment: Drag Coefficient Evolution", fontsize=12, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.axvline(x=deploy_time, color='orange', linestyle='--', label=f'Deployment time: {deploy_time}s')
plt.legend()
plt.tight_layout()
plt.show()
