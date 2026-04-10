"""
Blood Flow in Artery - Biomedical ParaView Visualization
Simulates blood velocity and pressure in a cylindrical artery segment.
Models parabolic flow profile (Poiseuille flow) with stenosis.
"""
import math

filename = "artery_flow.vtk"

# Artery parameters
length = 10.0       # cm
radius = 0.5        # cm (5mm diameter artery)
nx, ny, nz = 15, 15, 40  # Grid resolution

# Stenosis (narrowing) parameters
stenosis_center = 5.0   # Location along artery
stenosis_severity = 0.4  # 40% reduction in radius

with open(filename, "w") as f:
    f.write("# vtk DataFile Version 2.0\n")
    f.write("Blood Flow in Artery - Hemodynamic Simulation\n")
    f.write("ASCII\n")
    f.write("DATASET STRUCTURED_POINTS\n")
    f.write(f"DIMENSIONS {nx} {ny} {nz}\n")
    f.write(f"ORIGIN {-radius} {-radius} 0\n")
    
    dx = 2 * radius / (nx - 1)
    dy = 2 * radius / (ny - 1)
    dz = length / (nz - 1)
    f.write(f"SPACING {dx:.6f} {dy:.6f} {dz:.6f}\n")
    
    total_points = nx * ny * nz
    f.write(f"POINT_DATA {total_points}\n")
    
    # Blood velocity vectors
    f.write("VECTORS velocity float\n")
    
    velocities = []
    for k in range(nz):
        z = k * dz
        
        # Local radius (accounts for stenosis)
        dist_from_stenosis = abs(z - stenosis_center)
        stenosis_effect = math.exp(-dist_from_stenosis**2 / 2)
        local_radius = radius * (1 - stenosis_severity * stenosis_effect)
        
        for j in range(ny):
            for i in range(nx):
                x = -radius + i * dx
                y = -radius + j * dy
                
                # Distance from center
                r = math.sqrt(x**2 + y**2)
                
                if r < local_radius:
                    # Parabolic velocity profile (Poiseuille flow)
                    # v = v_max * (1 - (r/R)^2)
                    v_max = 50.0 * (radius / local_radius)**2  # cm/s, faster through stenosis
                    vz = v_max * (1 - (r / local_radius)**2)
                    
                    # Small secondary flow near stenosis
                    if dist_from_stenosis < 2:
                        vx = -x * 0.5 * stenosis_effect
                        vy = -y * 0.5 * stenosis_effect
                    else:
                        vx, vy = 0, 0
                else:
                    vx, vy, vz = 0, 0, 0
                
                velocities.append((vx, vy, vz, r, local_radius))
                f.write(f"{vx:.4f} {vy:.4f} {vz:.4f}\n")
    
    # Velocity magnitude
    f.write("SCALARS velocity_magnitude float\n")
    f.write("LOOKUP_TABLE default\n")
    for vx, vy, vz, r, lr in velocities:
        mag = math.sqrt(vx**2 + vy**2 + vz**2)
        f.write(f"{mag:.4f}\n")
    
    # Pressure field (decreases along artery, higher at stenosis)
    f.write("SCALARS pressure float\n")
    f.write("LOOKUP_TABLE default\n")
    for k in range(nz):
        z = k * dz
        dist_from_stenosis = abs(z - stenosis_center)
        stenosis_effect = math.exp(-dist_from_stenosis**2 / 2)
        
        # Base pressure drop along artery + pressure increase at stenosis
        base_pressure = 120 - (z / length) * 40  # mmHg
        stenosis_pressure = 20 * stenosis_effect if z < stenosis_center else -10 * stenosis_effect
        
        for j in range(ny):
            for i in range(nx):
                x = -radius + i * dx
                y = -radius + j * dy
                r = math.sqrt(x**2 + y**2)
                
                if r < radius:
                    pressure = base_pressure + stenosis_pressure
                else:
                    pressure = 0
                
                f.write(f"{pressure:.2f}\n")
    
    # Wall shear stress indicator
    f.write("SCALARS wall_shear_stress float\n")
    f.write("LOOKUP_TABLE default\n")
    for vx, vy, vz, r, local_radius in velocities:
        if r > 0 and r < local_radius:
            # WSS proportional to velocity gradient at wall
            wss = 4 * math.sqrt(vx**2 + vy**2 + vz**2) * r / local_radius**2
        else:
            wss = 0
        f.write(f"{wss:.4f}\n")

print(f"Generated {filename} with {total_points} points")
print("Model: Arterial segment with 40% stenosis")
print("Features: Velocity field, Pressure, Wall Shear Stress")
