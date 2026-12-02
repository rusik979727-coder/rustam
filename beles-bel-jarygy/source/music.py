"""Кинематографиялық эмбиент музыка (пиано + пад), сахнаға сай көңіл-күй. music.py BUILD"""
import json, sys, wave
import numpy as np

B = sys.argv[1]
TL = json.load(open(f"{B}/timeline.json"))
st = {c["n"]: c["start"] for c in TL["clips"]}
T = TL["total_clips"] + TL["end"] + 1.5
SR = 48000
N = int(T * SR)
out = np.zeros((N, 2))
rng = np.random.default_rng(3)


def ta(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)


def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    sig = sig[:N - i]
    out[i:i + len(sig), 0] += sig * g * np.sqrt(0.5 * (1 - pan)) * 1.41
    out[i:i + len(sig), 1] += sig * g * np.sqrt(0.5 * (1 + pan)) * 1.41


def piano(m, dur=3.0):
    t = ta(dur); f = hz(m); s = np.zeros_like(t)
    for h, a in [(1, 1), (2, .45), (3, .22), (4, .12), (5, .06)]:
        s += a * np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h)) * np.exp(-t * (1.6 + h * 0.9))
    return s * np.minimum(1, t / 0.005) * 0.35


def pad(ms, dur, bright=0.5):
    t = ta(dur); s = np.zeros_like(t)
    for m in ms:
        for det in (-0.08, 0, 0.08):
            f = hz(m) * 2 ** (det / 12)
            s += np.sin(2 * np.pi * f * t + rng.random() * 6) + bright * 0.3 * np.sin(4 * np.pi * f * t)
    env = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.2)
    return s * env / (len(ms) * 3) * 0.5


def drone(m, dur):
    t = ta(dur)
    s = np.sin(2 * np.pi * hz(m) * t) + 0.5 * np.sin(2 * np.pi * hz(m) * 1.5 * t + 1)
    s *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t)
    return s * np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 1.5) * 0.18


def thump(at, g=1.0):  # жүрек соғысы
    for o in (0, 0.28):
        t = ta(0.35); f = 55 + 40 * np.exp(-t * 30)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12) * (0.9 if o else 1), at + o, 0.45 * g)


# A: 01–05, мұңды минор (Am F C G), 3.2 сек аккорд
CH_A = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]]
a0, a1 = 0.0, st["06"]
k, t = 0, a0
while t < a1:
    ch = CH_A[k % 4]
    add(pad([m - 12 for m in ch] + ch, 3.6, 0.3), t, 0.55)
    for j, m in enumerate([ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]):
        add(piano(m, 2.5), t + j * 0.8, 0.55 * (0.8 if j else 1), pan=(-0.3 + 0.2 * j))
    k += 1; t += 3.2

# B: 06 — тыныштық (музыка тоқтайды), тек төмен дрон
add(drone(33, st["07"] - st["06"] + 1.0), st["06"] - 0.2, 0.8)
# C: 07–09 — қорқыныш, жүрек соғысы, қараңғы дрон
c0, c1 = st["07"], st["10"]
add(drone(33, c1 - c0 + 0.8), c0, 1.0)
add(pad([45, 52, 57, 60], c1 - c0 + 0.6, 0.1), c0, 0.45)
t = c0 + 0.3
while t < st["08"]:
    thump(t, 1.0); t += 0.95
for m, dt in [(69, 0), (67, 1.6), (64, 3.2), (65, 4.8), (64, 6.4), (62, 8.0)]:
    if st["08"] + dt < c1: add(piano(m, 3.0), st["08"] + dt, 0.45)

# D: 10 → финал, жарық мажор (C G Am F), жоғары регистр
CH_D = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
d0, d1 = st["10"], T - 1.0
k, t = 0, d0
mel = [76, 74, 72, 74, 76, 79, 76, 72]
while t < d1:
    ch = CH_D[k % 4]
    add(pad([m - 12 for m in ch] + ch + [ch[0] + 12], 3.4, 0.8), t, 0.6)
    for j in range(4):
        add(piano(ch[j % 3] + 12, 2.2), t + j * 0.4, 0.4, pan=0.3)
        add(piano(ch[(j + 1) % 3] + 12, 2.2), t + j * 0.4 + 0.2, 0.3, pan=-0.3)
    add(piano(mel[k % 8], 3.0), t, 0.55)
    add(piano(mel[k % 8] - 5, 3.0), t + 1.6, 0.4)
    k += 1; t += 3.2
# финалдағы соңғы аккорд
add(pad([48, 55, 60, 64, 67, 72], 4.0, 0.9), TL["total_clips"], 0.7)
add(piano(72, 4), TL["total_clips"] + 0.4, 0.6); add(piano(76, 4), TL["total_clips"] + 0.4, 0.5)
add(piano(48, 4), TL["total_clips"] + 0.4, 0.6)

# реверб (экспоненциалды шу импульсі)
ir_t = ta(2.2)
for ch in range(2):
    ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 2.6); ir[0] = 0
    L = len(out) + len(ir)
    wet = np.fft.irfft(np.fft.rfft(out[:, ch], L) * np.fft.rfft(ir, L), L)[:len(out)]
    out[:, ch] = out[:, ch] + wet * 0.06

out /= np.max(np.abs(out)) + 1e-9
out *= 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(f"{B}/music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("music", T)
