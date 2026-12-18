"""Temp score for the intro film, synthesized from scratch (no samples, no licences).
Cue times mirror the TIMELINE in index.html. Output: score.wav (44.1 kHz stereo)."""
import numpy as np, wave

SR, DUR = 44100, 79.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def idx(s): return int(s * SR)
def add(sig, start, gain=1.0, pan=0.0):
    i = idx(start); j = min(N, i + len(sig)); s = sig[: j - i] * gain
    L[i:j] += s * np.sqrt(0.5 * (1 - pan)); R[i:j] += s * np.sqrt(0.5 * (1 + pan))
def env_lin(points):  # [(time, level), ...] -> envelope over the whole film
    ts, vs = zip(*points); return np.interp(t, ts, vs)
def lowpass(x, k):    # cheap moving-average low-pass
    c = np.cumsum(np.insert(x, 0, 0)); return (c[k:] - c[:-k]) / k
def hz(midi): return 440 * 2 ** ((midi - 69) / 12)

# ---- chords (A minor: Am F C G, 4 s each) ----
CH = [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [48, 55, 60, 64, 67], [43, 50, 55, 59, 62]]
def chord_at(s): return CH[int(s // 4) % 4]

# ---- pad: soft saw (6 harmonics), detuned, chord changes every 4 s ----
def pad_voice(f, n, det):
    x = np.zeros(n); tt = np.arange(n) / SR
    for h in range(1, 7):
        x += np.sin(2 * np.pi * f * h * tt * det + h) / h ** 1.3
    return x
pad = np.zeros(N)
for k in range(int(DUR // 4) + 1):
    s = k * 4.0; n = idx(4.6) if s + 4.6 < DUR else N - idx(s)
    if n <= 0: continue
    seg = sum(pad_voice(hz(m), n, 1 + 0.0015 * ((i % 3) - 1)) for i, m in enumerate(chord_at(s)))
    a = np.minimum(1, np.arange(n) / idx(0.6)) * np.minimum(1, (n - np.arange(n)) / idx(0.6))
    i = idx(s); j = min(N, i + n); pad[i:j] += (seg * a)[: j - i]
pad *= env_lin([(0, 0), (1.2, .35), (7.3, .5), (7.9, .2), (8.0, .35), (15.5, .45), (16, .7), (45.6, .75),
                (46, 1.8), (53.9, 2.0), (54.0, 0), (60.3, 0), (60.4, .8), (70.2, .85), (71, .6), (79, 0)])
L += pad * 0.045; R += np.roll(pad, 220) * 0.045

# ---- drone for the cold open ----
drone = (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.4 * t)) * env_lin([(0, 0), (1.2, .5), (7.3, .7), (8.0, 0), (79, 0)])
L += drone * .12; R += drone * .12

# ---- percussion ----
def kick(n=0.45):
    tt = np.arange(idx(n)) / SR; f = 45 + 80 * np.exp(-tt * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
def boom(n=3.0):
    tt = np.arange(idx(n)) / SR; f = 32 + 60 * np.exp(-tt * 6)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.6)
    air = lowpass(rng.standard_normal(len(tt) + 59), 60) * np.exp(-tt * 3)
    return body + air * .8
def hat():
    tt = np.arange(idx(0.08)) / SR; return np.diff(rng.standard_normal(len(tt) + 1)) * np.exp(-tt * 70)
def snap():
    tt = np.arange(idx(0.35)) / SR
    return (np.diff(rng.standard_normal(len(tt) + 1)) * .6 + np.sin(2 * np.pi * 190 * tt)) * np.exp(-tt * 18)
def heartbeat(s):
    add(kick(.3), s, .35); add(kick(.3), s + .22, .22)

for s in np.arange(1.2, 7.2, 1.2): heartbeat(s)
DRIVE = [(16.0, 40.0), (41.4, 54.0), (60.4, 70.2)]
for a, b in DRIVE:
    for s in np.arange(a, b, 0.5): add(kick(), s, .55)
    for s in np.arange(a + .25, b, 0.5): add(hat(), s, .10, pan=.3)
for s in [1.2, 8.4, 12.0, 16.0, 24.0, 31.4, 38.2, 46.0, 50.4, 60.4, 75.0]:
    add(boom(), s, .9)
for s in [17.7, 25.8, 32.9, 39.6]:  # the strike-throughs
    add(snap(), s, .45)

# ---- bass: chord root on 8ths during the drive ----
for a, b in DRIVE:
    for s in np.arange(a, b, 0.25):
        n = idx(.22); tt = np.arange(n) / SR; f = hz(chord_at(s)[0] - 12)
        add((np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 9), s, .22)

# ---- plucks: arpeggio for the origin and the present ----
def pluck(m, n=0.6):
    tt = np.arange(idx(n)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * tt) + .35 * np.sin(4 * np.pi * f * tt) + .1 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * 6)
for a, b, g in [(8.0, 16.0, .09), (16.0, 45.6, .05), (60.4, 70.2, .07)]:
    for k, s in enumerate(np.arange(a, b, 0.25)):
        ch = chord_at(s)[1:]; add(pluck(ch[k % 4] + 12), s, g, pan=(-.4 if k % 2 else .4))

# ---- the silence: two lone piano notes ----
def piano(m, n=3.0):
    tt = np.arange(idx(n)) / SR; f = hz(m)
    return sum(np.sin(2 * np.pi * f * h * tt * (1 + .0004 * h)) / h ** 1.6 for h in range(1, 6)) * np.exp(-tt * 1.3)
add(piano(69), 54.7, .6); add(piano(64), 57.9, .6)

# ---- risers into the big moments ----
for s, d in [(14.6, 1.4), (44.6, 1.4), (52.4, 1.6), (58.9, 1.5)]:
    n = idx(d); r = lowpass(rng.standard_normal(n + 19), 20) * np.linspace(0, 1, n) ** 2.2
    add(r, s, .35)

# ---- end: resolve on A minor add9 ----
end = sum(pad_voice(hz(m), N - idx(70.2), 1.0) for m in [45, 57, 60, 64, 71]) * np.exp(-np.arange(N - idx(70.2)) / SR * 0.35)
add(end * .05, 70.2)

# ---- reverb (FFT convolution with a decaying-noise impulse) ----
ir_n = idx(2.4); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 2.8); ir /= np.abs(ir).sum() / 18
def verb(x):
    m = 1 << int(np.ceil(np.log2(len(x) + ir_n)))
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]
Lw, Rw = verb(L), verb(np.roll(R, 300))
L, R = L * .8 + Lw * .35, R * .8 + Rw * .35

# hard gate for the silence beat, then fade the tail
gate = env_lin([(0, 1), (53.98, 1), (54.02, .06), (60.36, .06), (60.4, 1), (77.5, 1), (79, 0)])
L *= gate; R *= gate
peak = max(np.abs(L).max(), np.abs(R).max()); L, R = L / peak * .89, R / peak * .89
pcm = (np.stack([L, R], 1) * 32767).astype('<i2')
with wave.open('score.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('score.wav written', DUR, 's')
