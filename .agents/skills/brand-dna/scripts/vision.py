"""Estimate global motion and caption changes in a reviewed set of horizontal bands."""
import math

import cv2
import numpy as np


def transform(prev, frame, mask):
    """Similarity of distributed features. Reject small moving objects and weak matches."""
    h, w = prev.shape
    p = cv2.goodFeaturesToTrack(prev, 400, .008, 10, mask=mask)
    if p is None or len(p) < 10:
        return None
    q, status, err = cv2.calcOpticalFlowPyrLK(prev, frame, p, None, winSize=(21, 21), maxLevel=3)
    ok = (status.ravel() == 1) & (err.ravel() < 22)
    a, b = p[ok, 0], q[ok, 0]
    if len(a) < 10:
        return None
    matrix, keep = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=1.6)
    if matrix is None:
        return None
    points = a[keep.ravel() == 1]
    confidence = len(points) / len(a)
    if len(points) < 10 or confidence < .5 or np.any(np.ptp(points, axis=0) < [.42*w, .30*h]):
        return None
    scale = math.hypot(*matrix[0, :2])
    if not .75 <= scale <= 1.33:
        return None
    return matrix, confidence


def caption_mask(crop):
    # Extract thin, bright or dark strokes. Ignore low contrast motion behind the type.
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (11, 11))
    light = cv2.morphologyEx(crop, cv2.MORPH_TOPHAT, kernel)
    dark = cv2.morphologyEx(crop, cv2.MORPH_BLACKHAT, kernel)
    return ((light > 65) & (crop > 175)) | ((dark > 65) & (crop < 85))


def changed(a, b):
    # A new one-line phrase typically replaces several percent of the band in one frame.
    return np.mean(cv2.absdiff(a, b) > 65) >= .055


def scan(path, duration, cuts, bands, folder, *, captions_only=False):
    """bands is a list of [start_s, center_y_fraction], null y disables captions."""
    cap = cv2.VideoCapture(str(path))
    cv2.setNumThreads(2)
    if not cap.isOpened():
        raise ValueError("Video cannot be decoded")
    w, h = int(cap.get(3)), int(cap.get(4))
    width = min(w, 540)
    height = round(h * width / w)
    mask = np.full((height, width), 255, np.uint8)
    for _, y in bands:
        if y is not None:
            mask[max(0, round((y-.035)*height)):round((y+.035)*height)] = 0
    prev = last = sample = None
    track, phrases, strips = [], [], []
    section = -1
    current_y = None
    def close(end):
        if sample is not None and end > start:
            phrases.append(dict(start=round(start, 4), end=round(end, 4), y=current_y))
            strips.append(sample)
    try:
        while True:
            ok, image = cap.read()
            if not ok:
                break
            t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
            if prev is not None and t <= track[-1]['t']:
                raise ValueError("Missing or non-increasing video timestamps")
            gray = cv2.cvtColor(cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA),
                                cv2.COLOR_BGR2GRAY)
            y = next((y for ts, y in reversed(bands) if t + .0005 >= ts), None)
            stroke = None
            if y is not None:
                crop = gray[max(0, round((y-.025)*height)):round((y+.025)*height)]
                stroke = caption_mask(crop)
            if y != current_y or (stroke is not None and last is not None and changed(last, crop)):
                close(t)
                current_y, start, sample = y, t, None
            if stroke is not None and np.count_nonzero(stroke) > width * .45 and sample is None:
                sample = crop.copy()
            last = crop if y is not None else None
            if captions_only:
                continue
            boundary = sum(c <= t + .0005 for c in cuts)
            fit = transform(prev, gray, mask) if prev is not None and boundary == section else None
            if fit is None:
                total = np.eye(3)
                base = t
                confidence = None
            else:
                matrix, confidence = fit
                total = np.vstack((matrix, [0, 0, 1])) @ total
            center = np.array([width/2, height/2, 1])
            dx, dy, _ = (total @ center - center) * w / width
            track.append(dict(t=round(t, 6), base=round(base, 6), scale=round(math.hypot(*total[0,:2]), 5),
                              x=round(float(dx), 2), y=round(float(dy), 2),
                              inliers=round(confidence, 3) if confidence is not None else None))
            prev, section = gray, boundary
        close(duration)
        if not captions_only and (not track or duration - track[-1]['t'] > max(.5, 2 / max(cap.get(5), .1))):
            raise ValueError("Incomplete video decode")
    finally:
        cap.release()
    # Keep visual evidence even if OCR is unreliable. Index includes rejected candidates.
    for offset in range(0, len(strips), 60):
        rows = []
        for i, crop in enumerate(strips[offset:offset+60], offset):
            row = cv2.resize(crop, (480, 44))
            row = cv2.copyMakeBorder(row, 0, 1, 120, 0, cv2.BORDER_CONSTANT)
            cv2.putText(row, f"{i} {phrases[i]['start']:.2f}", (3, 26), 0, .48, 255, 1, cv2.LINE_AA)
            rows.append(row)
        cv2.imencode('.jpg', np.vstack(rows))[1].tofile(folder / f"captions-{offset}.jpg")
    return track, phrases


def movements(track, width, height):
    """Split continuous paths at extrema. Offsets refer to displacement of frame center."""
    from itertools import groupby
    for _, group in groupby(track, key=lambda p: p['base']):
        part = list(group)
        if len(part) < 2:
            continue
        coords = np.float32([[p['t'], p['scale']*10, p['x']*10/width, p['y']*10/height] for p in part])
        def simplify(lo, hi):
            if hi-lo < 2:
                return [lo]
            path = coords[lo:hi+1]
            f = (path[:,0]-path[0,0]) / (path[-1,0]-path[0,0])
            errors = np.linalg.norm(path - path[0] - f[:,None]*(path[-1]-path[0]), axis=1)
            k = int(errors.argmax())
            if errors[k] < .15:
                return [lo]
            return simplify(lo, lo+k) + simplify(lo+k, hi)
        indexes = simplify(0, len(part)-1) + [len(part)-1]
        for i, j in zip(indexes, indexes[1:]):
            a, b = part[i], part[j]
            ratio = b['scale']/a['scale']
            x, y = b['x']-ratio*a['x'], b['y']-ratio*a['y']
            if abs(ratio-1) < .02 and math.hypot(x/width, y/height) < .02:
                continue
            pivot = None
            if abs(ratio-1) >= .04:
                pivot = [round(.5 + x/width/(1-ratio), 3), round(.5 + y/height/(1-ratio), 3)]
            yield dict(start=a['t'], end=b['t'], scale=round(ratio, 4), x=round(x, 1), y=round(y, 1),
                       direction='in' if ratio >= 1.02 else 'out' if ratio <= .98 else 'pan',
                       effective_pivot=pivot, scale_per_s=round((ratio-1)/(b['t']-a['t']), 3))
