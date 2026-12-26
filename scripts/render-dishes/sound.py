"""Synthesise the 10 s soundtrack: plucked guitar plus foley driven by the simulations. args: out.wav hits.json"""
import json, sys, wave
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
SR, T = 48000, 10.0; n = int(SR * T); rng = np.random.default_rng(7)
L, R = np.zeros(n), np.zeros(n); t = np.arange(n) / SR


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); m = min(len(sig), n - i)
    if m > 0: L[i:i + m] += sig[:m] * gain * np.cos((pan + 1) * np.pi / 4); R[i:i + m] += sig[:m] * gain * np.sin((pan + 1) * np.pi / 4)


def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f * (1 / (1 + (lo / np.maximum(q, 1)) ** 4)) * (1 / (1 + (q / hi) ** 4)), len(x))


def pluck(freq, dur=1.6, bright=0.5):
    """Karplus-Strong string."""
    p = int(SR / freq); buf = band(rng.uniform(-1, 1, max(p, 64)), 60, 2500 + 5000 * bright)[:p]; out = np.empty(int(dur * SR)); k = 0
    while k < len(out):
        m = min(p, len(out) - k); out[k:k + m] = buf[:m]; k += m
        buf = 0.4985 * (buf + np.roll(buf, 1))
    out *= np.exp(-np.arange(len(out)) / SR * 1.7); out[:60] *= np.linspace(0, 1, 60)
    return out / (np.abs(out).max() + 1e-9)


def seg(sig, start, dur, fade=0.12):
    """Fade a layer in and out around its shot."""
    e = np.clip((t - start) / fade, 0, 1) * np.clip((start + dur - t) / fade, 0, 1); return sig * e


hz = lambda m: 440 * 2 ** ((m - 69) / 12)
bars = [(48, 55, 60, 64, 67), (45, 52, 57, 60, 64), (41, 53, 57, 60, 65), (43, 50, 55, 59, 67)]  # C Am F G
beat = 60 / 96
for b, ch in enumerate(bars):
    for k, (off, idx) in enumerate([(0, 0), (0.5, 2), (1, 3), (1.5, 4), (2, 1), (2.5, 3), (3, 4), (3.5, 2)]):
        add(pluck(hz(ch[idx]), 1.8, 0.35 + 0.3 * (k % 2)), b * 4 * beat + off * beat + rng.uniform(0, 0.006), 0.17 if idx else 0.24, -0.25 + 0.12 * idx)
    for q in range(4):
        kd = np.sin(2 * np.pi * (48 * np.arange(9600) / SR + 9 * (1 - np.exp(-np.arange(9600) / SR * 38)) / 6)) * np.exp(-np.arange(9600) / SR * 17)
        if q in (0, 2): add(kd, (b * 4 + q) * beat, 0.30)
        for h in (0, 0.5): add(band(rng.normal(size=2400), 6000, 14000) * np.exp(-np.arange(2400) / SR * 90), (b * 4 + q + h) * beat, 0.035 if h else 0.02, 0.3)
# shot 1: fat hissing on coals, with pops
z = band(rng.normal(size=n), 2500, 11000); am = 0.65 + 0.35 * band(rng.normal(size=n), 0.5, 9) / 0.02 * 0.02
s1 = seg(z * np.clip(am, 0.3, 1.2), 0, 2.5); L += 0.050 * s1; R += 0.050 * np.roll(s1, 400)
for _ in range(34):
    m = int(rng.uniform(0.003, 0.012) * SR); add(band(rng.normal(size=1200), 1200, 9000)[:m] * np.exp(-np.arange(m) / m * 5), rng.uniform(0.05, 2.35), rng.uniform(0.05, 0.22), rng.uniform(-.7, .7))
# shot 2: crisp crunches at the simulated impacts
for f, v in json.load(open(a[1])):
    m = int(0.11 * SR); e = np.exp(-np.arange(m) / SR * 48); x = band(rng.normal(size=m), 900, 7000) * e
    grains = np.zeros(m)
    for _ in range(7):
        i = int(rng.uniform(0, 0.05) * SR); grains[i:i + 300] += rng.normal(size=300) * np.exp(-np.arange(300) / 60)
    thud = np.sin(2 * np.pi * 150 * np.arange(m) / SR) * np.exp(-np.arange(m) / SR * 60)
    add(0.5 * x + 0.35 * band(grains, 1500, 9000) + 0.5 * thud, 2.5 + f / 24, 0.16 + 0.35 * min(v, 0.6), rng.uniform(-.4, .4))


def bubbles(start, dur, count, lo, hi, g):
    for _ in range(count):
        m = int(rng.uniform(0.025, 0.07) * SR); f0 = rng.uniform(lo, hi); q = np.arange(m) / SR
        add(np.sin(2 * np.pi * (f0 * q + f0 * 4 * q * q)) * np.sin(np.pi * np.arange(m) / m) ** 1.5, start + rng.uniform(0, dur), g * rng.uniform(0.3, 1), rng.uniform(-.5, .5))


# shot 3: sauce pouring; shot 4: soup simmering
p3 = seg(band(rng.normal(size=n), 350, 2600), 5.0, 2.5, 0.2); L += 0.055 * p3; R += 0.055 * np.roll(p3, 300); bubbles(5.1, 2.2, 60, 420, 1100, 0.055)
p4 = seg(band(rng.normal(size=n), 3000, 9000), 7.5, 2.5, 0.3); L += 0.012 * p4; R += 0.012 * np.roll(p4, 500); bubbles(7.55, 2.2, 55, 180, 520, 0.07)
for i, m in enumerate((48, 55, 60, 64, 72)): add(pluck(hz(m), 1.3, 0.7), 8.75 + i * 0.022, 0.20, -0.3 + 0.15 * i)
X = np.stack([L, R], 1); X = np.tanh(X * 1.25); X *= 0.84 / np.abs(X).max(); X[-int(0.35 * SR):] *= np.linspace(1, 0, int(0.35 * SR))[:, None]; X[:240] *= np.linspace(0, 1, 240)[:, None]
with wave.open(a[0], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((X * 32767).astype("<i2").tobytes())
db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1)
print("SOUND peak", round(20 * np.log10(np.abs(X).max()), 1), "dBFS; rms per shot", [db(X[int(i * 2.5 * SR):int((i + 1) * 2.5 * SR)]) for i in range(4)], "clipped", int((np.abs(X) >= 0.999).sum()))
