"""The portal drops them over Nizwa in 1980 (clip-15b), then the dust of the landing clears (clip-15c).
Built from the episode's own pictures: scene 15, the couple cut out of clip 14 (cutouts/), and the first frames of clip 16."""
import cv2, numpy as np, subprocess, sys
cv2.setNumThreads(2)
W, H = 1080, 1920
C = 'public/clips/clip-'
N, M = 80, 48  # frames of the fall and of the landing
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1))
rng = np.random.default_rng(5)

def noise(w, h, scale, seed):
    r = np.random.default_rng(seed); out = np.zeros((h, w), 'float32'); amp = 1
    for _ in range(5):
        g = r.random((max(2, int(h / scale) + 2), max(2, int(w / scale) + 2))).astype('float32')
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); amp *= .5; scale = max(3, scale / 2)
    return (out - out.min()) / (out.max() - out.min())

def writer(name):
    return subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-c:v', 'libx264', '-crf', '12', '-g', '12', '-colorspace', 'bt709', f'{C}{name}.mp4'], stdin=subprocess.PIPE)

def over(base, rgb, a):
    a = a[..., None]; return base * (1 - a) + rgb * a

# Painted dust: noise breaks the puffs into billows, lit from the upper left.
DUST_N = .6 * noise(W * 2, H * 2, 260, 3) + .4 * np.abs(noise(W * 2, H * 2, 150, 8) * 2 - 1)
def dust(puffs, drift):
    """puffs: (x, y, radius, opacity). Returns colour and alpha."""
    yy, xx = np.mgrid[0:H:2, 0:W:2].astype('float32'); F = np.zeros(xx.shape, 'float32')
    ox, oy = int(drift[0]) % W, int(drift[1]) % H
    n = DUST_N[oy:oy + H:2, ox:ox + W:2]
    for x, y, r, o in puffs:
        d2 = ((xx - x) ** 2 + (yy - y) ** 2) / (r * r); F = np.maximum(F, np.clip(1 - d2, 0, 1) * o)
    h = F + (n - .42) * 1.5 * (F > 0) * np.clip(F * 4, 0, 1)
    a = np.clip((h - .10) / .34, 0, 1); a = a * a * (3 - 2 * a) * .97
    q = cv2.GaussianBlur(h.astype('float32'), (0, 0), 12); gx = cv2.Sobel(q, cv2.CV_32F, 1, 0); gy = cv2.Sobel(q, cv2.CV_32F, 0, 1)
    l = np.clip(.55 + (gx * .5 + gy) * 4.2 + (n - .42) * .35, 0, 1)[..., None]
    col = np.array([112, 154, 188], 'float32') * (1 - l) + np.array([190, 222, 241], 'float32') * l
    up = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)
    return up(col.astype('float32')), np.clip(up(a.astype('float32')), 0, 1)

def fall():
    cut = [cv2.imread(f'cutouts/{i}.png', -1).astype('float32') for i in range(10)]
    for q in cut: q[..., :3] *= q[..., 3:] / 255  # premultiplied for clean edges
    bg = cv2.imread('public/scene-15.jpg'); bg = cv2.resize(bg, (W * 2, H * 2), interpolation=cv2.INTER_LANCZOS4)
    land = np.array([948., 1235.])  # the open square beside the fort, in 1080 x 1920
    o = np.array([.62 * W, .48 * H]); z0 = 1.24; c0 = o + (np.array([W / 2, H / 2]) - o) / z0  # where shot 15 ends
    S = 1000; yy, xx = np.mgrid[0:S, 0:S].astype('float32'); xx = xx / S * 2 - 1; yy = yy / S * 2 - 1; r = np.hypot(xx, yy); th = np.arctan2(yy, xx)
    out = writer('15b'); keep = []
    for i in range(N):
        t = i / 30
        e = ease((t - .75) / 1.45); z = z0 + (2.15 - z0) * e
        c = c0 + (np.array([830., 1130.]) - c0) * e
        lim = np.array([W / 2 / z, H / 2 / z]); c = np.clip(c, lim, np.array([W, H]) - lim)
        shake = (rng.random(2) - .5) * 2 * (np.interp(t, [2.12, 2.16, 2.5], [0, 13, 0]))
        A = np.array([[z / 2, 0, W / 2 - c[0] * z + shake[0]], [0, z / 2, H / 2 - c[1] * z + shake[1]]], 'float32')
        f = cv2.warpAffine(bg, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype('float32')
        toscreen = lambda p: (np.asarray(p) - c) * z + np.array([W / 2, H / 2])
        # the portal opens in the sky, they drop out, it closes behind them
        op = float(ease(t / .3) * (1 - ease((t - 1.0) / .35))); P = toscreen((c0[0] - 10, c0[1] - 690 / z0))
        if op > .02:
            sw = .5 + .5 * np.sin(th * 3 + r * 13 - t * 15); sw2 = .5 + .5 * np.sin(th * 5 + r * 21 - t * 19)
            fade = np.clip((1 - r) * 3.2, 0, 1)
            m = np.clip(sw * 1.3 - .15, 0, 1)[..., None]; core = np.clip(1 - r * 1.5, 0, 1)[..., None]
            col = np.array([70, 178, 240]) * m + np.array([176, 178, 52]) * (1 - m) + (sw2 ** 4)[..., None] * 70
            col = np.clip(col * (1 - core) + np.array([235, 252, 255]) * core * 1.1, 0, 255).astype('float32')
            w, h = 470 * op, 175 * op; B = np.array([[w / (S / 2), 0, P[0] - w], [0, h / (S / 2), P[1] - h]], 'float32')
            pc = cv2.warpAffine(col, B, (W, H), borderMode=cv2.BORDER_REPLICATE); pa = cv2.warpAffine((fade * (.72 + .28 * sw)).astype('float32'), B, (W, H))
            glow = cv2.resize(cv2.GaussianBlur(cv2.resize(pa, (135, 240)), (0, 0), 9), (W, H))
            f = f + glow[..., None] * np.array([120, 190, 220]) * .8
            f = np.minimum(over(f, pc, np.clip(pa * 1.25, 0, 1)), 255)
        # the couple: out of the portal, a beat in mid-air, then down to the square
        tl = 2.13
        if .22 < t < tl:
            acc = np.zeros((H, W, 4), 'float32'); K = 5
            for k in range(K):  # motion blur
                s = min(t + k / K / 30 * .6, tl)
                p1 = float(ease((s - .22) / .55)); u = float(np.clip((s - .85) / (tl - .85), 0, 1)); q = u ** 2.1
                start = P + np.array([5, -120 + 820 * p1]); end = toscreen(land)
                pos = start * (1 - q) + end * q + np.array([np.sin(u * 3.14) * 190, 0])
                size = (.46 + .20 * p1) * (1 - u) ** 1.25 + .062 * u
                ang = np.sin(s * 9) * 3 * (1 - u) - 48 * u ** 1.3
                n = 6 - abs(int(s * 17) % 10 - 5); q4 = cut[n]
                R = cv2.getRotationMatrix2D((520, 800), ang, size); R[:, 2] += pos - np.array([520, 800])
                if size < .3: q4 = cv2.GaussianBlur(q4, (0, 0), min(8, .35 / size))
                acc += cv2.warpAffine(q4, R.astype('float32'), (W, H), flags=cv2.INTER_LINEAR) / K
            if t < .95:  # still inside the portal above its mouth
                acc *= np.clip((np.arange(H, dtype='float32')[:, None, None] - P[1] + 25) / 60, 0, 1)
            f = f * (1 - acc[..., 3:] / 255) + acc[..., :3]
        if t >= tl:  # puff on the ground
            u = (t - tl) / (N / 30 - tl); L = toscreen(land); R0 = 70 + 380 * u ** .5
            pf = [(L[0] + np.cos(a) * R0 * .75 * m, L[1] - 20 - abs(np.sin(a)) * R0 * .45 * m, R0 * (.42 + .25 * m) , 1.0) for a, m in zip(np.linspace(0, 6.28, 13), [1, .7, .9, .6, 1, .8, .7, 1, .6, .9, .75, 1, .5])]
            f = over(f, *dust(pf, (300 + 60 * u, 200)))
        g = np.clip(f, 0, 255).astype('uint8'); out.stdin.write(g.tobytes())
        if i in (5, 12, 20, 28, 36, 44, 52, 60, 66, 76): keep.append(cv2.resize(g, (260, 462)))
    out.stdin.close(); out.wait(); cv2.imwrite('out/fall.jpg', cv2.vconcat([cv2.hconcat(keep[:5]), cv2.hconcat(keep[5:])]))

def landing():
    c = cv2.VideoCapture('../episode-05/clips/clip-16.mp4'); v = [cv2.resize(c.read()[1], (W, H), interpolation=cv2.INTER_LANCZOS4).astype('float32') for _ in range(7)]
    v = [np.clip(q * 1.35 - cv2.GaussianBlur(q, (0, 0), 1.6) * .35, 0, 255) for q in v]
    P = [(rng.random() * W * 1.2 - .1 * W, 250 + rng.random() * 1700, 260 + rng.random() * 300, rng.random()) for _ in range(46)]
    out = writer('15c'); keep = []
    for i in range(M):
        u = i / (M - 1); f = v[round(u * 6)]  # she is smiling here; later frames are not used
        p = float(np.interp(i, [0, 12], [30, 0])); z = 1.06 + .03 * u + p / 500
        Q = np.array([[z, 0, W / 2 * (1 - z) + (rng.random() - .5) * 2 * p], [0, z, H * .55 * (1 - z) + (rng.random() - .5) * 2 * p]], 'float32')
        f = cv2.warpAffine(f, Q, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        # high dust thins first, the last of it hangs at their feet
        pf = []
        for x, y, r, w in P:
            g = float(ease((u - .26 * (y / H) - .12 * w) / .46))
            pf.append((x + (x - W / 2) * .55 * g, y + 70 * g, r * (1 + .3 * u), 1.35 * (1 - g)))
        dc, da = dust(pf, (200 + 130 * u, 500 - 90 * u)); f = over(f, dc, np.maximum(da, float(1 - ease(u / .2))))
        g = np.clip(f, 0, 255).astype('uint8'); out.stdin.write(g.tobytes())
        if i % 6 == 0: keep.append(cv2.resize(g, (260, 462)))
    out.stdin.close(); out.wait(); cv2.imwrite('out/land.jpg', cv2.hconcat(keep))

{'fall': fall, 'land': landing}[sys.argv[1]]()
