"""
Bone Density Analysis - Biomedical ParaView Visualization
Simulates trabecular bone microstructure with density variations.
Models osteoporosis progression and bone mineral density (BMD).
"""
import math
import random

random.seed(42)

filename = "bone_density.vtk"

# Bone cube dimensions (trabecular bone sample)
nx, ny, nz = 25, 25, 25
sample_size = 1.0  # 1 cm cube

with open(filename, "w") as f:
    f.write("# vtk DataFile Version 2.0\n")
    f.write("Trabecular Bone - Density Analysis\n")
    f.write("ASCII\n")
    f.write("DATASET STRUCTURED_POINTS\n")
    f.write(f"DIMENSIONS {nx} {ny} {nz}\n")
    f.write("ORIGIN 0 0 0\n")
    
    spacing = sample_size / (nx - 1)
    f.write(f"SPACING {spacing:.4f} {spacing:.4f} {spacing:.4f}\n")
    
    total_points = nx * ny * nz
    f.write(f"POINT_DATA {total_points}\n")
    
    # Bone mineral density (BMD) - simulating trabecular structure
    f.write("SCALARS bone_density float\n")
    f.write("LOOKUP_TABLE default\n")
    
    densities = []
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                x = i * spacing
                y = j * spacing
                z = k * spacing
                
                # Create trabecular pattern using multiple frequencies
                # Simulates interconnected bone struts
                pattern = 0
                
                # Primary trabecular network
                pattern += math.sin(x * 15) * math.sin(y * 15) * math.sin(z * 15)
                pattern += 0.5 * math.sin(x * 25 + 1) * math.sin(y * 25) * math.sin(z * 25 + 2)
                pattern += 0.3 * math.cos(x * 35) * math.cos(y * 35 + 1) * math.cos(z * 35)
                
                # Add randomness for realistic appearance
                pattern += random.gauss(0, 0.3)
                
                # Gradient: denser at bottom (simulating weight-bearing)
                depth_factor = 1.0 + 0.3 * (1 - z / sample_size)
                
                # Convert to density (g/cm³) - healthy bone ~1.0-1.2
                if pattern > 0.2:
                    density = 1.1 * depth_factor + 0.1 * pattern
                else:
                    density = 0.1  # Marrow space
                
                density = max(0, min(1.5, density))
                densities.append(density)
                f.write(f"{density:.4f}\n")
    
    # Hounsfield Units (CT-like values)
    f.write("SCALARS hounsfield_units float\n")
    f.write("LOOKUP_TABLE default\n")
    for density in densities:
        # HU: bone ~300-3000, marrow ~-50 to 100
        if density > 0.5:
            hu = 200 + density * 800
        else:
            hu = -30 + density * 100
        f.write(f"{hu:.1f}\n")
    
    # T-score simulation (osteoporosis indicator)
    # Normal: > -1, Osteopenia: -1 to -2.5, Osteoporosis: < -2.5
    f.write("SCALARS t_score float\n")
    f.write("LOOKUP_TABLE default\n")
    
    mean_density = sum(densities) / len(densities)
    std_density = (sum((d - mean_density)**2 for d in densities) / len(densities))**0.5
    
    for density in densities:
        if density > 0.5:
            # Reference: young adult mean = 1.0 g/cm³
            t_score = (density - 1.0) / 0.15
            t_score = max(-4, min(2, t_score))
        else:
            t_score = -4  # Marrow
        f.write(f"{t_score:.2f}\n")
    
    # Stress distribution (mechanical loading)
    f.write("SCALARS mechanical_stress float\n")
    f.write("LOOKUP_TABLE default\n")
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                idx = k * ny * nx + j * nx + i
                density = densities[idx]
                z = k * spacing
                
                # Stress increases with depth and bone density
                if density > 0.5:
                    stress = (1 - z / sample_size) * density * 10  # MPa
                else:
                    stress = 0
                f.write(f"{stress:.2f}\n")
    
    # Porosity
    f.write("SCALARS porosity float\n")
    f.write("LOOKUP_TABLE default\n")
    for density in densities:
        # Porosity = 1 - (density / max_density)
        porosity = 1 - (density / 1.3) if density > 0 else 1.0
        porosity = max(0, min(1, porosity))
        f.write(f"{porosity:.3f}\n")

print(f"Generated {filename} with {total_points} points")
print("Model: Trabecular bone microstructure")
print("Metrics: BMD, Hounsfield Units, T-score, Stress, Porosity")
