"""
Brain MRI Scan - Biomedical ParaView Visualization
Simulates a 3D MRI-like tissue density map of a brain.
Models gray matter, white matter, CSF, and a tumor region.
"""
import math

filename = "brain_mri.vtk"

# Brain dimensions (simplified ellipsoid model)
nx, ny, nz = 30, 35, 30

# Brain ellipsoid parameters
brain_a, brain_b, brain_c = 7, 8, 6  # Semi-axes in cm

# Tumor parameters
tumor_x, tumor_y, tumor_z = 3, 2, 1
tumor_radius = 1.5

with open(filename, "w") as f:
    f.write("# vtk DataFile Version 2.0\n")
    f.write("Brain MRI Scan - Tissue Density Simulation\n")
    f.write("ASCII\n")
    f.write("DATASET STRUCTURED_POINTS\n")
    f.write(f"DIMENSIONS {nx} {ny} {nz}\n")
    f.write(f"ORIGIN {-brain_a} {-brain_b} {-brain_c}\n")
    
    dx = 2 * brain_a / (nx - 1)
    dy = 2 * brain_b / (ny - 1)
    dz = 2 * brain_c / (nz - 1)
    f.write(f"SPACING {dx:.4f} {dy:.4f} {dz:.4f}\n")
    
    total_points = nx * ny * nz
    f.write(f"POINT_DATA {total_points}\n")
    
    # T1-weighted signal intensity (gray matter darker than white matter)
    f.write("SCALARS T1_signal float\n")
    f.write("LOOKUP_TABLE default\n")
    
    signals = []
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                x = -brain_a + i * dx
                y = -brain_b + j * dy
                z = -brain_c + k * dz
                
                # Distance from brain center (normalized to ellipsoid)
                r_norm = math.sqrt((x/brain_a)**2 + (y/brain_b)**2 + (z/brain_c)**2)
                
                # Distance from tumor center
                tumor_dist = math.sqrt((x-tumor_x)**2 + (y-tumor_y)**2 + (z-tumor_z)**2)
                
                if r_norm > 1.0:
                    # Outside brain - background/CSF
                    signal = 50
                    tissue = 0  # Background
                elif tumor_dist < tumor_radius:
                    # Tumor region - bright on T1 with contrast
                    signal = 220 + 20 * math.sin(tumor_dist * 5)
                    tissue = 4  # Tumor
                elif r_norm > 0.85:
                    # Gray matter (cortex) - medium signal
                    # Add gyri/sulci pattern
                    cortex_pattern = math.sin(x*3) * math.sin(y*3) * math.sin(z*3)
                    signal = 120 + 20 * cortex_pattern
                    tissue = 2  # Gray matter
                elif r_norm > 0.3:
                    # White matter - bright signal
                    signal = 180 + 10 * math.sin(r_norm * 10)
                    tissue = 3  # White matter
                else:
                    # Ventricles (CSF) - dark
                    signal = 40
                    tissue = 1  # CSF
                
                signals.append((signal, tissue))
                f.write(f"{signal:.2f}\n")
    
    # T2-weighted signal (CSF bright, opposite of T1)
    f.write("SCALARS T2_signal float\n")
    f.write("LOOKUP_TABLE default\n")
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                x = -brain_a + i * dx
                y = -brain_b + j * dy
                z = -brain_c + k * dz
                
                r_norm = math.sqrt((x/brain_a)**2 + (y/brain_b)**2 + (z/brain_c)**2)
                tumor_dist = math.sqrt((x-tumor_x)**2 + (y-tumor_y)**2 + (z-tumor_z)**2)
                
                if r_norm > 1.0:
                    signal = 200  # CSF bright on T2
                elif tumor_dist < tumor_radius:
                    signal = 180 + 30 * (1 - tumor_dist/tumor_radius)  # Tumor edema
                elif r_norm > 0.85:
                    signal = 100  # Gray matter
                elif r_norm > 0.3:
                    signal = 80   # White matter (darker on T2)
                else:
                    signal = 220  # Ventricles (CSF bright)
                
                f.write(f"{signal:.2f}\n")
    
    # Tissue segmentation
    f.write("SCALARS tissue_type int\n")
    f.write("LOOKUP_TABLE default\n")
    for signal, tissue in signals:
        f.write(f"{tissue}\n")
    
    # Fractional anisotropy (FA) - for DTI-like visualization
    f.write("SCALARS fractional_anisotropy float\n")
    f.write("LOOKUP_TABLE default\n")
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                x = -brain_a + i * dx
                y = -brain_b + j * dy
                z = -brain_c + k * dz
                
                r_norm = math.sqrt((x/brain_a)**2 + (y/brain_b)**2 + (z/brain_c)**2)
                
                if 0.3 < r_norm < 0.85:
                    # White matter has high FA (organized fibers)
                    fa = 0.6 + 0.2 * math.sin(y * 2)
                else:
                    # Gray matter and CSF have low FA
                    fa = 0.1
                
                f.write(f"{fa:.3f}\n")

print(f"Generated {filename} with {total_points} points")
print("Model: Brain with gray/white matter, ventricles, and tumor")
print("Sequences: T1-weighted, T2-weighted, FA map")
