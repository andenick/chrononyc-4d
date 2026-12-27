"""Frozen hypotheses. Heights approximate metres over the bare-earth apron."""
import numpy as np


def axes(xy, center):
    return (xy - center) @ np.array([[.877, .480], [-.480, .877]])


def models(uv):
    x, y = uv.T
    a = np.abs(x - .30)
    ends = np.abs(y + .85) - 1.4
    center = (a <= 4.2) & (y >= -6.25) & (y <= 4.4)
    def top(distance):
        return np.where(center, np.maximum(8.2, 10.15 - .475 * distance), 5.7)
    return {
        'flat': np.full(len(x), 10.36),
        'gable': np.where(np.abs(x)<5, 10 - .4 * np.abs(x), 5.7),
        'same_extent_gable': top(a),
        'hip': top(np.maximum(a, ends)),
    }


def bands(uv):
    x, y = uv.T
    core = np.abs(x - .3) <= 3.6
    return {
        'all': np.ones(len(x), dtype=bool),
        'central': core,
        'north_end': core & (y > 1.5),
        'south_end': core & (y < -2.5),
        'ridge': core & (np.abs(y + .85) <= 1.4),
        'wings': np.abs(x) > 5.5,
    }
