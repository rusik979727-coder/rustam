# Generates a calm, royalty-free background track (procedural synth) -> audio/music.wav
import numpy as np, wave, sys
SR = 48000; DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 35.0
BPM = 96; beat = 60 / BPM; N = int(SR * DUR); t = np.arange(N) / SR
L = np.zeros(N); R = np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# Am - F - C - G, one chord per bar (4 beats)
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
bar = 4 * beat
def add(sig, start, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[:j - i]; L[i:j] += s * (1 - pan) ; R[i:j] += s * (1 + pan)
nbars = int(DUR / bar) + 1
for b in range(nbars):
    ch = chords[b % 4]; st = b * bar
    # pad: detuned soft saws via few harmonics, slow attack/release
    n = int((bar + 0.6) * SR); tt = np.arange(n) / SR
    env = np.minimum(1, tt / 0.8) * np.minimum(1, (bar + 0.6 - tt) / 0.9)
    pad = np.zeros(n)
    for m in ch:
        for det in (-0.08, 0.08):
            f = hz(m + 12) * (1 + det / 100 * 12)
            for k, a in ((1, 1), (2, .35), (3, .15)):
                pad += a * np.sin(2 * np.pi * f * k * tt + det)
    add(pad * env * 0.018, st)
    # sub bass root
    f = hz(ch[0] - 12); bb = np.sin(2 * np.pi * f * tt) * env
    add(bb * 0.07, st)
    # arpeggio plucks (8th notes)
    arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24, ch[2] + 12, ch[1] + 12, ch[0] + 24, ch[2] + 12]
    for k, m in enumerate(arp):
        n2 = int(0.9 * SR); t2 = np.arange(n2) / SR
        f = hz(m); e = np.exp(-t2 * 5.5) * np.minimum(1, t2 / 0.004)
        pl = (np.sin(2 * np.pi * f * t2) + .3 * np.sin(4 * np.pi * f * t2) + .1 * np.sin(6 * np.pi * f * t2)) * e
        add(pl * 0.045, st + k * beat / 2, pan=0.35 if k % 2 else -0.35)
    # soft kick + shaker from bar 2
    if b >= 1:
        for k in range(4):
            n3 = int(0.25 * SR); t3 = np.arange(n3) / SR
            kick = np.sin(2 * np.pi * (50 + 70 * np.exp(-t3 * 30)) * t3) * np.exp(-t3 * 14)
            if k in (0, 2): add(kick * 0.12, st + k * beat)
            sh = np.random.default_rng(b * 4 + k).standard_normal(int(0.06 * SR)) * np.exp(-np.arange(int(0.06 * SR)) / SR * 70)
            add(np.diff(sh, prepend=0) * 0.012, st + k * beat + beat / 2, pan=0.2)
# simple reverb-ish echo
d = int(beat * 0.75 * SR)
for X in (L, R):
    X[d:] += 0.25 * X[:-d].copy()
fade = np.minimum(1, t / 1.5) * np.minimum(1, (DUR - t) / 2.5)
L *= fade; R *= fade
m = max(np.abs(L).max(), np.abs(R).max()); L /= m * 1.12; R /= m * 1.12
out = (np.stack([L, R], 1) * 32767).astype(np.int16)
w = wave.open('audio/music.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', DUR)
