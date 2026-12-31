"""Longer final scream that drifts away: stretch its tail, add courtyard echo, fade slowly."""
import subprocess, numpy as np
R = '/home/user/hekayat-lazord-gifts/'
SR, LEN = 48000, 4.4
def load(start, dur, af='anull'):
    c = f'ffmpeg -v error -ss {start} -t {dur} -i {R}episode-04/clips/clip-11.mp4 -af {af} -ac 1 -ar {SR} -f f32le -'
    return np.frombuffer(subprocess.run(c.split(), capture_output=True, check=True).stdout, np.float32).copy()
a = load(3.45, 0.75)
b = load(4.05, 0.99, 'rubberband=tempo=0.42:formant=preserved:transients=smooth:window=long')
x = int(.15 * SR); ramp = np.linspace(0, 1, x)
s = np.concatenate([a[:-x], a[-x:] * np.sqrt(1 - ramp) + b[:x] * np.sqrt(ramp), b[x:]])
# Undo the clip's own drop in level so that the fade below is the only one.
n = int(.12 * SR); rms = np.sqrt(np.convolve(s**2, np.ones(n) / n, 'same')) + 1e-4
s *= np.clip(.37 / rms, .5, 3.5)
N = int(LEN * SR); s = np.pad(s, (0, max(0, N - len(s))))[:N]
t = np.arange(N) / SR
s *= np.interp(t, [0, 2.6, 3.2], [1, 1, 0])
rng = np.random.default_rng(4); m = int(1.5 * SR); tt = np.arange(m) / SR
out = []
for ch in range(2):
    ir = rng.standard_normal(m) * np.exp(-tt * 2.6); ir[:int(.02 * SR)] = 0
    ir = np.convolve(ir, np.ones(9) / 9, 'same'); ir /= np.sqrt((ir**2).sum())
    k = N + m; wet = np.fft.irfft(np.fft.rfft(s, k) * np.fft.rfft(ir, k), k)[:N]
    far = np.interp(t, [0, .5, 3.4], [0, .25, 1])
    y = s * (1 - .75 * far) + wet * far * .9
    out.append(y * 10 ** (np.interp(t, [0, 1.1, 2.4, 3.6, LEN - .05], [0, -1, -6, -10, -40]) / 20))
y = np.clip(np.stack(out, 1), -.95, .95).astype(np.float32)
subprocess.run(f'ffmpeg -y -v error -f f32le -ar {SR} -ac 2 -i - {R}ep4-reel/public/audio/scream-11.wav'.split(), input=y.tobytes(), check=True)
for i in np.arange(0, LEN, .4): print(f'{i:.1f}s {20*np.log10(np.sqrt((y[int(i*SR):int((i+.4)*SR)]**2).mean())+1e-6):.0f}', end=' | ')
