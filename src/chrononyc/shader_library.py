"""
Two-Pass WebGL2 / Three.js Depth-Occluded Projective Photo & Per-Surface Provenance Shader Helper (WS06 / ADR-005).
Includes exact off-center cropped principal-point OpenGL/WebGL2 projection matrix construction.
"""
from __future__ import annotations
import math
import numpy as np


def build_off_axis_webgl_projection_matrix(
    width_px: int,
    height_px: int,
    f_px: float,
    cx_px: float,
    cy_px: float,
    near_m: float = 0.5,
    far_m: float = 250.0,
) -> np.ndarray:
    """
    Construct a 4x4 row-major OpenGL/WebGL2 perspective projection matrix P_hist (`ndc.z in [-1, 1]`)
    incorporating an arbitrary off-center cropped principal point [cx_px, cy_px] (origin top-left).
    """
    if width_px <= 0 or height_px <= 0 or f_px <= 0 or far_m <= near_m:
        raise ValueError("Invalid camera dimensions or near/far clip planes")

    p00 = (2.0 * f_px) / float(width_px)
    p11 = (2.0 * f_px) / float(height_px)
    # Shift optical axis for cropped historical prints (top-left pixel origin -> WebGL NDC)
    p02 = (float(width_px) - 2.0 * float(cx_px)) / float(width_px)
    p12 = (2.0 * float(cy_px) - float(height_px)) / float(height_px)
    p22 = -(far_m + near_m) / (far_m - near_m)
    p23 = -(2.0 * far_m * near_m) / (far_m - near_m)

    return np.array([
        [p00, 0.0, p02, 0.0],
        [0.0, p11, p12, 0.0],
        [0.0, 0.0, p22, p23],
        [0.0, 0.0, -1.0, 0.0],
    ], dtype=np.float64)


GLSL_PASS2_PROJECTIVE_OCCLUSION_FRAGMENT = """#version 300 es
precision highp float;

uniform mat4 uHistView;
uniform mat4 uHistProj;
uniform vec3 uHistForward;
uniform sampler2D uHistPhotoTex;
uniform sampler2D uHistDepthTex;
uniform vec3 uBaseColor;
uniform float uPhotoBlend;
uniform float uProvenanceLens;

in vec3 vWorldPos;
in vec3 vWorldNormal;
in vec3 vEpistemicColor;
out vec4 fragColor;

void main() {
    vec3 N = normalize(vWorldNormal);
    vec3 col = uBaseColor * (0.40 + 0.60 * max(dot(N, normalize(vec3(-0.4, 0.8, 0.5))), 0.0));

    vec4 hClip = uHistProj * uHistView * vec4(vWorldPos, 1.0);
    if (hClip.w > 0.05) {
        vec3 ndc = hClip.xyz / hClip.w;
        vec2 uv = 0.5 * ndc.xy + 0.5;
        float zFrag = 0.5 * ndc.z + 0.5; // WebGL2 [-1,1] -> [0,1]; omit remap in WebGPU!
        if (all(greaterThanEqual(uv, vec2(0.0))) && all(lessThanEqual(uv, vec2(1.0))) && zFrag >= 0.0 && zFrag <= 1.0) {
            float facing = dot(N, -uHistForward);
            float zHist = texture(uHistDepthTex, uv).r;
            float slopeBias = max(0.004 * (1.0 - max(facing, 0.0)), 0.001);
            if (facing > 0.15 && zFrag <= zHist + slopeBias) {
                col = mix(col, texture(uHistPhotoTex, uv).rgb, uPhotoBlend);
            }
        }
    }
    fragColor = vec4(mix(col, vEpistemicColor, uProvenanceLens), 1.0);
}
"""
