"""Sound of the drop: his own scream from clip 14 falling away, rushing air, the thud and the settling dust."""
import numpy as np, subprocess
R = 48000; n = int(R * 4.2); t = np.arange(n) / R; g = np.random.default_rng(2)
x = np.frombuffer(subprocess.run('ffmpeg -v error -i ../episode-05/clips/clip-14.mp4 -ac 1 -ar 48000 -f f32le -'.split(), capture_output=True).stdout, 'float32')
def low(s, cut):
    F = np.fft.rfft(s); f = np.fft.rfftfreq(len(s), 1 / R); return np.fft.irfft(F / (1 + (f / cut) ** 4), len(s))
E = np.sqrt(np.convolve(x ** 2, np.ones(4800) / 4800, 'same')); print('loudness by 0.25 s', np.round(E[::12000], 2))
a = int(np.argmax(np.convolve(E, np.ones(int(R * 1.75)), 'valid'))); v = x[a:a + int(R * 1.75)].copy(); print('from', a / R)
v /= np.abs(v).max(); k = np.arange(len(v)) / R; far = np.clip((k - .55) / 1.2, 0, 1)
v = v * (1 - far) + low(v, 1500) * far; v *= np.clip(k / .04, 0, 1) * (1 - .88 * far) * np.clip((1.75 - k) / .06, 0, 1)
s = np.zeros(n); i = int(.36 * R); s[i:i + len(v)] += .62 * v
w = g.standard_normal(n); air = low(w, 900) - low(w, 180); air /= np.abs(air).max(); s += .30 * air * np.clip((t - .7) / 1.2, 0, 1) ** 1.5 * (t < 2.12)
q = t - 2.13; on = q > 0
s += on * .75 * np.sin(2 * np.pi * (48 * q + 5 * (1 - np.exp(-q * 14)))) * np.exp(-np.clip(q, 0, 9) * 9)
d = low(w, 700); d /= np.abs(d).max(); s += on * d * (.5 * np.exp(-np.clip(q, 0, 9) * 7) + .13 * np.exp(-np.clip(q, 0, 9) * 1.6))
for _ in range(22):  # pebbles
    p = 2.25 + g.random() ** 1.6 * 1.3; z = t - p; s += (z > 0) * np.sin(2 * np.pi * (900 + 1500 * g.random()) * z) * np.exp(-np.clip(z, 0, 9) * 130) * .06 * g.random()
s *= np.clip((4.2 - t) / .4, 0, 1); s = np.tanh(s * 1.1) * .8
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', '-', 'public/audio/fall.wav'], input=s.astype('float32').tobytes(), check=True)
