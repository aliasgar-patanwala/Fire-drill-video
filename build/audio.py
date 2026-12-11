"""Synthesises the music bed + all sound effects from build/timeline.json -> build/audio.wav"""
import json, numpy as np, wave
from scipy import signal

SR = 44100
D = json.load(open('build/timeline.json'))
TOTAL = D['total'] + 1.0
N = int(TOTAL * SR)
rng = np.random.default_rng(3)
BPM = 120; BEAT = 60 / BPM; S16 = BEAT / 4

music = np.zeros((2, N)); sfx = np.zeros((2, N)); duck = np.ones(N)

def mode_at(t):
    for s in D['scenes']:
        if s['start'] <= t < s['start'] + s['dur']:
            return {'light': 'groove'}.get(s['music'], s['music'])
    return 'none'

def add(buf, x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= buf.shape[1] or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[: buf.shape[1] - i]
    l = gain * np.sqrt(0.5 * (1 - pan)); r = gain * np.sqrt(0.5 * (1 + pan))
    buf[0, i:i + len(x)] += x * l; buf[1, i:i + len(x)] += x * r

def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def saw(f, d, ph=0.0):
    t = tt(d); return 2 * ((f * t + ph) % 1) - 1
def fade(x, a=0.003, r=0.01):
    n = len(x); e = np.ones(n); na = min(n, int(a * SR)); nr = min(n, int(r * SR))
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return x * e

# ---------------- instruments ----------------
def kick(d=0.45, f0=150, f1=44, hard=1.0):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * 32); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 6.5) + hard * 0.25 * np.exp(-t * 300) * rng.standard_normal(len(t))
    return np.tanh(1.6 * x)
def snare(d=0.25):
    t = tt(d); n = bp(noise(d), 1200, 7000) * np.exp(-t * 17); s = np.sin(2 * np.pi * 185 * t) * np.exp(-t * 28)
    return 0.8 * n + 0.6 * s
def clap(d=0.3):
    t = tt(d); env = np.zeros_like(t)
    for o in (0, 0.011, 0.023): env += (t >= o) * np.exp(-np.clip(t - o, 0, None) * (90 if o < .02 else 14))
    return bp(noise(d), 900, 5000) * env
def hat(d=0.06, open_=False):
    t = tt(d); return hp(noise(d), 7000) * np.exp(-t * (14 if open_ else 70))
def bass(f, d):
    t = tt(d); x = saw(f, d) + 0.6 * np.sin(2 * np.pi * f / 2 * t)
    x = lp(x, 260 + 500 * 0.5) * np.exp(-t * 3.0)
    return fade(np.tanh(1.3 * x), 0.004, 0.03)
def pad(freqs, d):
    t = tt(d); x = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0, 0.11):
            x += saw(f * 2 ** (det / 12), d, rng.random())
    x = lp(x / (3 * len(freqs)), 1300, 2)
    env = np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.4)
    return x * env
def pluck(f, d=0.22):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7))
    return fade(lp(x, 3000) * np.exp(-t * 16), 0.002, 0.02)

ROOT = [110.0, 87.31, 130.81, 98.0]                       # Am F C G
CH = [[220, 261.63, 329.63], [174.61, 220, 261.63], [196, 261.63, 329.63], [196, 246.94, 293.66]]
ARP = [[440, 523.25, 659.25, 880], [349.23, 440, 523.25, 698.46], [392, 523.25, 659.25, 783.99], [392, 493.88, 587.33, 783.99]]

LEVEL = {'none': 0, 'calm': .5, 'tension': .7, 'light': .75, 'groove': .9, 'build': .9, 'drop': 1, 'outro': .6}
nbars = int(TOTAL / (4 * BEAT)) + 1
kicks = []
for bar in range(nbars):
    tb = bar * 4 * BEAT; ci = bar % 4
    for b in range(4):
        tbeat = tb + b * BEAT; m = mode_at(tbeat + 0.01)
        if m == 'none': continue
        # pad (per beat so modes can cut in)
        pv = {'calm': .35, 'tension': .22, 'light': .22, 'groove': .2, 'build': .18, 'drop': .22, 'outro': .35}[m]
        add(music, pad(CH[ci], BEAT + 0.05), tbeat, pv, 0)
        if m == 'tension':
            add(music, lp(noise(BEAT), 120) * 0.6 + np.sin(2 * np.pi * 55 * tt(BEAT)) * 0.5, tbeat, 0.35)
            if b in (0, 2):
                add(music, kick(0.35, 90, 40, 0), tbeat, 0.7); add(music, kick(0.35, 90, 40, 0), tbeat + 0.22, 0.45); kicks.append(tbeat)
            add(music, hat(0.03), tbeat + BEAT / 2, 0.15, 0.3)
        if m in ('light', 'groove', 'drop', 'build'):
            four = m in ('groove', 'drop', 'build')
            if four or b in (0, 2):
                add(music, kick(hard=1 if m != 'light' else .5), tbeat, 0.85 if m != 'light' else .7); kicks.append(tbeat)
            if b in (1, 3) and m != 'build':
                add(music, clap(), tbeat, 0.45 if m != 'light' else .3, 0.05)
            for s in range(4):
                th = tbeat + s * S16
                if s == 2: add(music, hat(0.12, m == 'drop'), th, 0.28 if m != 'light' else .2, 0.35)
                elif m in ('groove', 'drop'): add(music, hat(), th, 0.10, -0.3)
            # bass 8ths
            for s in (0, 2):
                f = ROOT[ci] * (2 if (b * 2 + s // 2) % 4 == 3 else 1)
                add(music, bass(f, BEAT / 2), tbeat + s * S16, 0.5 if m != 'light' else .38)
            if m in ('groove', 'drop', 'light'):
                for s in range(4):
                    k = (b * 4 + s) % 4
                    add(music, pluck(ARP[ci][[0, 2, 1, 3][k]]), tbeat + s * S16, (0.16 if m == 'drop' else .11), 0.4 if s % 2 else -0.4)
            if m == 'build':
                for s in range(4):
                    add(music, snare(0.12), tbeat + s * S16, 0.12 + 0.1 * b / 3)
        if m in ('calm', 'outro'):
            for s in (0, 3):
                add(music, pluck(ARP[ci][(b + s) % 4] / 2, 0.5), tbeat + s * S16, .09, 0.3)

# sidechain duck
for k in kicks:
    i = int(k * SR); n = int(0.3 * SR); seg = 1 - 0.55 * np.exp(-np.arange(n) / SR * 12)
    j = min(N, i + n); duck[i:j] = np.minimum(duck[i:j], seg[: j - i])
# crash on section starts with drop
for s in D['scenes']:
    if s['music'] == 'drop':
        t = tt(1.6); add(music, hp(noise(1.6), 4000) * np.exp(-t * 2.5), s['start'], 0.25)

# ---------------- sfx ----------------
def whoosh(d=0.6, f0=300, f1=3000):
    x = noise(d); t = tt(d); out = np.zeros_like(x); seg = 512
    for i in range(0, len(x), seg):
        p = i / len(x); fc = f0 * (f1 / f0) ** p
        out[i:i + seg] = bp(x[max(0, i - 2048):i + seg], fc * .7, min(fc * 1.4, 20000))[-len(x[i:i + seg]):]
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return out * env
def tone(f, d, dec):
    t = tt(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * dec)
def alarm():
    d = 2.4; t = tt(d); per = 0.48; ph = (t % per) / per; f = 650 + 800 * ph
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR) * .5
    return fade(lp(x, 3500) * 0.8, 0.01, 0.15)
def bellring():
    d = 2.2; t = tt(d); x = np.zeros_like(t)
    for k in range(int(d * 16)):
        o = k / 16; m = t >= o; tt_ = np.clip(t - o, 0, None)
        x += m * sum(np.sin(2 * np.pi * f * tt_) * a for f, a in ((1120, 1), (2790, .5), (4130, .3))) * np.exp(-tt_ * 30)
    return fade(x * .4, .01, .3)
def boom():
    t = tt(1.4); return np.tanh(2 * (kick(1.4, 120, 38) * np.exp(-t * 1.2) * 1.2)) + lp(noise(1.4), 900) * np.exp(-t * 5) * .5
def stamp():
    t = tt(0.6); return kick(0.6, 160, 50) + lp(noise(0.6), 2500) * np.exp(-t * 18) * 1.2
def glitch():
    out = []
    for i in range(14):
        d = 0.02 + rng.random() * 0.04; f = 200 + rng.random() * 2500
        out.append(np.sign(np.sin(2 * np.pi * f * tt(d))) * .5)
    x = np.concatenate(out); return np.round(x * 4) / 4
def gun():
    t = tt(0.28); return lp(np.sign(np.sin(2 * np.pi * 70 * t)) * (0.5 + .5 * np.sign(np.sin(2 * np.pi * 35 * t))) + noise(.28) * .4, 2500) * .6 * fade(np.ones(len(t)), .002, .05)
def smoke():
    t = tt(2.6); return lp(noise(2.6), 300) * np.sin(np.pi * t / 2.6) * 1.5
def chat():
    d = 0.09 + rng.random() * .06; t = tt(d); f = 260 + rng.random() * 380
    return np.sin(2 * np.pi * f * t * (1 + .3 * t / d)) * np.sin(np.pi * t / d) * .6

SFX = {
 'key': lambda: hp(noise(0.012), 2500) * np.exp(-tt(.012) * 300) * .7,
 'thud': lambda: kick(0.35, 110, 45, .3),
 'pop': lambda: fade(np.sin(2 * np.pi * np.cumsum(700 * np.exp(-tt(.09) * 18) + 250) / SR) * np.exp(-tt(.09) * 30)),
 'alarm': alarm, 'bellring': bellring, 'stamp': stamp, 'boom': boom,
 'swish': lambda: whoosh(0.4, 800, 6000) * 1.4, 'whoosh': lambda: whoosh(0.7, 250, 4000) * 1.6,
 'tick': lambda: tone(2400, .02, 200) * .6 + hp(noise(.02), 3000) * np.exp(-tt(.02) * 300) * .3,
 'hit': lambda: kick(0.3) * .8 + clap() * .5,
 'smoke': smoke, 'glitch': glitch, 'gun': gun, 'chat': chat,
 'ding': lambda: (tone(880, 1.0, 4) + tone(1320, 1.0, 5) * .7) * .5,
 'slap': lambda: lp(noise(0.09), 2600) * np.exp(-tt(.09) * 45) * 1.6 + tone(140, .09, 40) * .6,
 'buzz': lambda: fade(lp(np.sign(np.sin(2 * np.pi * 105 * tt(.4))), 1200) * .5, .005, .05),
 'impact': lambda: kick(0.4, 120, 40) * .9 + np.pad(hp(noise(.08), 3000) * np.exp(-tt(.08) * 50) * .6, (0, int(.4 * SR) - int(.08 * SR))),
 'riser': lambda: whoosh(1.5, 200, 9000) * np.linspace(0, 1, int(1.5 * SR)) ** 2 * 2.2,
 'blip': lambda: fade(tone(500, .05, 50)) * .8, 'blip2': lambda: fade(tone(1250, .05, 50)) * .8,
}
for c in D['cues']:
    x = SFX[c['n']]()
    pan = (rng.random() - .5) * .4 if c['n'] in ('pop', 'chat', 'tick', 'key') else 0
    add(sfx, x, max(0, c['t']), 0.55 * c['v'], pan)

# ---------------- mix ----------------
music *= duck
# simple reverb on both
ir_t = tt(1.1); ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 5.5); ir[0] = 0; ir /= np.sqrt((ir ** 2).sum())
def verb(x, amt):
    return np.stack([x[c] + amt * signal.fftconvolve(lp(x[c], 5000), ir)[:N] for c in range(2)])
music = verb(music, 0.18); sfx = verb(sfx, 0.12)
music = hp(music, 30)
mix = 0.5 * music + 0.9 * sfx
mix = np.tanh(mix * 1.1) * 0.9
# 1.5s fade-out at end
fo = int(1.5 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2').T.copy()
with wave.open('build/audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', TOTAL, 'peak', np.abs(mix).max())
