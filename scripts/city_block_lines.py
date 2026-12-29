"""Screen decoded preview pixels for potential scan obstructions."""
from base64 import b64decode
from io import BytesIO

import numpy as np
from PIL import Image


def bright_lines(frame):
    """Screen decoded previews for bright, opaque bands. Coordinates start at zero."""
    if not frame.get('src'):
        return '', ''
    with Image.open(BytesIO(b64decode(frame['src'], validate=True))) as im:
        mask = (np.asarray(im.convert('L')) >= 245) & (np.asarray(im.convert('RGBA'))[:, :, 3] >= 245)
        def spans(axis):
            ids = np.flatnonzero(mask.mean(axis=axis) >= .75)
            parts = np.split(ids, np.flatnonzero(np.diff(ids) > 1) + 1)
            return ' '.join(f'{a[0]}..{a[-1]}' for a in parts if len(a))
        return spans(0), spans(1)
