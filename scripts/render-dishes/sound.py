# /// script
# requires-python = ">=3.9"
# dependencies = ["librosa>=0.11", "numpy", "scipy", "soundfile", "pyloudnorm"]
# ///
"""Mix the 10 s soundtrack from real recordings, timed to the simulations.

    uv run sound.py out.wav hits.json sounds_dir [stems_dir]

uv reads the note at the top and sets librosa up by itself. The recordings are CC0 (see fetch_sounds.py): cooking from
BigSoundBank, strings, cajon and shaker from the Versilian Community Sample Library."""
import glob, json, os, sys
import librosa, numpy as np, pyloudnorm, soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfiltfilt

out, hits, lib = sys.argv[1:4]; stems = sys.argv[4] if len(sys.argv) > 4 else None
SR, FPS, SHOT, T = 48000, 24, 2.5, 10.0; N = int(SR * T); rng = np.random.default_rng(11)
db = lambda g: 10 ** (g / 20)
TARGET = -14.0  # LUFS, about what TikTok, Reels and YouTube play at


# ---------------------------------------------------------------- recordings
def rec(name, start=0.0, dur=None, pitch=0.0):
    """A recording as mono 48 kHz. pitch in semitones slows it like tape, which makes thin liquids sound thicker."""
    y, sr = librosa.load(os.path.join(lib, "rec", name + ".mp3"), sr=None, mono=True, offset=start, duration=dur)
    return librosa.resample(y, orig_sr=sr * 2 ** (pitch / 12), target_sr=SR, res_type="soxr_hq")


def band(y, lo=None, hi=None):
    if lo: y = sosfiltfilt(butter(2, lo, "high", fs=SR, output="sos"), y)
    if hi: y = sosfiltfilt(butter(2, hi, "low", fs=SR, output="sos"), y)
    return y


def level(y, target):
    """Bring a steady sound to an RMS level in dB."""
    return y * db(target) / (np.sqrt((y ** 2).mean()) + 1e-9)


def steady(y, dur):
    """The stretch of a recording with the most even, lively sound: no gaps, no knocks."""
    r = librosa.feature.rms(y=y, frame_length=4096, hop_length=2048)[0]; w = max(1, int(dur * SR / 2048))
    best = min(range(max(1, len(r) - w)), key=lambda i: r[i:i + w].std() / (r[i:i + w].mean() + 1e-9) - 0.15 * np.log(r[i:i + w].mean() + 1e-9))
    return y[best * 2048:best * 2048 + int(dur * SR)]


def edges(y, a, b):
    y = y.copy(); a, b = min(y.shape[-1], int(a * SR)), min(y.shape[-1], int(b * SR))
    if a: y[..., :a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: y[..., -b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return y


class Track:
    def __init__(s): s.x = np.zeros((2, N + SR))

    def add(s, y, at, gain=1.0, pan=0.0):
        i = max(0, int(at * SR)); m = min(y.shape[-1], N + SR - i); a = (pan + 1) * np.pi / 4
        if m > 0: s.x[0, i:i + m] += y[:m] * gain * np.cos(a) * 1.2; s.x[1, i:i + m] += y[:m] * gain * np.sin(a) * 1.2

    def wide(s, takes, at, gain=1.0):
        """Three different moments of one recording across the room: mono microphones, but a real space."""
        for y, p, g in zip(takes, (0.0, -0.85, 0.85), (1.0, 0.6, 0.6)): s.add(y, at, gain * g, p)


def room(x, secs, wet, dark, seed):
    """A small room around the sound."""
    r = np.random.default_rng(seed); n = int(secs * SR); ir = r.normal(size=(2, n)) * np.exp(-np.arange(n) / SR * 6.9 / secs)
    ir = np.stack([band(c, 250, dark) for c in ir]); ir[:, :int(0.008 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    return x + wet * np.stack([fftconvolve(c, i)[:x.shape[1]] for c, i in zip(x, ir)])


# ---------------------------------------------------------------- cooking
cook = Track(); L = SHOT + 0.25; part = lambda y, o, d=L: y[int(o * SR):int((o + d) * SR)]
# 1. barbecue: meat sizzling in fat over a crackling fire
s = band(rec("0144"), 180, 6500); cook.wide([edges(level(q, -26), 0.02, 0.25) for q in (steady(s, L), part(s, 1.0), part(s, 5.5))], 0.0)
s = band(rec("2507", 18, 14), 150, 5000); cook.wide([edges(level(part(s, o), -30), 0.02, 0.25) for o in (0.5, 4, 8)], 0.0)  # fat bubbling under the hiss
f, _ = librosa.load(os.path.join(lib, "rec", "2857.mp3"), sr=SR, mono=True, duration=30)
on = librosa.onset.onset_strength(y=f, sr=SR, hop_length=1024); at = int(np.argmax(np.convolve(on, np.ones(int(L * SR / 1024)), "valid"))) * 1024; f = f[at:at + int(L * SR)]
cook.add(edges(f / np.abs(f).max(), 0.02, 0.25), 0.0, 0.26, 0.15)

# 2. lumpia: oil still bubbling behind, and a real crunch each time a roll lands
s = band(rec("2507", 4, 16), 200, 9000); cook.wide([edges(level(part(s, o), -28), 0.12, 0.2) for o in (1, 5, 9)], SHOT - 0.05)


def crunches(name, count, dur):
    """The crispest bites of a recording, each starting exactly on its crack."""
    y = band(rec(name), 120, 14000); m = int(dur * SR); c = []
    for i in librosa.onset.onset_detect(y=y, sr=SR, hop_length=256, backtrack=True, units="samples"):
        q = y[i:i + m]
        if len(q) == m: top = np.abs(q).max(); c.append((top / (np.sqrt((q[int(0.6 * m):] ** 2).mean()) + 1e-3), max(0, i + int(np.argmax(np.abs(q[:int(0.05 * SR)]))) - int(0.004 * SR)), top))
    loud = np.percentile([k[2] for k in c], 60); c = sorted((k for k in c if k[2] >= loud), key=lambda k: -k[0])[:count]
    return [edges(y[i:i + m] / np.abs(y[i:i + m]).max(), 0.001, dur * 0.6) for _, i, _ in c]


shot_ = lambda nm: [librosa.load(p, sr=SR)[0] for p in sorted(glob.glob(os.path.join(lib, "vcsl", nm)))]
one = lambda y: y / (np.abs(y).max() + 1e-9)
crisp, snap, knock = crunches("1432", 9, 0.16), crunches("0596", 7, 0.12), shot_("Cajon_hit1_mp_*.wav"); crunch = Track()
for k, (fr, v) in enumerate(json.load(open(hits))):
    at = SHOT + (fr - 1) / FPS; g = 0.30 + 0.75 * min(v, 0.6); p = rng.uniform(-0.45, 0.45)  # harder landings are louder
    crunch.add(crisp[k % len(crisp)], at, 0.95 * g, p); crunch.add(snap[k % len(snap)], at + 0.002, 0.62 * g, p); crunch.add(one(band(knock[k % 2], 90, 900))[:int(0.12 * SR)], at, 0.28 * g, p)
cook.x += crunch.x

# 3. adobo: a warm, thick pour that stops when the stream does (frame 50)
POUR = (2 * SHOT + 5 / FPS, 2 * SHOT + 50 / FPS); y = band(rec("1155", pitch=-3.5), 110, 5200)
r = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]; end = np.flatnonzero(r > 0.22 * np.percentile(r, 90))[-1] * 512
y = y[max(0, end - int((POUR[1] - POUR[0]) * SR)):end + int(0.35 * SR)]; cook.add(edges(level(y, -20), 0.10, 0.30), POUR[0], 1.0, 0.1)
s = band(rec("0492", 1, 11, -2), 70, 2600); cook.wide([edges(level(part(s, o), -33), 0.2, 0.25) for o in (0.5, 3, 6)], 2 * SHOT)

# 4. sinigang: broth simmering, with a breath of steam
s = band(rec("0492", 1, 12), 70, 7000); cook.wide([edges(level(part(s, o, L + 0.3), -23), 0.15, 0.5) for o in (0.2, 3.6, 7.0)], 3 * SHOT - 0.05)
s = band(rec("0149", 1, 11), 1200, 7000); cook.wide([edges(level(part(s, o, L + 0.3), -37), 0.3, 0.5) for o in (0.2, 3.0, 6.0)], 3 * SHOT - 0.05)

# ---------------------------------------------------------------- music: plucked strings, cajon and shaker
strings, drums, BEAT, kept = Track(), Track(), SHOT / 4, {}
shift = lambda n, o: n[:-1] + str(int(n[-1]) + o)  # the library writes its notes an octave below what sounds
have = {shift(os.path.basename(p).split("_Main_")[1].split("_")[0], 1) for p in glob.glob(os.path.join(lib, "vcsl", "Strumstick*"))}


def string(note, hard):
    """A recorded string, cut to its pluck and nudged onto concert pitch. Notes nobody recorded drop an octave."""
    while note not in have: note = shift(note, -1 if librosa.note_to_midi(note) > 60 else 1)
    if (note, hard) not in kept:
        y, sr = librosa.load(glob.glob(os.path.join(lib, "vcsl", f"Strumstick_*_Main_{shift(note, -1)}_vl{3 if hard else 2}_*.wav"))[0], sr=None, mono=True, duration=3.5); want = librosa.note_to_hz(note)
        i = int(np.argmax(np.abs(y) > 0.12 * np.abs(y).max())); y = y[max(0, i - int(0.002 * sr)):]
        got = np.median(librosa.yin(y[int(0.12 * sr):int(0.9 * sr)], fmin=want * 0.94, fmax=want * 1.06, sr=sr, frame_length=8192)); cents = 1200 * np.log2(got / want)
        y = librosa.resample(y, orig_sr=sr * (want / got if abs(cents) < 60 else 1), target_sr=SR, res_type="soxr_hq"); kept[note, hard] = one(edges(band(y, 80), 0.001, 0.6)); print("string", note, "hard" if hard else "soft", f"{cents:+.0f} cents")
    return kept[note, hard]


for b, ch in enumerate((("D3", "A3", "D4", "F#4", "A4"), ("B3", "D4", "F#4", "B4", "D5"), ("G3", "D4", "G4", "B4", "D5"), ("A3", "E4", "A4", "C#5", "E5"))):  # one chord to a shot
    stop = 6 if b == 3 else 8  # the last bar makes room for the closing strum
    for k, i in enumerate((0, 2, 3, 1, 4, 3, 2, 3)[:stop]):
        at = b * SHOT + k * BEAT / 2 + (0.028 if k % 2 else 0) + rng.normal(0, 0.005); strings.add(string(ch[i], k in (0, 4)), max(0, at), (0.52 if k == 0 else 0.40 if k == 4 else 0.30) * rng.uniform(0.9, 1.08), -0.30 + 0.13 * i)
    low, slap, soft, down, up = map(shot_, ("Cajon_hit1_f_*.wav", "Cajon_hit2_mp_*.wav", "Cajon_hit3_p_*.wav", "Mid_ShakerDouble_Down_*.wav", "Mid_ShakerDouble_Up_*.wav"))
    for q, (hit, g) in {0: (low, 0.62), 2: (slap, 0.30), 3: (low, 0.34), 4: (low, 0.50), 6: (slap, 0.34), 7: (soft, 0.16)}.items():
        if q < stop: drums.add(one(hit[(b + q) % 2]), max(0, b * SHOT + q * BEAT / 2 + rng.normal(0, 0.004)), g * rng.uniform(0.92, 1.05), -0.05)
    for q in range(stop): drums.add(one((up if q % 2 else down)[(b + q // 2) % 2]), max(0, b * SHOT + q * BEAT / 2 + (0.022 if q % 2 else 0) + rng.normal(0, 0.004)), (0.07 if q % 2 else 0.10) * rng.uniform(0.85, 1.1), 0.35)
for i, n in enumerate(("D3", "A3", "D4", "F#4", "A4", "D5")): strings.add(string(n, True), 3 * SHOT + 3 * BEAT + i * 0.024, 0.46, -0.3 + 0.12 * i)  # closing strum on the title

# ---------------------------------------------------------------- mix
music = room(strings.x, 0.9, 0.20, 5200, 3) + room(drums.x, 0.5, 0.12, 6000, 4); food = room(cook.x, 0.35, 0.10, 6500, 5)
env = librosa.feature.rms(y=librosa.to_mono(crunch.x), frame_length=2048, hop_length=512)[0]; env = np.interp(np.arange(N + SR), np.arange(len(env)) * 512, np.convolve(env, np.ones(9) / 9, "same"))
music *= 1 - 0.35 * np.clip(env / (env.max() + 1e-9), 0, 1)  # the strings step back while the rolls land
meter = pyloudnorm.Meter(SR); loud = lambda x: meter.integrated_loudness(x[:, :N].T)
music *= db(-18.5 - loud(music)); food *= db(-17.5 - loud(food)); X = edges((music + food)[:, :N], 0.006, 0.45)


def peaks(x):
    """The true peak around each sample, as a phone's converter would play it."""
    up = np.abs(librosa.resample(x, orig_sr=SR, target_sr=SR * 4, res_type="soxr_hq")).max(0)[:x.shape[1] * 4]
    return np.pad(up, (0, x.shape[1] * 4 - len(up))).reshape(-1, 4).max(1)


cut = 0
for _ in range(4):  # louder, then hold the peaks, until both are right
    X *= db(TARGET - loud(X)); need = np.minimum(1, db(-1.2) / np.maximum(peaks(X), 1e-9)); w = int(0.004 * SR)
    g = uniform_filter1d(minimum_filter1d(need, 2 * w + 1), w); X *= g; cut = max(cut, -20 * np.log10(g.min()))
sf.write(out, X.T, SR, subtype="PCM_16")
if stems:
    os.makedirs(stems, exist_ok=True)
    for n, x in (("food", food), ("music", music), ("crunch", crunch.x)): sf.write(os.path.join(stems, n + ".wav"), x[:, :N].T.clip(-1, 1), SR, subtype="PCM_16")
print("SOUND", round(loud(X), 1), "LUFS; true peak", round(20 * np.log10(peaks(X).max()), 1), "dB; most limiting", round(float(cut), 1), "dB; crunches", len(crisp), len(snap), "; pour ends", round(POUR[1], 2), "s")
