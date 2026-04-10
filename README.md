# Blood Flow in Artery - Biomedical Visualization

## Clinical Background
Arterial stenosis (narrowing) is a major cardiovascular condition that affects blood flow dynamics. This simulation models hemodynamics in a stenosed artery segment, relevant to:
- Atherosclerosis assessment
- Surgical planning
- Stent placement optimization

## Model Parameters
| Parameter | Value | Clinical Relevance |
|-----------|-------|-------------------|
| Artery diameter | 10 mm | Medium-sized artery |
| Segment length | 10 cm | Typical imaging window |
| Stenosis severity | 40% | Moderate stenosis |
| Peak velocity | 50 cm/s | Normal arterial flow |

## Files
- `generate_artery.py` - Python script for hemodynamic simulation
- `artery_flow.vtk` - VTK output with flow data

## Visualization in ParaView

### View Blood Flow Streamlines:
1. Open `artery_flow.vtk` → Apply
2. Add **Stream Tracer** filter
3. Seed Type: "Line" across inlet
4. Color by "velocity_magnitude"
5. Use "Cool to Warm" colormap

### View Pressure Distribution:
1. Apply **Slice** filter (Z-normal)
2. Color by "pressure"
3. Animate slice position through stenosis

### View Wall Shear Stress:
1. Apply **Contour** filter
2. Set isosurface at vessel wall
3. Color by "wall_shear_stress"
4. High WSS regions indicate risk areas

## Clinical Insights
- **High velocity** through stenosis → increased turbulence risk
- **Pressure drop** across stenosis → hemodynamic significance
- **Wall shear stress** patterns → plaque progression indicators

## Expected Visualization
Parabolic flow profile with accelerated flow through the narrowed region, elevated pressure upstream, and increased wall shear stress at the stenosis.

![Preview](preview.png)
