"""Clip 14: her eyes turn into yellow stars; keep the warm brown eyes of the first frame, tracked onto every frame."""
import cv2, numpy as np
X, Y, S = 130, 110, 230  # work area around her head

def fix14(v):
    crop = [f[Y:Y+S, X:X+S] for f in v]
    gray = [cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1) for f in crop]
    face = np.zeros((S, S), 'uint8'); cv2.ellipse(face, (240 - X, 212 - Y), (44, 58), 0, 0, 360, 255, -1)
    eyes = np.zeros((S, S), 'float32')
    cv2.ellipse(eyes, (217 - X, 206 - Y), (9, 12), 0, 0, 360, 1, -1); cv2.ellipse(eyes, (253 - X, 209 - Y), (15, 13), 8, 0, 360, 1, -1)
    track = face.copy(); track[cv2.dilate(eyes, np.ones((3, 3))) > 0] = 0
    soft = cv2.GaussianBlur(eyes, (0, 0), 2)
    def follow(ref, rest, mask):
        M = np.eye(2, 3, dtype='float32'); r = []
        for g in rest:
            try: _, M = cv2.findTransformECC(ref, g, M, cv2.MOTION_AFFINE, (3, 60, 1e-5), mask, 3)
            except cv2.error: M = 2 * r[-1] - r[-2]  # lost in the closing white flash: carry on moving the same way
            r.append(M.copy())
        return r
    # Until the stars have fully formed follow the skin only; after that the eyes themselves are steady enough to follow.
    K = 36; Ms = [np.eye(2, 3, dtype='float32')] + follow(gray[0], gray[1:K+1], track)
    sq = lambda m: np.vstack([m, [0, 0, 1]])
    near = cv2.warpAffine(face / 255., Ms[K], (S, S))
    Ms += [(sq(m) @ sq(Ms[K]))[:2].astype('float32') for m in follow(gray[K], gray[K+1:], (near > .5).astype('uint8') * 255)]
    out = []
    for i, f in enumerate(v):
        A = np.mean(Ms[max(0, i-1):i+2], 0); c = crop[i]
        q = cv2.warpAffine(crop[0], A, (S, S), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype('float32')
        a = cv2.warpAffine(soft, A, (S, S))[..., None]; t = cv2.warpAffine(track, A, (S, S), flags=cv2.INTER_NEAREST) > 0
        for k in range(3):  # follow the light of this frame
            m, b = np.polyfit(q[..., k][t], c[..., k][t].astype('float32'), 1); q[..., k] = q[..., k] * m + b
        f = f.copy(); f[Y:Y+S, X:X+S] = np.clip(c * (1 - a) + q * a, 0, 255).astype('uint8'); out.append(f)
    return out
