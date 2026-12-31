"""Builds the 1980 half of the edit from episode-05/clips: small repairs, then cuts, close-ups and speed to fit the voices.
Usage: python3 prepare-part-2.py [segment names]"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from fix14 import fix14
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = f'{HERE}/../episode-05/clips', f'{HERE}/public/clips'
W, H = 704, 1248

def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{SRC}/clip-{n}.mp4', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, 'uint8').reshape(-1, H, W, 3).copy()

def soft(mask, s): return cv2.GaussianBlur(mask.astype('float32'), (0, 0), s)[..., None]

def fix16(v):  # ghost palm over the tower: keep the first frame there
    m = np.zeros((H, W)); m[:340, 545:] = 1; m = soft(m, 8)
    return [(f * (1 - m) + v[0] * m).astype('uint8') for f in v]

def fix17(v):  # passer-by in a modern green shirt becomes a white dishdasha
    out = []
    for f in v:
        h, s, val = [x.astype(int) for x in cv2.split(cv2.cvtColor(f, cv2.COLOR_BGR2HSV))]
        m = ((h > 48) & (h < 125) & (s > 16) & (val > 45)).astype('uint8')
        m[:285] = 0; m[640:] = 0; m[:, 420:] = 0
        m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3))), cv2.MORPH_CLOSE, np.ones((13, 13)))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        for i in range(1, n):
            if st[i, 4] < 400: m[lab == i] = 0
        g = np.clip(val * .55 + 105, 0, 225)[..., None]
        white = g * np.array([.93, .97, 1.])
        a = soft(cv2.dilate(m, np.ones((3, 3))), 1)
        out.append((f * (1 - a) + white * a).astype('uint8'))
    return out

def fix23(v):  # reddish smudge on the husband's shoulder
    out = []
    for f in v:
        lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype('float32')
        box = np.zeros((H, W)); box[265:350, 315:440] = 1
        m = box * (lab[..., 0] > 165) * (lab[..., 1] < 150)
        a = soft(m, 2.5)[..., 0]
        ref = lab[380:480, 380:440].reshape(-1, 3); ref = ref[ref[:, 0] > 190].mean(0)
        for c in (1, 2): lab[..., c] = lab[..., c] * (1 - a) + ref[c] * a
        lab[..., 0] = lab[..., 0] * (1 - a) + np.maximum(lab[..., 0], ref[0] - 6) * a
        out.append(cv2.cvtColor(np.clip(lab, 0, 255).astype('uint8'), cv2.COLOR_LAB2BGR))
    return out
def fix19(v):  # she faces the screen, so the side we see becomes the back of the phone
    x0, y0, S = 260, 370, 8
    gray = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[y0:y0 + 160, x0:x0 + 170] for f in v]
    ref = gray[2]; mask = np.zeros_like(ref)
    TL, TR, BL = np.float32([348.4, 416.5]), np.float32([383, 424.2]), np.float32([318, 477])
    quad = np.float32([TL, TR, TR + BL - TL + [6, 6], BL]) - [x0, y0]
    cv2.fillPoly(mask, [quad.astype('int32')], 255); mask = cv2.dilate(mask, np.ones((9, 9)))
    u = (TR - TL) / np.linalg.norm(TR - TL); d = np.float32([-u[1], u[0]])
    def warps(order):
        W2 = np.eye(2, 3, dtype='float32'); r = {}
        for i in order:
            _, W2 = cv2.findTransformECC(ref, gray[i], W2, cv2.MOTION_EUCLIDEAN, (3, 200, 1e-6), mask, 3); r[i] = W2.copy()
        return r
    A = {**warps(range(2, len(v))), **warps([1, 0])}
    pt = lambda M, a, b: M[:, :2] @ (TL + u * a + d * b - [x0, y0]) + M[:, 2]
    out = []
    for i, f in enumerate(v):
        M = np.mean([A[j] for j in range(max(0, i - 1), min(len(v), i + 2))], 0)
        big = cv2.resize(f[y0:y0 + 160, x0:x0 + 170], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
        q = lambda a, b: tuple(int(round(c * S)) for c in pt(M, a, b))
        body = np.median([big[q(a, b)[1], q(a, b)[0]] for a in (20, 24, 28) for b in (14, 17, 20)], 0)
        line = lambda a, b, a2, b2, w, col: cv2.line(big, q(a, b), q(a2, b2), [float(c) for c in col], int(w * S), cv2.LINE_AA)
        line(15.5, 4.7, 24, 4.7, 4.4, body)
        line(9.5, 10, 9.5, 19, 9.4, (96, 92, 90)); line(9.5, 10, 9.5, 19, 8, (44, 41, 40))
        for b in (10.2, 18.6):
            cv2.circle(big, q(9.5, b), int(3.2 * S), (112, 108, 104), -1, cv2.LINE_AA)
            cv2.circle(big, q(9.5, b), int(2.5 * S), (20, 17, 16), -1, cv2.LINE_AA)
            cv2.circle(big, q(8.8, b - .8), int(.7 * S), (190, 170, 160), -1, cv2.LINE_AA)
        cv2.circle(big, q(16.6, 10.5), int(1.1 * S), (205, 225, 235), -1, cv2.LINE_AA)
        f = f.copy(); f[y0:y0 + 160, x0:x0 + 170] = cv2.resize(big, (170, 160), interpolation=cv2.INTER_AREA); out.append(f)
    return out
def panel(i):  # clip-faces holds three close-ups side by side
    c = cv2.VideoCapture(f'{SRC}/clip-faces.mp4'); out = []
    while True:
        ok, f = c.read()
        if not ok: return out
        x = round(i * 418.6) + 8
        out.append(cv2.resize(f[:, x:x + 396], (W, H), interpolation=cv2.INTER_LANCZOS4))
FIX = {'14': fix14, '16': fix16, '19': fix19, '17': fix17, '23': fix23}

# name: clip, [(start, end), …] (reversed when end < start), length on screen, crop centre x, y and zoom
SEG = {
 '08w': ('08', [(0, .42)], .9, 0, 0, 1),
 '08c': ('face0', [(2.2, 5.0)], 3.1, 0, 0, 1),
 '14n': ('14', [(0, 4)], 4.0, 0, 0, 1),
 '16a': ('16', [(0, 2.05)], 2.35, 235, 600, 1.9),
 '16b': ('face1', [(0, 3.25)], 3.25, 0, 0, 1),
 '17a': ('17', [(0, 5.0)], 5.0, 0, 0, 1),
 '18a': ('18', [(0, 1.92)], 1.95, 0, 0, 1),
 '18o': ('face1', [(2.9, 5.0)], 2.15, 330, 465, 1.35),
 '18c': ('18', [(1.92, 4.85)], 2.95, 0, 0, 1),
 '18b': ('18', [(4.45, 5.0)], 1.0, 390, 400, 1.35),
 '19a': ('19', [(4.95, 7.0)], 3.15, 190, 420, 1.9),
 '19b': ('19', [(0, .9), (.9, 0)], 3.75, 0, 0, 1),
 '19c': ('19', [(2.7, 4.3)], 2.5, 525, 460, 1.95),
 '19d': ('19', [(4.95, 7.0)], 3.15, 330, 470, 1.6),
 '21a': ('21', [(0, 5.0)], 5.1, 0, 0, 1),
 '22a': ('22', [(0, 1.7)], 2.3, 0, 0, 1),
 '22b': ('22', [(1.8, 3.1)], 3.0, 215, 500, 1.85),
 '22c': ('22', [(4.3, 6.0)], 2.8, 0, 0, 1),
 '22r': ('14', [(3.95, 2.6)], 1.2, 0, 0, 1),
 '23a': ('23', [(0, 1.6)], 2.3, 0, 0, 1),
 '23b': ('23', [(.7, 1.75)], 2.2, 435, 360, 1.9),
 '23c': ('face2', [(0, 5.0)], 5.1, 0, 0, 1),
 '24a': ('24', [(0, 1.7)], 3.2, 0, 0, 1),
}
cache = {}
def make(name):
    clip, parts, dur, cx, cy, z = SEG[name]
    v = cache[clip]
    idx = []
    for a, b in parts: idx.append((a, b))
    total = sum(abs(b - a) for a, b in parts); n = round(dur * 30)
    w, h = W / z, H / z
    x = min(max(cx - w / 2, 0), W - w); y = min(max(cy - h / 2, 0), H - h)
    M = np.float32([[1080 / w, 0, -x * 1080 / w], [0, 1920 / h, -y * 1920 / h]])
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-vf', 'cas=0.45,scale=out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-g', '12', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', f'{OUT}/clip-{name}.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / n * total
        for a, b in idx:
            if t <= abs(b - a): t = a + t * (1 if b > a else -1); break
            t -= abs(b - a)
        f = v[min(max(int(t * 24), 0), len(v) - 1)]
        p.stdin.write(cv2.warpAffine(f, M, (1080, 1920), flags=cv2.INTER_LANCZOS4).tobytes())
    p.stdin.close(); p.wait(); return name

if __name__ == '__main__':
    names = sys.argv[1:] or list(SEG)
    for c in {SEG[n][0] for n in names}:
        cache[c] = panel(int(c[4])) if c.startswith('face') else FIX.get(c, lambda x: x)(load(c))
    with ThreadPoolExecutor(4) as ex: print(*ex.map(make, names))
    if '14n' in names:  # keep the clip's own sound
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{OUT}/clip-14n.mp4', '-i', f'{SRC}/clip-14.mp4', '-map', '0:v', '-map', '1:a?', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', f'{OUT}/t.mp4'], check=True); os.replace(f'{OUT}/t.mp4', f'{OUT}/clip-14n.mp4')
    if '08c' in names:  # the shop, then her face
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{OUT}/clip-08w.mp4', '-i', f'{OUT}/clip-08c.mp4', '-filter_complex', '[0:v][1:v]concat=n=2:v=1', '-c:v', 'libx264', '-crf', '12', '-g', '12', '-colorspace', 'bt709', f'{OUT}/clip-08n.mp4'], check=True)
