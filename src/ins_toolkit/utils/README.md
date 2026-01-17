# Utils

This directory contains common utility modules used across the INS Toolkit.

## Modules

### rotation_utils.py

Common 3D rotation utilities.

#### Functions

- `rotation_matrix(x_deg, y_deg, z_deg, order="ZYX")` - Create 3x3 rotation matrix
- `matrix_multiply(a, b)` - Multiply two 3x3 matrices
- `rotate_vector(matrix, vector)` - Rotate a 3D vector by a matrix
- `apply_rotation_to_vector(vector, angle_x, angle_y, angle_z, order="ZYX")` - Apply rotation to vector

#### Usage

```python
from utils.rotation_utils import apply_rotation_to_vector

# Rotate vector (1, 0, 0) by 90 degrees around Z axis
rotated = apply_rotation_to_vector([1, 0, 0], 0, 0, 90, "ZYX")
# Result: [0, -1, 0]
```
