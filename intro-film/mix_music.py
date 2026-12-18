"""Music bed for v2: ElevenLabs take 3 (assets/m3.mp3), hard-cut to silence for the ISB beat
(54.0-60.5 s) with two lone piano notes, end fade. Output: assets/music.wav"""
import subprocess, numpy as np, wave
SR = 44100
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'assets/m3.mp3', '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, '<i2').reshape(-1, 2).astype(float) / 32768
N = int(79 * SR); x = np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
t = np.arange(N) / SR
g = np.interp(t, [0, 53.98, 54.08, 60.35, 60.6, 77.4, 79], [1, 1, 0, 0, 1, 1, 0])
x *= g[:, None]
def piano(f, n):
    tt = np.arange(int(n * SR)) / SR
    return sum(np.sin(2 * np.pi * f * h * tt * (1 + .0004 * h)) / h ** 1.6 for h in range(1, 6)) * np.exp(-tt * 1.3)
for s, f in [(54.7, 440.0), (57.9, 329.63)]:
    p = piano(f, 2.8) * 0.12; i = int(s * SR); x[i:i + len(p)] += p[:, None]
x = x / np.abs(x).max() * 0.95
with wave.open('assets/music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
print('music.wav ok')
