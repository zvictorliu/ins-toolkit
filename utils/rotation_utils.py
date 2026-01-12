"""Rotation utilities for 3D vectors and IMU data."""

from __future__ import annotations

import math
from typing import Sequence


def rotation_matrix(
    x_deg: float, y_deg: float, z_deg: float, order: str = "ZYX"
) -> list[list[float]]:
    """Create a 3x3 rotation matrix.

    Args:
        x_deg: Rotation around X axis in degrees
        y_deg: Rotation around Y axis in degrees
        z_deg: Rotation around Z axis in degrees
        order: Rotation order (e.g., 'XYZ', 'ZYX', 'ZXY')

    Returns:
        3x3 rotation matrix as list of lists
    """
    rx = math.radians(x_deg)
    ry = math.radians(y_deg)
    rz = math.radians(z_deg)

    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)

    rx_mat = [
        [1.0, 0.0, 0.0],
        [0.0, cx, sx],
        [0.0, -sx, cx],
    ]
    ry_mat = [
        [cy, 0.0, -sy],
        [0.0, 1.0, 0.0],
        [sy, 0.0, cy],
    ]
    rz_mat = [
        [cz, sz, 0.0],
        [-sz, cz, 0.0],
        [0.0, 0.0, 1.0],
    ]

    matrices = {"X": rx_mat, "Y": ry_mat, "Z": rz_mat}

    result = None
    for axis in reversed(order.upper()):
        if result is None:
            result = matrices[axis]
        else:
            result = matrix_multiply(result, matrices[axis])

    return result


def matrix_multiply(a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]) -> list[list[float]]:
    """Multiply two 3x3 matrices.

    Args:
        a: First 3x3 matrix
        b: Second 3x3 matrix

    Returns:
        Result of a * b
    """
    result = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            result[i][j] = sum(a[i][k] * b[k][j] for k in range(3))
    return result


def rotate_vector(matrix: Sequence[Sequence[float]], vector: Sequence[float]) -> list[float]:
    """Rotate a 3D vector by a rotation matrix.

    Args:
        matrix: 3x3 rotation matrix
        vector: [x, y, z] vector to rotate

    Returns:
        Rotated vector [x, y, z]
    """
    return [
        matrix[0][0] * vector[0] + matrix[0][1] * vector[1] + matrix[0][2] * vector[2],
        matrix[1][0] * vector[0] + matrix[1][1] * vector[1] + matrix[1][2] * vector[2],
        matrix[2][0] * vector[0] + matrix[2][1] * vector[1] + matrix[2][2] * vector[2],
    ]


def apply_rotation_to_vector(vector: Sequence[float], angle_x: float, angle_y: float, angle_z: float, order: str = "ZYX") -> list[float]:
    """Apply rotation to a vector.

    Args:
        vector: [x, y, z] vector to rotate
        angle_x: Rotation around X axis in degrees
        angle_y: Rotation around Y axis in degrees
        angle_z: Rotation around Z axis in degrees
        order: Rotation order

    Returns:
        Rotated vector [x, y, z]
    """
    matrix = rotation_matrix(angle_x, angle_y, angle_z, order)
    return rotate_vector(matrix, vector)
