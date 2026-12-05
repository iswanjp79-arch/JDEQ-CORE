"""Lesson 03 - Matrix Transformations public API facade.

Lineage: Vector and Matrix are imported from Lesson 02, not re-declared.
"""
from .transformations import (
    rotation_2d,
    scaling_2d,
    shear_x_2d,
    shear_y_2d,
    shear_2d,
    reflection_x_2d,
    reflection_y_2d,
    rotation_3d_x,
    rotation_3d_y,
    rotation_3d_z,
    transform_point,
    transform_points,
    compose,
    det_2x2,
    eigenvalues_2x2,
    eigenvector_2x2,
    eigenpairs_2x2,
    eigendecomposition_2x2,
    analyze_rnn_spectral_stability,
    mohr_principal_stresses_2d,
)

__all__ = [
    "rotation_2d", "scaling_2d",
    "shear_x_2d", "shear_y_2d", "shear_2d",
    "reflection_x_2d", "reflection_y_2d",
    "rotation_3d_x", "rotation_3d_y", "rotation_3d_z",
    "transform_point", "transform_points",
    "compose", "det_2x2",
    "eigenvalues_2x2", "eigenvector_2x2",
    "eigenpairs_2x2", "eigendecomposition_2x2",
    "analyze_rnn_spectral_stability",
    "mohr_principal_stresses_2d",
]