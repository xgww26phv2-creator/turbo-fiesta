"""Original festive groove for the promo (afro/amapiano-flavoured), synthesised with numpy.
Deterministic: fixed seed. Writes 44.1 kHz stereo WAV.
Usage: python3 -I groove.py out.wav
"""
import sys, wave
import numpy as np

SR = 44100
BPM = 112.0
DUR = 32.0
beat = 60.0 / BPM
s16 = beat / 4
N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)


def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * (1 - max(pan, 0))
    R[i:i + len(sig)] += sig * (1 + min(pan, 0))


def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    e = np.exp(-t / d)
    na = max(1, int(a * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


def kick():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(n, 0.001, 0.16) * 1.0


def clap():
    n = int(0.25 * SR)
    x = rng.standard_normal(n)
    x = x - np.concatenate([[0], x[:-1]]) * 0.6
    e = env(n, 0.001, 0.07)
    for k in (0.0, 0.011, 0.022):
        e[int(k * SR):] += 0.0
    return x * e * 0.35


def shaker(acc):
    n = int(0.07 * SR)
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))  # crude high-pass
    return x * env(n, 0.004, 0.02) * (0.10 if acc else 0.05)


def logdrum(freq, length=0.5):
    n = int(length * SR); t = np.arange(n) / SR
    f = freq * (1 + 0.6 * np.exp(-t / 0.02))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    return np.tanh(1.6 * x) * env(n, 0.003, 0.22) * 0.38


def stab(freqs, length=0.32):
    n = int(length * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for h in range(1, 7):
            x += np.sin(2 * np.pi * f * h * t + h) / (h ** 1.4)
    return x * env(n, 0.006, 0.12) * 0.05


def pad(freqs, length):
    n = int(length * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for det in (-0.4, 0.4):
            x += np.sin(2 * np.pi * (f + det) * t) + 0.3 * np.sin(4 * np.pi * (f + det) * t)
    a = np.minimum(1, t / 0.3) * np.minimum(1, (length - t) / 0.3)
    return x * a * 0.018


def crash(length=2.0):
    n = int(length * SR)
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))
    return x * env(n, 0.001, 0.6) * 0.18


def riser(length):
    n = int(length * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))
    return x * (t / length) ** 2 * 0.22


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)

# C  G  Am  F  (festive, major)
prog = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
bass = [36, 43, 45, 41]

bar = beat * 4
nbars = int(DUR / bar) + 1
BREAK = (21.55, 23.0)   # "et ce n'est que le début": strip to pad + riser, drop on 23.0

for b in range(nbars):
    t0 = b * bar
    ch = prog[b % 4]
    add(pad([note(m) for m in ch], bar), t0, 1.0)
    for s in range(16):
        t = t0 + s * s16
        if t >= DUR:
            break
        in_break = BREAK[0] <= t < BREAK[1]
        intro = t < 2.35
        # shaker everywhere except break
        if not in_break:
            add(shaker(s % 4 == 2), t + (0.008 if s % 2 else 0), 1.0, 0.35)
        if in_break:
            continue
        if s in (0, 8) or (s in (6, 14) and not intro):
            add(kick(), t, 0.9)
        if s in (4, 12) and not intro:
            add(clap(), t, 1.0, -0.1)
        if not intro and s in (0, 3, 6, 10, 11, 14):
            add(logdrum(note(bass[b % 4] + (12 if s in (10, 11) else 0))), t, 1.0)
        if s in (2, 7, 10, 15):
            add(stab([note(m + 12) for m in ch]), t, 1.0, 0.2 if s % 2 else -0.2)

add(crash(), 0.0, 1.0)
add(crash(), 2.35, 0.8)
add(crash(), 9.6, 0.7)
add(riser(BREAK[1] - BREAK[0]), BREAK[0], 1.0)
add(crash(2.5), BREAK[1], 1.0)
add(crash(), 27.0, 0.8)

mix = np.stack([L, R], 1)
# fade out last 1.2 s
fo = int(1.6 * SR)
mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = np.tanh(mix * 1.3)
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.89
pcm = (mix * 32767).astype("<i2")
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("wrote", sys.argv[1], DUR, "s")
