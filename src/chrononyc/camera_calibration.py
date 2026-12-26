"""
Clean-Room Camera Calibration & 6-DoF PnP Localization (WS07 / ADR-004).
Replaces Adobe-NC PerspectiveFields with exact 3-Vanishing-Point Orthocenter principal-point
[cx, cy] + focal-length recovery, paired with OpenCV RANSAC PnP quaternion export.
"""
from __future__ import annotations
import math
import cv2
import numpy as np
from scipy.spatial.transform import Rotation


def intersect_lines_2d(seg1: tuple[float, float, float, float], seg2: tuple[float, float, float, float]) -> np.ndarray:
    x1, y1, x2, y2 = seg1
    x3, y3, x4, y4 = seg2
    p1 = np.array([x1, y1, 1.0], dtype=np.float64)
    p2 = np.array([x2, y2, 1.0], dtype=np.float64)
    p3 = np.array([x3, y3, 1.0], dtype=np.float64)
    p4 = np.array([x4, y4, 1.0], dtype=np.float64)
    l1 = np.cross(p1, p2)
    l2 = np.cross(p3, p4)
    vp = np.cross(l1, l2)
    if abs(vp[2]) < 1e-9:
        raise ValueError("Parallel lines: vanishing point at infinity")
    return vp[:2] / vp[2]


def recover_intrinsics_from_3vp(
    vp1: np.ndarray, vp2: np.ndarray, vp3: np.ndarray, width_px: int, height_px: int
) -> dict:
    """
    Hartley & Zisserman Orthocenter Theorem for zero-skew pinhole camera:
    - Principal point c = [cx, cy] is the orthocenter of triangle (vp1, vp2, vp3).
    - Focal length f satisfies f^2 = -(vp1 - c) . (vp2 - c).
    100% clean-room projective geometry (zero neural weights, zero NC restrictions).
    """
    v1 = np.asarray(vp1, dtype=np.float64)
    v2 = np.asarray(vp2, dtype=np.float64)
    v3 = np.asarray(vp3, dtype=np.float64)

    d23 = v3 - v2
    d13 = v3 - v1
    # Altitude through v1 normal to d23 has direction (-d23[1], d23[0])
    alt1 = (v1[0], v1[1], v1[0] - d23[1], v1[1] + d23[0])
    alt2 = (v2[0], v2[1], v2[0] - d13[1], v2[1] + d13[0])
    c = intersect_lines_2d(alt1, alt2)

    f_sq = -float(np.dot(v1 - c, v2 - c))
    if f_sq <= 1.0:
        raise ValueError(f"Non-acute / degenerate VP triangle produced f^2={f_sq:.3f}")
    f_px = math.sqrt(f_sq)
    fov_h_deg = math.degrees(2.0 * math.atan((width_px * 0.5) / f_px))

    K = np.array([[f_px, 0.0, c[0]], [0.0, f_px, c[1]], [0.0, 0.0, 1.0]], dtype=np.float64)
    return {
        "K": K,
        "f_px": f_px,
        "principal_point_px": [float(c[0]), float(c[1])],
        "fov_h_deg": fov_h_deg,
        "width_px": width_px,
        "height_px": height_px,
    }


def solve_6dof_pnp(
    points_3d: np.ndarray,
    points_2d: np.ndarray,
    K: np.ndarray,
    dist_coeffs: np.ndarray | None = None,
) -> dict:
    """Solve 6-DoF camera pose in world/LOCAL_ENU coordinates and return schema-ready pose + RMSE."""
    pts3 = np.asarray(points_3d, dtype=np.float64).reshape(-1, 3)
    pts2 = np.asarray(points_2d, dtype=np.float64).reshape(-1, 2)
    dist = np.zeros((4, 1), dtype=np.float64) if dist_coeffs is None else dist_coeffs

    ok, rvec, tvec, inliers = cv2.solvePnPRansac(
        pts3, pts2, K, dist, flags=cv2.SOLVEPNP_SQPNP, reprojectionError=4.0, confidence=0.999
    )
    if not ok:
        ok, rvec, tvec = cv2.solvePnP(pts3, pts2, K, dist, flags=cv2.SOLVEPNP_EPNP)
        inliers = np.arange(len(pts3)).reshape(-1, 1)
    if not ok:
        raise RuntimeError("PnP failed to converge")

    R_cw, _ = cv2.Rodrigues(rvec)
    # Camera center in world coordinates: C = -R_cw^T @ tvec
    cam_pos = (-R_cw.T @ tvec).reshape(3)
    # Camera-to-world rotation matrix
    R_wc = R_cw.T
    quat_xyzw = Rotation.from_matrix(R_wc).as_quat()  # scipy returns [x, y, z, w]

    reproj, _ = cv2.projectPoints(pts3, rvec, tvec, K, dist)
    errs = np.linalg.norm(reproj.reshape(-1, 2) - pts2, axis=1)
    rmse_px = float(np.sqrt(np.mean(errs ** 2)))

    return {
        "position": [float(x) for x in cam_pos],
        "orientation_quat_xyzw": [float(q) for q in quat_xyzw],
        "reproj_rmse_px": rmse_px,
        "inlier_count": int(len(inliers)) if inliers is not None else len(pts3),
    }
