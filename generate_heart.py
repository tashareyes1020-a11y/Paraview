"""
Cardiac Simulation - Biomedical ParaView Visualization
Simulates left ventricle wall motion and pressure during cardiac cycle.
Models myocardial strain, wall thickness, and ejection dynamics.
"""
import math

filename = "cardiac_lv.vtk"

# Left ventricle parameters (simplified ellipsoid model)
# Dimensions at end-diastole (relaxed)
lv_length = 8.0      # cm (base to apex)
lv_radius = 3.0      # cm (at base)
wall_thickness = 1.2  # cm

# Grid resolution
n_circum = 24   # Circumferential
n_long = 20     # Longitudinal  
n_radial = 5    # Through wall thickness

with open(filename, "w") as f:
    f.write("# vtk DataFile Version 2.0\n")
    f.write("Left Ventricle - Cardiac Simulation\n")
    f.write("ASCII\n")
    f.write("DATASET UNSTRUCTURED_GRID\n")
    
    # Generate points for LV wall (ellipsoidal shell)
    points = []
    
    for k in range(n_radial):
        # Radial position (endocardium to epicardium)
        t_wall = k / (n_radial - 1)  # 0 = endo, 1 = epi
        
        for j in range(n_long):
            # Longitudinal position (base to apex)
            t_long = j / (n_long - 1)
            z = -lv_length * t_long
            
            # Radius varies from base to apex (ellipsoid)
            local_radius = lv_radius * math.sqrt(1 - t_long**0.8)
            
            # Wall position
            r_inner = local_radius
            r_outer = local_radius + wall_thickness * (1 - 0.3 * t_long)  # Thinner at apex
            r = r_inner + (r_outer - r_inner) * t_wall
            
            for i in range(n_circum):
                theta = 2 * math.pi * i / n_circum
                
                x = r * math.cos(theta)
                y = r * math.sin(theta)
                
                points.append((x, y, z, t_wall, t_long, theta))
    
    total_points = len(points)
    f.write(f"POINTS {total_points} float\n")
    for x, y, z, _, _, _ in points:
        f.write(f"{x:.4f} {y:.4f} {z:.4f}\n")
    
    # Point data
    f.write(f"POINT_DATA {total_points}\n")
    
    # Myocardial displacement (systolic contraction)
    f.write("VECTORS displacement float\n")
    for x, y, z, t_wall, t_long, theta in points:
        r = math.sqrt(x**2 + y**2)
        
        # Radial contraction (inward motion)
        contraction = 0.15 * (1 - t_long)  # More at base
        dx = -x / r * contraction * r if r > 0 else 0
        dy = -y / r * contraction * r if r > 0 else 0
        
        # Longitudinal shortening
        dz = 0.1 * lv_length * (1 - t_long)
        
        # Torsion (twist)
        twist_angle = 0.15 * (1 - t_wall) * (1 - t_long)  # More at endo and base
        dx += -y * twist_angle
        dy += x * twist_angle
        
        f.write(f"{dx:.4f} {dy:.4f} {dz:.4f}\n")
    
    # Myocardial strain (deformation)
    f.write("SCALARS strain float\n")
    f.write("LOOKUP_TABLE default\n")
    for x, y, z, t_wall, t_long, theta in points:
        # Circumferential strain (negative = shortening)
        strain = -0.20 * (1 - 0.3 * t_long) * (1 - 0.2 * t_wall)
        # Regional variation (anterior wall example)
        strain *= 1 + 0.1 * math.cos(theta)
        f.write(f"{strain:.4f}\n")
    
    # Wall stress
    f.write("SCALARS wall_stress float\n")
    f.write("LOOKUP_TABLE default\n")
    for x, y, z, t_wall, t_long, theta in points:
        # Stress higher at endocardium and base
        stress = 15 * (1 - t_wall) * (1 - 0.5 * t_long)  # kPa
        f.write(f"{stress:.2f}\n")
    
    # Intracavitary pressure (LV pressure)
    f.write("SCALARS pressure float\n")
    f.write("LOOKUP_TABLE default\n")
    for x, y, z, t_wall, t_long, theta in points:
        # Peak systolic pressure ~120 mmHg at endo, decreases through wall
        pressure = 120 * (1 - t_wall * 0.8)
        f.write(f"{pressure:.1f}\n")
    
    # Fiber orientation angle
    f.write("SCALARS fiber_angle float\n")
    f.write("LOOKUP_TABLE default\n")
    for x, y, z, t_wall, t_long, theta in points:
        # Fiber angle varies from +60° (endo) to -60° (epi)
        fiber_angle = 60 - 120 * t_wall
        f.write(f"{fiber_angle:.1f}\n")
    
    # Wall thickness ratio (for hypertrophy assessment)
    f.write("SCALARS wall_thickness float\n")
    f.write("LOOKUP_TABLE default\n")
    for x, y, z, t_wall, t_long, theta in points:
        thickness = wall_thickness * (1 - 0.3 * t_long)
        f.write(f"{thickness:.3f}\n")
    
    # Perfusion (blood supply indicator)
    f.write("SCALARS perfusion float\n")
    f.write("LOOKUP_TABLE default\n")
    for x, y, z, t_wall, t_long, theta in points:
        # Simulate a perfusion defect in one region (ischemia)
        base_perfusion = 1.0
        
        # Ischemic region (anterior wall, mid-ventricle)
        if 0.3 < t_long < 0.7 and -0.5 < math.cos(theta) < 0.5:
            perfusion = 0.4 + 0.3 * t_wall  # Subendocardial ischemia
        else:
            perfusion = base_perfusion
        
        f.write(f"{perfusion:.3f}\n")

print(f"Generated {filename} with {total_points} points")
print("Model: Left ventricle with wall motion and strain")
print("Features: Displacement, Strain, Stress, Pressure, Perfusion")
