#!/usr/bin/env python3
"""The sound of "Breath of the Sands": the song cut to two minutes, David's voice, the creek, and the mix.

    python3 creek/sound.py <song.mp3> <out folder>

writes   sound.wav    48 kHz stereo, exactly 123.1 s
         voice.json   when every phrase (and each of the six nouns) starts and ends, in film seconds
         sound.png    waveform, voice and hits, to look at
         creek_*.wav  the nature beds, kept so that the next run is quick (delete them to make them afresh)

Needs numpy, scipy, Pillow, ffmpeg, and node with Playwright (for the nature sounds of the game; if that fails the beds
are made from filtered noise). The game "What the Water Brings" is looked for beside this repo, or at WATER=<folder>.
Everything you may want to change is in the tables at the top.
"""
import hashlib, json, os, re, subprocess, sys, tempfile
import numpy as np
import scipy.io.wavfile as wavfile
import scipy.signal as sg

SR = 48000
TOTAL = 123.1
HERE = os.path.dirname(os.path.abspath(__file__))
WATER = os.environ.get('WATER') or os.path.join(HERE, '..', '..', 'what-the-water-brings')

# ------------------------------------------------------------------------------------------------ the tables

# THE SONG. Three pieces. `out`, `into`: the two bar lines that are laid on top of each other. `nudge`: seconds added to
# `into` so that the drums of both sides fall together (measured by cross-correlation of the onsets, see seams()).
# low/high: the bass (under 170 Hz) and the rest cross over at different moments: (middle, length), seconds from the bar line.
#  Join 1: both sides play the same phrase, but over another bass note, and nothing covers a change of note at the bar line
#          itself. So the bass changes one bar earlier, hidden under the drum that starts the new note anyway (52.08).
#  Join 2: a deep drum falls on the bar line, and the flute holds the same note on both sides.
JOINS = [dict(out=54.0832, into=70.0817, nudge=.0020, low=(-2.045, .07), high=(-.60, .40)),
         dict(out=80.0779, into=199.8149, nudge=.0030, low=(-.035, .07), high=(-.05, .30))]
# hits of the song worth cutting on, in song seconds (from the listener), and what the brief calls them
HITS = [(4.859, 4.86), (12.082, 12.08), (16.293, 16.29), (20.084, 20.08), (28.086, 28.09), (36.098, 36.10), (43.541, 43.54),
        (48.091, 48.09), (50.595, 50.59), (76.835, 60.8), (199.826, 64.1), (203.787, 68.1), (206.271, 70.5), (211.719, 76.0),
        (214.203, 78.5), (232.332, 96.6), (237.869, 102.1), (254.372, 118.6)]

# THE VOICE. Pieces of David's recordings: (from, to) in the file, and where `from` lands in the film. A phrase of more than one
# piece has its pause stretched. The cuts sit in his pauses; phrase() checks that.
VOICE = [
    dict(id='creek-was-up', file='poem-opening', text="The creek was up all week. This morning it’s down,", parts=[(3.97, 8.16, 8.37)]),
    dict(id='sentence', file='poem-opening', text="and all along the bank it has left a sentence in a language made of nouns:", parts=[(8.24, 13.25, 13.54)]),
    # the nouns: `word` is where the WORD begins, the cut itself is a little earlier. near: dB by hand, for the three softest words
    dict(id='glass', file='poem-opening', text="glass,", parts=[(13.74, 14.47)], word=20.16),
    dict(id='key', file='poem-opening', text="key,", parts=[(14.70, 15.24)], word=21.16, near=1.2),
    dict(id='feather', file='poem-opening', text="feather,", parts=[(15.57, 16.22)], word=22.16, near=1.2),
    dict(id='bone', file='poem-opening', text="bone,", parts=[(16.58, 17.16)], word=23.16, near=1.2),
    dict(id='domino', file='poem-opening', text="a domino,", parts=[(17.46, 18.28)], word=24.16),
    dict(id='hand', file='poem-opening', text="a doll’s hand.", parts=[(18.54, 19.74)], word=25.30),
    dict(id='wrack-line', file='poem-opening', text="So someone has to walk the wrack line in a paper crown, and pick the nouns up one by one,", parts=[(29.79, 35.75, 28.86)]),
    dict(id='same-rivers', file='ponder-line-01', text="You cannot step twice into the same rivers;", parts=[(0.05, 3.02, 38.65)]),
    dict(id='fresh-waters', file='ponder-line-01', text="for fresh waters are ever flowing in upon you.", parts=[(3.30, 6.62, 41.90)]),
    dict(id='river-of-time', file='ponder-line-02', text="Time is like a river made up of the events which happen,", parts=[(0.03, 3.74, 56.63)]),
    dict(id='violent-stream', file='ponder-line-02', text="and a violent stream.", parts=[(4.15, 5.92, 61.42)]),
    dict(id='heaven', file='ponder-line-03', text="Heaven is under our feet as well as over our heads.", parts=[(0.02, 3.88, 91.02)]),
    dict(id='trains', file='poem-solid-dodeca', text="The trains gave up this line a long time ago.", parts=[(3.29, 6.24, 97.56)]),
    dict(id='trestle', file='poem-solid-dodeca', text="The trestle carries stars instead.", parts=[(6.60, 9.00, 100.87)]),
    dict(id='not-the-why', file='poem-opening', text="Not the why.", parts=[(45.66, 46.90, 108.96)]),
    dict(id='nobody', file='poem-opening', text="Nobody gets the why.", parts=[(46.98, 48.50, 110.42)]),
    dict(id='the-what', file='poem-opening', text="But the what, kept well and kept in order,", parts=[(48.78, 49.78, 112.36), (49.88, 51.72, 113.51)]),
    dict(id='sound-like-it', file='poem-opening', text="begins to sound like it.", parts=[(51.90, 53.50, 115.61)]),
]
VOICE_LUFS = -17.0      # how loud he is, before the whole film is set to its final loudness (the song: SONG_LUFS)
SONG_LUFS = -17.0
ROOM, PLATE = .10, .085  # how much small room and long plate he gets
# how the song makes room for him. Each phrase is weighed against the music it falls on (300 Hz–4 kHz, where words live). To stand CLEAR dB
# over it, the song first steps back by STEP dB (least, most) in that band, the bass by a fifth of that, the top by half;
# a long flute note standing right in his voice bows by up to BOW dB more; and if that is not enough he comes RIDE dB nearer.
CLEAR, STEP, RIDE, BOW = 8.5, (4.0, 6.5), (-1.0, 2.2), 4.0
SHARE = [(0, 300, .2), (300, 4000, 1.0), (4000, 24000, .5)]

# THE CREEK. Made by the game's own nature engine. beds: how strong over time [[film second, level], …]; calls: [name, film second,
# metres away, left/right −1…1, how strong]. lufs: how loud the loudest three seconds of the whole piece are laid under the film.
CREEK = [
    dict(name='dawn', a=0, b=39.5, seed=11, lufs=-41, fade=(2.5, 3),
         beds=dict(creek=[[0, .75], [7, .55], [13, .7], [19, .6], [22, .22], [36, .22], [39.5, .1]], wind=[[0, .16], [20, .2], [30, .34], [39, .2]]),
         params=dict(creek=dict(flow=.28), wind=dict(strength=.25)),
         calls=[['dove', 1.2, 80, -.5, .9], ['cardinal', 4.6, 48, .6, .8], ['chickadee', 7.0, 45, -.7, .6], ['wren', 12.7, 42, .35, .5], ['cardinal', 18.2, 60, -.55, .6],
                ['dove', 33.2, 90, .5, .7]]),
    dict(name='water', a=36, b=59, seed=23, lufs=-36, fade=(2.2, 3.5),
         beds=dict(creek=[[36, .3], [38, .8], [43.2, .8], [44, 1.15], [47.6, 1.15], [48.6, .5], [52.2, .5], [53, 1], [57, .7], [59, .4]], wind=[[36, .15], [59, .25]]),
         params=dict(creek=dict(flow=.36), wind=dict(strength=.2)),
         calls=[['heron', 50.75, 34, .3, .55], ['leopard', 46.3, 14, -.6, .45], ['cardinal', 47.4, 70, .7, .4]]),
    dict(name='storm', a=54, b=91, seed=37, lufs=-33.5, fade=(3, 4),
         beds=dict(wind=[[54, .1], [57, .4], [60.5, 1], [64, 1.1], [80, 1], [86, .5], [91, .1]], rain=[[54, 0], [61, 0], [64, .6], [68, .8], [80, .75], [85, .35], [88.5, 0]],
                   creek=[[54, 0], [63, .1], [65, .8], [82, .75], [88, .25], [91, .1]], falls=[[54, 0], [64, .2], [68, .5], [80, .5], [87, 0]]),
         params=dict(creek=dict(flow=.9), wind=dict(strength=.95), rain=dict(intensity=.7)), calls=[]),
    # four thunders, far off, each starting under a deep drum of the song (60.8, 64.1, 76.0, 83.9)
    dict(name='thunder', a=58, b=94, seed=41, lufs=-27, fade=(.1, 3), beds={}, params={},
         calls=[['thunder', 60.86, 3.2, -.4, .55], ['thunder', 64.12, 1.7, .2, 1], ['thunder', 76.02, 2.2, .5, .8], ['thunder', 83.95, 4, -.3, .55]]),
    dict(name='night', a=86, b=111, seed=53, lufs=-42.5, fade=(3.5, 3.5),
         beds=dict(crickets=[[86, .8], [98, .8], [111, .5]], wind=[[86, .15], [111, .12]], creek=[[86, .15], [96, .3], [111, .35]]),
         params=dict(crickets=dict(density=.55), wind=dict(strength=.1), creek=dict(flow=.25)),
         calls=[['treefrog', 89.6, 45, -.6, .5], ['bullfrog', 95.4, 55, .5, .7], ['cricketfrog', 104.0, 30, -.5, .4], ['treefrog', 107.0, 50, .6, .4]]),
    dict(name='owl', a=87, b=111, seed=59, lufs=-37, fade=(.1, 2), beds={}, params={}, calls=[['owl', 87.9, 75, .55, .6], ['owl', 104.5, 55, -.45, 1]]),
    dict(name='morning', a=106, b=121, seed=67, lufs=-42.5, fade=(3, 2.6),
         beds=dict(creek=[[106, .3], [110, .6], [118, .6], [121, .4]], wind=[[106, .1], [121, .15]]), params=dict(creek=dict(flow=.28), wind=dict(strength=.2)),
         calls=[['cardinal', 108.1, 55, -.6, .7], ['wren', 112.0, 60, .65, .4], ['teal', 113.35, 45, .4, .6], ['teal', 115.2, 60, -.5, .4], ['dove', 116.6, 90, .3, .5]]),
]
WINGS = dict(t=(111.8, 116.4), over=114.0, lufs=-45)    # the teal coming over: soft quick wing beats, right to left

LOUD, PEAK = -15.0, -1.3        # the finished film: loudness (LUFS) and highest true peak allowed (dB)


# ------------------------------------------------------------------------------------------------ small tools
def dB(x): return 20 * np.log10(np.maximum(np.abs(x), 1e-9))
def amp(d): return 10 ** (np.asarray(d) / 20)
def rms(x): return float(np.sqrt(np.mean(np.square(x)) + 1e-20))
def ease(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def say(*a): print(*a, flush=True)


def load(path, ch):
    """any sound file as float samples, 48 kHz, (n, ch)"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-map', '0:a:0', '-ar', str(SR), '-ac', str(ch), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(float)


def filt(x, kind, f, order=2, zero=False):
    s = sg.butter(order, f, kind, fs=SR, output='sos')
    return sg.sosfiltfilt(s, x, axis=0) if zero else sg.sosfilt(s, x, axis=0)


def bell(x, f, gain, q=.8, shelf=False):
    """one knob of an equaliser: a bell round f, or a high shelf above it"""
    A, w = 10 ** (gain / 40), 2 * np.pi * f / SR
    c, al = np.cos(w), np.sin(w) / (2 * q)
    if shelf:
        r = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) + (A - 1) * c + r), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - r)]
        a = [(A + 1) - (A - 1) * c + r, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - r]
    else:
        b, a = [1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A]
    return sg.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)


def kweight(x):
    """the ear's weighting used for loudness (ITU BS.1770, 48 kHz)"""
    x = sg.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    return sg.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], x, axis=0)


def loudness(x, win=.4, hop=.1, top=False):
    """integrated loudness with the two gates (LUFS); top=True gives the loudest window instead"""
    x = x if x.ndim == 2 else np.stack([x, x], 1)
    p = np.cumsum(np.vstack([np.zeros(2), kweight(x) ** 2]), 0)
    n, h = int(win * SR), int(hop * SR)
    i = np.arange(0, max(1, len(x) - n), h)
    e = ((p[np.minimum(i + n, len(x))] - p[i]) / n).sum(1) + 1e-20
    L = -.691 + 10 * np.log10(e)
    if top: return float(L.max())
    e = e[L > -70]; L = L[L > -70]
    g = L > -.691 + 10 * np.log10(e.mean()) - 10
    return float(-.691 + 10 * np.log10(e[g].mean()))


def smooth(g, down, up):
    """follow a level: `down` seconds to fall, `up` seconds to rise (one-pole each way), at a 1 kHz control rate"""
    kd, ku = np.exp(-1 / (down * 1000)), np.exp(-1 / (up * 1000)); y = np.empty_like(g); s = g[0]
    for i, v in enumerate(g):
        k = kd if v < s else ku; s = v + (s - v) * k; y[i] = s
    return y


def compress(x, thr, ratio, attack, release, knee=6, key=None):
    """a gentle compressor; key: listen to this instead of x (for taming only the s sounds)"""
    k = x if key is None else key
    h = SR // 1000; n = len(x) // h + 1
    lv = np.sqrt(np.pad(k ** 2, (0, n * h - len(k))).reshape(n, h).mean(1) + 1e-12)
    over = dB(lv) - thr
    red = np.where(over > knee / 2, over, np.where(over < -knee / 2, 0, (over + knee / 2) ** 2 / (2 * knee))) * (1 / ratio - 1)
    g = smooth(red, attack, release)
    return x * amp(np.interp(np.arange(len(x)) / h, np.arange(n) + .5, g)), float(-g.min())


# ------------------------------------------------------------------------------------------------ 1. the song
def onsets(m, lo, hi):
    e = np.abs(sg.hilbert(filt(m, 'band', [lo, hi], 2, True)))
    e = filt(e, 'low', 60, 2, True)
    return np.gradient(np.log(np.maximum(e, 1e-4))).clip(0)


def seams(x):
    """how far the new side must be moved for its drums to fall on those of the old side (a check of `nudge` above)"""
    m = x.mean(1)
    for q, J in enumerate(JOINS):
        out = []
        for name, lo, hi in (('drums 90-250 Hz', 90, 250), ('250-2000 Hz', 250, 2000), ('ticks 2-12 kHz', 2000, 12000)):
            n, L = 4 * SR, int(.045 * SR); a, b = int(J['out'] * SR), int(J['into'] * SR); pad = SR
            A = onsets(m[a - n - pad:a + n + pad], lo, hi)[pad:-pad]; Bw = onsets(m[b - n - pad:b + n + pad], lo, hi)
            c = [(float((A * Bw[pad + d:pad + d + 2 * n]).sum() / np.sqrt((A ** 2).sum() * (Bw[pad + d:pad + d + 2 * n] ** 2).sum())), d / SR * 1000) for d in range(-L, L + 1, 12)]
            r, d = max(c); out.append('%s %+.1f ms (match %.2f)' % (name, d, r))
        say('  join %d: best fit' % (q + 1), '; '.join(out), '-> used %+.1f ms' % (J['nudge'] * 1000))


def edit(x):
    """the three pieces as one, and a function from song seconds to film seconds"""
    low = filt(x, 'low', 170, 4, True); high = x - low
    n = int(round(TOTAL * SR)); offs = [0]                                 # where each piece is read from, relative to the film
    for J in JOINS: offs.append(offs[-1] + int(round((J['into'] + J['nudge'] - J['out']) * SR)))
    bars = [int(round(J['out'] * SR)) - offs[k] for k, J in enumerate(JOINS)]          # the bar lines, in film samples
    res = np.zeros((n, 2)); t = np.arange(n)
    for band, key in ((low, 'low'), (high, 'high')):
        def piece(k):
            y = np.zeros((n, 2)); m = min(n, len(band) - offs[k]); y[:m] = band[offs[k]:offs[k] + m]; return y
        y = piece(0)
        for k, J in enumerate(JOINS):
            z = piece(k + 1); c, L = J[key]
            u = np.clip(((t - bars[k]) / SR - c) / L + .5, 0, 1); f = (u > 0) & (u < 1)
            r = np.clip((y[f] * z[f]).sum() / np.sqrt((y[f] ** 2).sum() * (z[f] ** 2).sum() + 1e-20), -.6, 1)
            a, b = np.cos(u * np.pi / 2), np.sin(u * np.pi / 2)     # equal power, corrected for how alike the two sides are
            g = 1 / np.sqrt(1 + 2 * a * b * r)
            y = (y * (a * g)[:, None] + z * (b * g)[:, None])
        res += y
    def film_time(s):
        k = 0 if s < 60 else 1 if s < 100 else 2
        return s - offs[k] / SR
    return res, [b / SR for b in bars], film_time


def flux(x):
    """how much the sound changes from moment to moment, over 39 bands: the measure of whether a join can be heard"""
    f, t, S = sg.stft(x.mean(1), SR, nperseg=2048, noverlap=2048 - 480, padded=False, boundary=None)
    e = np.geomspace(30, 14000, 40); P = np.abs(S) ** 2
    M = np.array([P[(f >= a) & (f < b)].sum(0) if ((f >= a) & (f < b)).any() else P[np.argmin(np.abs(f - a))] for a, b in zip(e[:-1], e[1:])])
    D = np.diff(10 * np.log10(M + 1e-9), axis=1)
    return t[1:], np.clip(D, 0, None).mean(0), np.clip(-D, 0, None).mean(0)


def prove(song, cut, bars):
    """numbers: the joins against every ordinary half second of the untouched song"""
    t, u, d = flux(song); tc, uc, dc = flux(cut)
    grid = np.arange(8, 250, .5)
    U = np.array([u[(t > g - .1) & (t < g + .4)].max() for g in grid]); D = np.array([d[(t > g - .1) & (t < g + .4)].max() for g in grid])
    def step(x, at): a = x[int((at - 2) * SR):int(at * SR)]; b = x[int(at * SR):int((at + 2) * SR)]; return dB(rms(b)) - dB(rms(a))
    ST = np.abs([step(song, g) for g in np.arange(10, 250, 2)])
    for k, b in enumerate(bars):
        J = JOINS[k]
        for what, c in (('bass', JOINS[k]['low'][0]), ('the rest', JOINS[k]['high'][0])):
            z = (tc > b + c - .3) & (tc < b + c + .3); a, q = uc[z].max(), dc[z].max()
            say('  join %d, %s at %.2f: level step %+.1f dB (the untouched song there: %+.1f before the cut, %+.1f after it; ordinary bars up to %.1f); change up %.1f (louder than %d%% of ordinary beats), down %.1f (%d%%)' % (
                k + 1, what, b + c, step(cut, b + c), step(song, J['out'] + c), step(song, J['into'] + c), np.percentile(ST, 95), a, (U < a).mean() * 100, q, (D < q).mean() * 100))


# ------------------------------------------------------------------------------------------------ 2. the voice
def bounds(x, a, b):
    """where speech really starts and ends inside a cut: 5 ms steps, 14 dB above the pause it stands in"""
    y = filt(x, 'high', 90); h = SR // 200
    e = np.array([dB(rms(y[i:i + h])) for i in range(int(a * SR), min(int(b * SR), len(y)) - h, h)])
    on = e > -52
    run = [i for i in range(len(on) - 3) if on[i:i + 4].all()]
    return a + run[0] / 200, a + (run[-1] + 4) / 200, e


def phrase(v, x):
    """cut one phrase, check its edges, and give back the pieces, each with its place in the film"""
    out = []
    for i, p in enumerate(v['parts']):
        s, e, lv = bounds(x, p[0], p[1])
        at = p[2] if len(p) > 2 else v['word'] - (s - p[0])
        edge = max(lv[:3].max(), lv[-3:].max())
        if edge > -45: say('  ! %s: a cut is not in a pause (%.0f dB)' % (v['id'], edge))
        y = x[int(p[0] * SR):int(p[1] * SR)].copy()
        a, b = int(.012 * SR), int(.025 * SR)
        y[:a] *= ease(np.arange(a) / a); y[-b:] *= ease(np.arange(b, 0, -1) / b)
        out.append(dict(y=y, at=at, s=at + s - p[0], e=at + e - p[0], edge=edge, src=(p[0], p[1])))
    return out


def impulse(sec, rt, low, high, pre, seed, early=()):
    """a room made from noise that dies away, darker as it goes; different left and right"""
    rng = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR; h = np.zeros((n, 2))
    for ch in range(2):
        z = rng.standard_normal(n)
        a = filt(z, 'low', high) * 10 ** (-3 * t / rt); b = filt(z, 'low', high * .4) * 10 ** (-3 * t / (rt * 1.35))
        w = np.clip(t / (sec * .5), 0, 1); y = filt(a * (1 - w) + b * w, 'high', low) * ease(t / .012)
        for q, (d, g) in enumerate(early): k = int((d + .0013 * ch * (1 + q % 3)) * SR); y[k:k + 60] += g * np.hanning(60) * (1 if (q + ch) % 2 else -1)
        h[:, ch] = np.concatenate([np.zeros(int(pre * SR)), y])[:n]
    return h / np.sqrt((h ** 2).sum(0).mean())


def voice():
    n = int(round(TOTAL * SR)); dry = np.zeros(n); active = np.zeros(n, bool); info = []; cache = {}
    for v in VOICE:
        if v['file'] not in cache: cache[v['file']] = load(os.path.join(WATER, 'voice', v['file'] + '.mp3'), 1)[:, 0]
        ps = phrase(v, cache[v['file']])
        for p in ps:
            i = int(round(p['at'] * SR)); dry[i:i + len(p['y'])] += p['y']; active[int(p['s'] * SR):int(p['e'] * SR)] = True
        info.append(dict(id=v['id'], start=round(ps[0]['s'], 3), end=round(ps[-1]['e'], 3), text=v['text'], source=v['file'] + '.mp3',
                         cut=[[round(q, 3) for q in p['src']] for p in ps], edge=round(float(max(p['edge'] for p in ps)), 1), near=v.get('near', 0)))
        if 'word' in v: info[-1]['word_start'] = round(ps[0]['s'], 3)
    y = filt(dry, 'high', 78)                                       # nothing useful below his voice
    y = bell(y, 175, 1.6, .7); y = bell(y, 420, -1.2, .8)           # a little chest, a little less box
    y = bell(y, 2900, 1.8, .7)                                      # the consonants, for small loudspeakers
    y *= amp(-20 - dB(rms(y[active])))
    for v in info:                                                  # every phrase equally near: at most 6 dB either way
        a, b = int((v['start'] - .1) * SR), int((v['end'] + .15) * SR); g = np.clip(-20 - dB(rms(y[int(v['start'] * SR):int(v['end'] * SR)])), -6, 6)
        y[a:b] *= amp(g); v['levelled'] = round(float(g), 1)
    ess = filt(filt(y, 'high', 5200, 4), 'low', 11000)              # the s sounds alone, held back when they spit
    held, much = compress(ess, -28, 1.7, .002, .06); y = y - ess + held; say('  de-esser: at most %.1f dB' % much)
    y, much = compress(y, -19, 2, .008, .16); say('  compressor: at most %.1f dB' % much)
    y = .86 * y + .14 * np.tanh(3 * y) / 3 * 1.08                    # a trace of warmth
    y = bell(y, 9500, -1.0, .7, shelf=True)
    y, much = compress(y, -11, 5, .0015, .05, 4); say('  peaks held: at most %.1f dB' % much)
    y *= amp(VOICE_LUFS - loudness(np.stack([y, y], 1)))
    return y, info


def ride(y, music, info):
    """weigh every phrase against the music under it; move his fader, and say how far the song steps back"""
    band = lambda x: filt(x, 'band', [300, 4000], 4, True); V, B = band(y), band(bow(music, np.full(len(y), STEP[1])).mean(1)); want = []
    for p in info:
        need = CLEAR - over(V, B, p['start'], p['end'])
        p['step_back'] = round(float(np.clip(need, *STEP)), 1); want.append(float(np.clip(need - p['step_back'], *RIDE)))
    fader = np.zeros(len(y))
    for i, p in enumerate(info):                                    # neighbours pull each other along, so he never steps nearer in mid-sentence
        near = [(want[j], 1 if j == i else .8 * np.exp(-max(0, max(info[j]['start'] - p['end'], p['start'] - info[j]['end'])) / 1.5)) for j in range(len(info)) if abs(j - i) < 4]
        p['ride'] = round(sum(w * q for w, q in near) / sum(q for _, q in near) + p['near'], 1)
        a = (info[i - 1]['end'] + p['start']) / 2 if i else 0; b = (p['end'] + info[i + 1]['start']) / 2 if i + 1 < len(info) else len(y) / SR
        fader[int(a * SR):int(b * SR)] = p['ride']                  # changes only in the silence between two phrases
    return y * amp(sg.fftconvolve(fader, np.hanning(4801) / 2400, 'same'))


def bow(x, g):
    """while the song steps back, its single loudest notes between 300 Hz and 4 kHz bow a little deeper than the rest"""
    n = 4096; f, t, S = sg.stft(x.T, SR, nperseg=n, noverlap=n * 3 // 4); L = 10 * np.log10((np.abs(S) ** 2).sum(0) + 1e-12)
    from scipy.ndimage import median_filter, uniform_filter1d, maximum_filter1d
    k = (f > 280) & (f < 4200); stand = np.zeros_like(L); stand[k] = np.clip((L[k] - median_filter(L[k], (41, 1)) - 12) * .4, 0, BOW)
    stand = uniform_filter1d(maximum_filter1d(stand, 3, axis=0), 31, axis=1)      # slow: about a third of a second either way
    S = S * amp(-stand * np.interp(t, np.arange(len(g)) / SR, g / STEP[1]))
    return sg.istft(S, SR, nperseg=n, noverlap=n * 3 // 4)[1].T[:len(x)]


def over(V, B, a, b):
    """voice over music, dB, counting only the moments when he is really speaking"""
    i, h = int(a * SR), SR // 50; k = int((b - a) * SR) // h
    lv = (V[i:i + k * h].reshape(k, h) ** 2).mean(1); lb = (B[i:i + k * h].reshape(k, h) ** 2).mean(1); on = lv > lv.max() * 10 ** -2.5
    return float(10 * np.log10(lv[on].mean() / lb[on].mean()))


def rooms(y):
    """the voice in its place: a small soft room close round him, and a long quiet plate that joins him to the song"""
    n = len(y); send = filt(filt(y, 'high', 220), 'low', 6500)
    room = sg.fftconvolve(send[:, None], impulse(.45, .32, 180, 5200, .004, 5, [(.007, .5), (.012, .4), (.019, .35), (.027, .25)]), axes=0)[:n]
    plate = sg.fftconvolve(send[:, None], impulse(3.6, 2.7, 320, 4200, .045, 9), axes=0)[:n]
    dry = np.stack([y, y], 1); return dry + ROOM * 2.2 * room + PLATE * 2.2 * plate, dry


def duck(info, n):
    """how far the song steps back, in dB, at every moment. In before he speaks, out slowly after; short gaps are bridged, so it never pumps"""
    t = np.arange(0, n, 48) / SR; g = np.zeros(len(t)); groups = []
    for v in info:
        if groups and v['start'] - groups[-1][-1]['end'] < 1.8: groups[-1].append(v)
        else: groups.append([v])
    for G in groups:
        x = np.array([[v['start'], v['end']] for v in G]).ravel(); d = np.repeat([v['step_back'] for v in G], 2)
        g = np.maximum(g, np.interp(t, x, d) * ease((t - (x[0] - .9)) / .95) * (1 - ease((t - (x[-1] - .1)) / 1.6)))
    w = np.hanning(401); g = np.convolve(g, w / w.sum(), 'same')
    return np.interp(np.arange(n), np.arange(len(t)) * 48, g)


def step_back(x, g, share=SHARE):
    """turn each band down by its share of g dB; bands are taken apart without shifting them, so g=0 gives back x exactly"""
    a, b = share[0][1], share[1][1]
    low = filt(x, 'low', a, 2, True); rest = x - low; mid = filt(rest, 'low', b, 2, True); high = rest - mid
    return sum(q * amp(-d[2] * g)[:, None] for q, d in zip((low, mid, high), share))


# ------------------------------------------------------------------------------------------------ 3. the creek
PAGE = r"""<!DOCTYPE html><meta charset=utf-8><script src="ENGINE"></script><script>
// every random choice of the engine from one seed, so that the same film is made twice
function seed(a) { Math.random = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const at = (e, t) => { let i = 0; while (i < e.length - 2 && t > e[i + 1][0]) i++; const a = e[i], b = e[i + 1] || a; return b[0] === a[0] ? a[1] : a[1] + (b[1] - a[1]) * Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))); };
window.make = async j => {
  seed(j.seed); const sr = 48000, dur = j.b - j.a, oc = new OfflineAudioContext(2, Math.round(sr * dur), sr), N = PKNature.make(oc, oc.destination);
  const left = j.calls.slice().sort((a, b) => a[1] - b[1]), log = [];
  const tick = () => { const T = j.a + oc.currentTime;
    for (const k in j.beds) N.bed(k).set(at(j.beds[k], T), j.params[k] || {});
    while (left.length && left[0][1] <= T + .1) { const c = left.shift(), o = { pan: c[3], gain: c[4], when: Math.max(0, c[1] - T - .03) }; if (c[0] === 'thunder') o.km = c[2]; else o.dist = c[2]; log.push([c[0], c[1], N.call(c[0], o)]); } };
  tick(); for (let t = .1; t < dur - .05; t += .1) oc.suspend(Math.round(t * 1000) / 1000).then(() => { tick(); oc.resume(); });
  const b = await oc.startRendering(), f = new Float32Array(b.length * 2), L = b.getChannelData(0), R = b.getChannelData(1);
  for (let i = 0; i < b.length; i++) { f[2 * i] = L[i]; f[2 * i + 1] = R[i]; }
  const u = new Uint8Array(f.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return { b: btoa(s), log };
}; window.ready = 1;</script>"""
NODE = r"""const { chromium } = require('playwright'), fs = require('fs'), d = process.argv[2];
(async () => { const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', e => console.log('page error', e.message));
  await p.goto('file://' + d + '/page.html'); await p.waitForFunction('window.ready');
  for (const j of JSON.parse(fs.readFileSync(d + '/jobs.json'))) { const r = await p.evaluate(j => make(j), j); fs.writeFileSync(d + '/' + j.name + '.f32', Buffer.from(r.b, 'base64')); console.log(j.name, JSON.stringify(r.log)); }
  await b.close(); })().catch(e => { console.error(e); process.exit(1); });"""


def noise_bed(c):
    """the way out if the engine cannot run: water, wind and rain as plain filtered noise"""
    rng = np.random.default_rng(c['seed']); n = int((c['b'] - c['a']) * SR); t = c['a'] + np.arange(n) / SR; y = np.zeros((n, 2))
    for k, (lo, hi, g) in dict(creek=(350, 1800, 1), wind=(250, 900, .8), rain=(900, 6000, .6), falls=(80, 900, .8)).items():
        if k in c['beds']:
            e = np.array(c['beds'][k]); slow = 1 + .35 * np.interp(t, np.arange(c['a'], c['b'] + 1, .7), rng.uniform(-1, 1, len(np.arange(c['a'], c['b'] + 1, .7))))
            y += g * filt(rng.standard_normal((n, 2)), 'band', [lo, hi], 1) * (np.interp(t, e[:, 0], e[:, 1]) * slow)[:, None]
    for q in c['calls']:
        if q[0] == 'thunder': u = np.clip(t - q[1], 0, None); y += q[4] * 3 * (filt(rng.standard_normal((n, 2)), 'low', 140) * (ease(u / .3) * np.exp(-u / 2))[:, None])
    return y + 1e-6 * rng.standard_normal((n, 2))


def creek(folder):
    """all beds, laid at their places and levels"""
    key = lambda c: hashlib.md5(json.dumps([PAGE, {k: c[k] for k in ('name', 'a', 'b', 'seed', 'beds', 'params', 'calls')}], sort_keys=True).encode()).hexdigest()[:8]
    path = lambda c: os.path.join(folder, 'creek_%s_%s.wav' % (c['name'], key(c)))
    todo = [c for c in CREEK if not os.path.exists(path(c))]
    if todo:
        with tempfile.TemporaryDirectory() as d:
            open(d + '/page.html', 'w').write(PAGE.replace('ENGINE', 'file://' + os.path.abspath(os.path.join(WATER, 'src', '25_nature.js'))))
            open(d + '/go.js', 'w').write(NODE); json.dump(todo, open(d + '/jobs.json', 'w'))
            try:
                r = subprocess.run(['node', d + '/go.js', d], capture_output=True, text=True, timeout=400); say('  ' + (r.stdout + r.stderr[-600:]).strip().replace('\n', '\n  '))
            except Exception as e: say('  the nature engine did not run:', e)
            for c in todo:
                f = '%s/%s.f32' % (d, c['name']); ok = os.path.exists(f)
                y = np.fromfile(f, np.float32).reshape(-1, 2) if ok else noise_bed(c)
                for old in os.listdir(folder):
                    if old.startswith('creek_%s_' % c['name']): os.remove(os.path.join(folder, old))
                wavfile.write(path(c), SR, y.astype(np.float32))
                if not ok: say('  %s made from plain noise' % c['name'])
    n = int(round(TOTAL * SR)); mix = np.zeros((n, 2)); parts = {}
    def lay(y, a, lufs, name):
        y = y * amp(lufs - loudness(y, 3, .5, top=True)); i = int(a * SR); m = min(len(y), n - i); z = np.zeros((n, 2)); z[i:i + m] = y[:m]; parts[name] = z; mix[:] += z
    for c in CREEK:
        y = wavfile.read(path(c))[1].astype(float); t = np.arange(len(y)) / SR; e = t[-1]
        y = bell(filt(y, 'high', 45), 5000, -3, .7, shelf=True) * (ease(t / c['fade'][0]) * ease((e - t) / c['fade'][1]))[:, None]
        lay(y, c['a'], c['lufs'], c['name'])
    # wings: breaths of air, about nine to the second, several birds a little out of step, passing overhead from right to left
    a, b = WINGS['t']; t = np.arange(int((b - a) * SR)) / SR + a; rng = np.random.default_rng(3); y = np.zeros((len(t), 2))
    for q in range(5):
        near = WINGS['over'] + rng.uniform(-.5, .5); g = 1 / (1 + ((t - near) / .75) ** 2); rate = rng.uniform(8.4, 9.8)
        beat = np.clip(np.sin(2 * np.pi * rate * (t + .03 * np.sin(t * 2.1 + q)) + q * 1.7), 0, 1) ** 3
        s = filt(rng.standard_normal(len(t)), 'band', [500 + 60 * q, 2100 + 200 * q], 1) * beat * g; p = np.clip((near - t) / 2.2, -1, 1) * .7
        y += np.stack([s * np.sqrt((1 - p) / 2), s * np.sqrt((1 + p) / 2)], 1)
    lay(y * (ease((t - a) / .8) * ease((b - t) / .8))[:, None], a, WINGS['lufs'], 'wings')
    return mix, parts


# ------------------------------------------------------------------------------------------------ 4. the master
def limit(x, top):
    """hold the true peak (measured four times finer than the samples) under `top` dB: looks 4 ms ahead, lets go over 120 ms"""
    n = len(x); up = np.abs(sg.resample_poly(x, 4, 1, axis=0)).max(1)[:4 * n].reshape(n, 4).max(1)
    need = np.minimum(1, amp(top) / np.maximum(up, 1e-9)); w = int(.004 * SR)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = minimum_filter1d(need, 2 * w + 1)
    h = 48; gc = g[:n // h * h].reshape(-1, h).min(1); gc = smooth(gc, .0002, .12); gc = np.minimum(gc, g[:n // h * h].reshape(-1, h).min(1))
    g2 = np.interp(np.arange(n), np.arange(len(gc)) * h + h / 2, gc); g2 = np.minimum(uniform_filter1d(np.minimum(g2, g), w), 1)
    return x * g2[:, None], float(dB(g2.min())), float((g2 < .98).mean() * 100)


def ebur(path):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    q = lambda p: float(re.findall(p, o)[-1])
    return dict(I=q(r'I:\s+(-?[\d.]+) LUFS'), LRA=q(r'LRA:\s+(-?[\d.]+) LU'), peak=q(r'Peak:\s+(-?[\d.]+) dBFS'))


# how much each third of an octave matters for understanding words (after ANSI S3.5), from 200 Hz up
SII = [(200, .0095), (250, .0150), (315, .0289), (400, .0440), (500, .0578), (630, .0653), (800, .0711), (1000, .0818), (1250, .0844), (1600, .0882), (2000, .0898), (2500, .0868), (3150, .0844),
       (4000, .0771), (5000, .0527), (6300, .0364), (8000, .0185)]


def clear(dry, back, info):
    """voice against everything else while he speaks: dB in 300 Hz–4 kHz, and the share of the speech cues that stand clear
    on a phone loudspeaker (nothing under 400 Hz comes out of one)"""
    v, b = dry.mean(1), back.mean(1); band = lambda x: filt(x, 'band', [300, 4000], 4, True); V, B = band(v), band(b)
    for p in info:
        i, j = int(p['start'] * SR), int(p['end'] * SR); p['clear_db'] = round(over(V, B, p['start'], p['end']), 1)
        f, pv = sg.welch(v[i:j], SR, nperseg=4096); _, pb = sg.welch(b[i:j], SR, nperseg=4096); s = w = 0; each = []
        for c, imp in SII:
            if c < 400: continue
            q = (f >= c / 1.122) & (f < c * 1.122); snr = 10 * np.log10(pv[q].sum() / pb[q].sum()); each.append(snr); s += imp * np.clip((snr + 15) / 30, 0, 1); w += imp
        p['phone_cues'] = round(float(s / w), 2); p['median_band_db'] = round(float(np.median(each)), 1)


def picture(path, mix, song, vox, nature, info, hits, bars, g):
    from PIL import Image, ImageDraw, ImageFont
    W, H, X0 = 2000, 1000, 90; im = Image.new('RGB', (W, H), (17, 20, 26)); d = ImageDraw.Draw(im)
    try: F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s); F(10)
    except OSError: F = lambda s: ImageFont.load_default(s)
    X = lambda t: X0 + t / TOTAL * (W - X0 - 30); cols = W - X0 - 30; ink, dim = (225, 225, 220), (120, 126, 134)
    d.text((X0, 14), 'Breath of the Sands: the sound of the film', font=F(24), fill=ink)
    def wave(x, y, h, col, name, scale=1):
        e = np.abs(x).max(1); k = len(e) // cols; e = e[:k * cols].reshape(cols, k); r = np.sqrt((e ** 2).mean(1)); e = e.max(1)
        for i in range(cols):
            for v, c in ((e[i], tuple(int(q * .5) for q in col)), (r[i], col)): v = min(1, v * scale) * h / 2; d.line([X0 + i, y - v, X0 + i, y + v], fill=c)
        d.text((8, y - 20), name, font=F(16), fill=col)
    for a, b, n in ((0, 27.1, 'dawn'), (27.1, 57, 'day'), (57, 88, 'storm'), (88, 108.6, 'night'), (108.6, 118.6, 'first light')):
        d.rectangle([X(a), 52, X(b) - 2, 74], fill=(38, 43, 52)); d.text((X(a) + 6, 54), n, font=F(15), fill=ink)
    for t, s in hits: d.line([X(t), 80, X(t), 780], fill=(92, 62, 42)); d.text((X(t) + 2, 80 if hits.index((t, s)) % 2 else 96), '%.1f' % t, font=F(12), fill=(214, 146, 92))
    for b in bars: d.line([X(b), 112, X(b), 780], fill=(70, 160, 160)); d.text((X(b) + 3, 762), 'join', font=F(14), fill=(90, 190, 190))
    wave(mix, 210, 180, (200, 200, 196), 'all'); wave(song, 400, 160, (214, 146, 92), 'song', 1 / max(1e-9, np.abs(song).max()))
    wave(vox, 560, 130, (126, 176, 226), 'voice', 1 / max(1e-9, np.abs(vox).max())); wave(nature, 700, 100, (132, 186, 120), 'creek\n(×8)', 8)
    pts = [(X0 + i, 322 + 3 * g[int(i / cols * (len(g) - 1))]) for i in range(cols)]; d.line(pts, fill=(170, 170, 90), width=2); d.text((8, 314), 'step back', font=F(14), fill=(170, 170, 90))
    ends = [0] * 8                                                    # text rows: the first one with room
    for p in info:
        s = '%.1f  %s  (%+.0f dB)' % (p['start'], p['text'], p['clear_db']); w = d.textlength(s, font=F(13)); tx = min(X(p['start']), W - w - 6)
        q = next((q for q in range(8) if ends[q] < tx - 8), int(np.argmin(ends))); ends[q] = tx + w; y = 786 + 22 * q; d.rectangle([X(p['start']), y, X(p['end']), y + 3], fill=(126, 176, 226))
        d.text((tx, y + 4), s, font=F(13), fill=ink)
    for t in range(0, 124, 10): d.text((X(t), H - 24), '%d s' % t, font=F(14), fill=dim); d.line([X(t), H - 32, X(t), H - 26], fill=dim)
    im.save(path)


def main(song_path, folder):
    os.makedirs(folder, exist_ok=True); n = int(round(TOTAL * SR))
    say('THE SONG'); raw = load(song_path, 2); seams(raw); song, bars, film_time = edit(raw); prove(raw, song, bars)
    hits = []
    for s, brief in HITS: t = film_time(s); hits.append((t, s)); say('  hit %6.2f -> %7.3f%s' % (brief, t, '' if abs(t - brief) < .056 else '   <-- NOT where the brief says'))
    song *= amp(SONG_LUFS - loudness(song))
    say('THE VOICE'); y, info = voice(); vox, dry = rooms(ride(y, song, info)); g = duck(info, n)
    say('THE CREEK'); nature, parts = creek(folder)
    under = step_back(bow(song, g), g); air = step_back(nature, g, [(0, 300, .2), (300, 4000, .6), (4000, 24000, .6)])
    # the end: the song's own tail, faded over its last half second
    mix = under + air + vox; t = np.arange(n) / SR; mix *= (1 - ease((t - (TOTAL - .5)) / .49))[:, None]
    say('THE MASTER'); gain = LOUD - loudness(mix)
    for _ in range(3): out, most, share = limit(mix * amp(gain), PEAK); gain += LOUD - loudness(out)
    out, most, share = limit(mix * amp(gain), PEAK)
    top = [round(float(i), 1) for i in sorted(set((np.where(np.abs(mix * amp(gain)).max(1) > amp(1.0))[0] / SR).round(1)))]; say('  peaks over +1 dB before the limiter at', top[:30])
    say('  gain %+.1f dB, limiter at most %.1f dB, at work %.1f%% of the time' % (gain, most, share))
    wav = os.path.join(folder, 'sound.wav'); rng = np.random.default_rng(1)
    s16 = np.round(out * 32767 + (rng.random(out.shape) - rng.random(out.shape))).clip(-32768, 32767).astype(np.int16); assert len(s16) == n
    s16[-1] = 0; wavfile.write(wav, SR, s16); m = ebur(wav)
    say('  ffmpeg says: %.1f LUFS, range %.1f LU, true peak %.1f dB; %.4f s' % (m['I'], m['LRA'], m['peak'], n / SR))
    clear(dry, under + air, info); say('  voice above everything else (300 Hz–4 kHz), and share of speech cues clear on a phone:')
    for p in info: say('   %7.2f–%6.2f  %+5.1f dB  (half the bands over %+.0f)  %.2f  edge %.0f dB  levelled %+.1f  ride %+.1f  song back %.1f  %s' % (p['start'], p['end'], p['clear_db'], p['median_band_db'], p['phone_cues'], p['edge'], p['levelled'], p['ride'], p['step_back'], p['text']))
    for k, z in parts.items():
        a = np.abs(z).max(1) > 1e-5; say('  %-8s %.1f dB under the song while it sounds' % (k, dB(rms(under[a])) - dB(rms(z[a]))))
    json.dump(dict(film='Breath of the Sands', seconds=TOTAL, phrases=info, nouns={p['id']: p['word_start'] for p in info if 'word_start' in p}, hits=[round(h[0], 3) for h in hits],
                   joins=[round(b, 3) for b in bars], measured=m), open(os.path.join(folder, 'voice.json'), 'w'), indent=1, ensure_ascii=False)
    picture(os.path.join(folder, 'sound.png'), out, under, dry, air * amp(gain), info, hits, bars, g)
    if os.environ.get('STEMS'):                                       # for listening to one layer alone, or measuring it
        for k, z in dict(song=under, voice=vox, dry=dry, creek=air, **parts).items(): wavfile.write(os.path.join(os.environ['STEMS'], k + '.wav'), SR, z.astype(np.float32))


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
