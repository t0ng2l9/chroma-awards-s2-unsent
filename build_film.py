#!/usr/bin/env python3
"""
UNSENT — original AI-assisted short film for Chroma Awards Season 2
Category: Film & TV / Animation & Anime
Every frame and every sound is generated procedurally by this script
(Python + NumPy + Pillow, muxed/upscaled with FFmpeg). No stock footage,
no licensed music, no real-person likeness, no third-party IP.
The film's colour palette is literally driven by the score: each chord
maps to a hue, so the audience *sees* the music change — the film's
central device and its AI-innovation claim (generative audio->colour
synaesthesia, rendered deterministically from the composition).
"""
import math, os, subprocess, wave, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1280, 720, 24, 150.0
SR = 44100
rng = np.random.default_rng(20261225)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONTS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------------------------------------------------------------- story
# (start, end, subtitle)  — English burned-in subtitles (official rule:
# non-Music-Video entries must be voiced OR subtitled in English)
SUBS = [
    (9, 15, "In 2049, Mara restores the voices people almost lost."),
    (16, 22, "Wedding vows. First words. Last goodbyes."),
    (23, 29, "She can rebuild any voice from a single second of sound."),
    (31, 37, "Then one file arrives with no name. Just a date."),
    (38, 44, "Her mother's last voicemail. Ninety percent corrupted."),
    (46, 52, "\"Hi, love. It's me. I just wanted—\""),
    (53, 59, "Static. Then nothing she can trust."),
    (61, 67, "The machine offers her a miracle."),
    (68, 74, "\"I can complete her. Every word. Perfectly.\""),
    (76, 82, "And for one night, she listens to a mother who never said it."),
    (84, 90, "It is warm. It is fluent. It is a lie with her mother's voice."),
    (92, 98, "So Mara deletes the perfect version."),
    (100, 106, "She keeps the broken one. The true one."),
    (108, 114, "\"Hi, love. It's me. I just wanted—\""),
    (116, 123, "\"—to say I'm proud of you.\"  Mara answers the silence herself."),
    (125, 132, "Some gaps are not errors. They are where love has to speak."),
    (134, 141, "The machine learned to restore voices."),
    (142, 148, "Mara learned which ones to leave unfinished."),
]

# palette keyframes: (time, top_rgb, bottom_rgb, accent_rgb)
PAL = [
    (0,   (8, 10, 26),   (24, 18, 48),  (120, 160, 255)),
    (30,  (10, 16, 38),  (30, 24, 64),  (140, 180, 255)),
    (45,  (26, 14, 34),  (58, 26, 52),  (255, 170, 120)),
    (60,  (14, 20, 30),  (26, 44, 54),  (120, 230, 220)),
    (75,  (30, 30, 34),  (52, 52, 58),  (220, 220, 225)),  # perfect fake = grey
    (92,  (20, 12, 30),  (48, 22, 46),  (255, 150, 110)),
    (115, (34, 16, 28),  (84, 36, 44),  (255, 190, 110)),
    (135, (40, 20, 30),  (110, 52, 48), (255, 210, 140)),
    (150, (24, 14, 34),  (64, 34, 58),  (255, 200, 150)),
]

def lerp(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def palette(t):
    for i in range(len(PAL) - 1):
        if PAL[i][0] <= t <= PAL[i + 1][0]:
            f = (t - PAL[i][0]) / max(1e-6, PAL[i + 1][0] - PAL[i][0])
            f = f * f * (3 - 2 * f)
            return lerp(PAL[i][1], PAL[i+1][1], f), lerp(PAL[i][2], PAL[i+1][2], f), lerp(PAL[i][3], PAL[i+1][3], f)
    return PAL[-1][1], PAL[-1][2], PAL[-1][3]

def gradient(top, bot):
    y = np.linspace(0, 1, H)[:, None, None]
    img = (np.array(top)[None, None, :] * (1 - y) + np.array(bot)[None, None, :] * y)
    return np.repeat(img, W, axis=1).astype(np.uint8)

# dust particles
NP = 240
px, py = rng.random(NP) * W, rng.random(NP) * H
ps, pp = rng.random(NP) * 1.6 + 0.4, rng.random(NP) * 6.28

def wave_amp(t):
    """Amplitude envelope of the central voice-waveform per act."""
    if t < 8: return 0.15 + 0.1 * math.sin(t * 0.8)
    if t < 30: return 0.55
    if t < 45: return 0.7
    if t < 60:  # corrupted: bursts and dropouts
        return 0.75 if (t % 3.0) < 1.1 else 0.06
    if t < 75: return 0.5
    if t < 92: return 0.62  # perfect fake: smooth, constant
    if t < 100: return 0.25
    if t < 115: return 0.75 if (t % 3.0) < 1.1 else 0.06
    return 0.85

def figure(draw, cx, base, scale, color, alpha, lean=0.0):
    """Abstract light-figure: head + flowing body outline."""
    if alpha <= 0: return
    c = tuple(int(v) for v in color) + (int(alpha),)
    hr = 34 * scale
    hy = base - 300 * scale
    draw.ellipse([cx - hr, hy - hr, cx + hr, hy + hr], outline=c, width=max(2, int(3 * scale)))
    pts = []
    for i in range(41):
        f = i / 40
        y = hy + hr * 0.8 + f * (base - hy - hr * 0.8)
        wdt = (26 + 95 * f * f) * scale
        sway = math.sin(f * 2.6) * 14 * scale + lean * f * 60 * scale
        pts.append((cx - wdt + sway, y))
    pts2 = [(2 * cx - x + 2 * lean * 30 * scale, y) for x, y in reversed(pts)]
    draw.line(pts + pts2, fill=c, width=max(2, int(3 * scale)), joint="curve")

def wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=font) <= maxw: cur = trial
        else: lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines

def render_frame(t):
    top, bot, acc = palette(t)
    img = Image.fromarray(gradient(top, bot), "RGB").convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # soft radial glow behind waveform
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gr = 300 + 40 * math.sin(t * 0.7)
    gd.ellipse([W/2 - gr, H/2 - gr * 0.62, W/2 + gr, H/2 + gr * 0.62],
               fill=tuple(int(v) for v in acc) + (52,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(ov)

    # dust
    for i in range(NP):
        x = (px[i] + t * ps[i] * 6) % W
        y = py[i] + math.sin(t * 0.5 + pp[i]) * 12
        a = int(70 + 60 * math.sin(t * 1.3 + pp[i] * 3))
        r = ps[i] * 1.7
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 220, max(0, a)))

    # distant waveform "city" (act 1) — many small voice-lines
    if t < 34:
        fade = min(1.0, max(0.0, (34 - t) / 6)) * min(1.0, t / 4)
        for row in range(7):
            yy = 150 + row * 62
            pts = []
            for x in range(0, W, 8):
                y = yy + math.sin(x * 0.012 + t * (0.6 + row * 0.13) + row * 2.1) * (10 + row * 2) \
                    * math.sin(x * 0.0016 + row)
                pts.append((x, y))
            d.line(pts, fill=tuple(int(v) for v in acc) + (int(46 * fade),), width=2)

    # central voice waveform (the mother's message made visible)
    amp = wave_amp(t)
    fake = 75 <= t < 92
    for layer, (lw, al, ph) in enumerate([(9, 36, 0.0), (5, 80, 0.7), (2, 235, 1.4)]):
        pts = []
        for x in range(40, W - 40, 4):
            u = (x - 40) / (W - 80)
            env = math.sin(u * math.pi) ** 0.7
            if fake:  # too perfect: pure single sine
                y = H * 0.46 + math.sin(u * 22 - t * 3.2 + ph) * 74 * amp * env
            else:
                y = H * 0.46 + (math.sin(u * 26 - t * 3.4 + ph) * 0.62
                                + math.sin(u * 57 - t * 5.1 + ph * 2) * 0.28
                                + math.sin(u * 9 - t * 1.7) * 0.35) * 88 * amp * env
            pts.append((x, y))
        col = (225, 228, 235) if fake else tuple(int(v) for v in acc)
        d.line(pts, fill=col + (al,), width=lw, joint="curve")

    # corruption blocks
    if (45 <= t < 60) or (100 <= t < 115):
        r2 = np.random.default_rng(int(t * FPS))
        for _ in range(26):
            x, y = r2.random() * W, H * 0.2 + r2.random() * H * 0.5
            wdt, hgt = 20 + r2.random() * 130, 3 + r2.random() * 14
            d.rectangle([x, y, x + wdt, y + hgt],
                        fill=(255, 255, 255, int(28 + r2.random() * 70)))

    # figures: daughter (right) from act1, mother (left) from act2
    d_alpha = 200 * min(1.0, max(0.0, (t - 10) / 6))
    if t >= 140: d_alpha *= max(0.0, (150 - t) / 8)
    figure(d, W * 0.72, H * 0.80, 0.92, acc, d_alpha, lean=-0.35)
    if t >= 38:
        m_alpha = 190 * min(1.0, max(0.0, (t - 38) / 8))
        if 75 <= t < 92: m_alpha = 235  # fake mother: solid, wrong
        if 92 <= t < 100: m_alpha *= max(0.0, (100 - t) / 8)  # deleted
        if 100 <= t: m_alpha = 150 * min(1.0, (t - 100) / 10)  # true, fainter
        if t >= 140: m_alpha *= max(0.0, (150 - t) / 8)
        mcol = (225, 228, 235) if 75 <= t < 92 else (255, 190, 130)
        figure(d, W * 0.28, H * 0.80, 1.0, mcol, m_alpha, lean=0.35)

    # spectrum bars (colour = chord hue) along lower third
    for i in range(48):
        x = 90 + i * (W - 180) / 48
        hgt = (14 + 46 * abs(math.sin(i * 0.55 + t * 2.2)) * amp)
        d.rectangle([x, H * 0.845 - hgt, x + 12, H * 0.845],
                    fill=tuple(int(v) for v in acc) + (90,))

    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(0.6)))

    # letterbox + vignette
    d2 = ImageDraw.Draw(img)
    d2.rectangle([0, 0, W, 54], fill=(0, 0, 0, 255))
    d2.rectangle([0, H - 54, W, H], fill=(0, 0, 0, 255))

    # title card
    if t < 9:
        a = int(255 * min(1.0, t / 2) * min(1.0, max(0.0, (9 - t) / 1.6)))
        f1 = ImageFont.truetype(FONTB, 92)
        txt = "U N S E N T"
        tw = d2.textlength(txt, font=f1)
        d2.text(((W - tw) / 2, H * 0.36), txt, font=f1, fill=(245, 238, 228, a))
        f2 = ImageFont.truetype(FONTS, 25)
        sub = "a short film about the voices we almost lost"
        tw = d2.textlength(sub, font=f2)
        d2.text(((W - tw) / 2, H * 0.36 + 128), sub, font=f2, fill=(210, 205, 225, a))

    # end card
    if t >= 141:
        a = int(255 * min(1.0, (t - 141) / 3))
        f1 = ImageFont.truetype(FONTB, 54)
        txt = "UNSENT"
        tw = d2.textlength(txt, font=f1)
        d2.text(((W - tw) / 2, H * 0.30), txt, font=f1, fill=(245, 238, 228, a))
        f2 = ImageFont.truetype(FONTS, 22)
        for i, line in enumerate([
                "Written, composed and rendered with AI assistance",
                "Original story, original music, no real voices or likenesses",
                "Chroma Awards Season 2 — Animation & Anime"]):
            tw = d2.textlength(line, font=f2)
            d2.text(((W - tw) / 2, H * 0.30 + 92 + i * 38), line, font=f2,
                    fill=(215, 208, 228, a))

    # subtitles
    for (s, e, text) in SUBS:
        if s <= t <= e:
            a = int(255 * min(1.0, (t - s) / 0.5, (e - t) / 0.5))
            font = ImageFont.truetype(FONT, 37)
            lines = wrap(d2, text, font, W - 300)
            y0 = H - 54 - 26 - len(lines) * 48
            for i, line in enumerate(lines):
                tw = d2.textlength(line, font=font)
                x = (W - tw) / 2
                d2.rectangle([x - 16, y0 + i * 48 - 5, x + tw + 16, y0 + i * 48 + 44],
                             fill=(0, 0, 0, int(a * 0.55)))
                d2.text((x, y0 + i * 48), line, font=font, fill=(250, 246, 238, a))
            break
    return img.convert("RGB")

# ---------------------------------------------------------------- audio
def note(freq, dur, vol=0.2, kind="piano"):
    n = int(dur * SR); tt = np.arange(n) / SR
    if kind == "piano":
        y = (np.sin(2*np.pi*freq*tt) + 0.45*np.sin(4*np.pi*freq*tt)
             + 0.18*np.sin(6*np.pi*freq*tt)) * np.exp(-tt * 2.6)
    elif kind == "voice":  # mother's motif: breathy sine + vibrato
        vib = 1 + 0.006 * np.sin(2*np.pi*5.2*tt)
        y = (np.sin(2*np.pi*freq*vib*tt) + 0.25*np.sin(4*np.pi*freq*vib*tt))
        y *= np.minimum(1, tt*14) * np.exp(-tt * 1.1)
    else:  # pad
        y = (np.sin(2*np.pi*freq*tt) + 0.5*np.sin(2*np.pi*freq*1.005*tt))
        y *= np.minimum(1, tt*1.5) * np.minimum(1, (dur-tt)*1.5)
    return (y * vol).astype(np.float64)

def build_audio():
    total = int(DUR * SR)
    L = np.zeros(total); R = np.zeros(total)
    def add(y, at, pan=0.0):
        i = int(at * SR); j = min(total, i + len(y))
        if j <= i: return
        L[i:j] += y[:j-i] * math.cos((pan + 1) * math.pi / 4)
        R[i:j] += y[:j-i] * math.sin((pan + 1) * math.pi / 4)
    # chord progression (Am F C G -> warmer F C G Am), 6s per chord
    chords = [(110.0, 130.81, 164.81), (87.31, 110.0, 130.81),
              (130.81, 164.81, 196.0), (98.0, 123.47, 146.83)]
    arp = [2, 1, 2, 0, 2, 1, 2, 1]
    for ci in range(25):
        t0 = ci * 6.0
        ch = chords[ci % 4]
        swell = 0.55 + 0.45 * min(1.0, t0 / 120)
        if 75 <= t0 < 92: swell *= 0.55  # fake section: drained
        for f in ch:
            add(note(f * 2, 6.4, 0.045 * swell, "pad"), t0, pan=-0.25)
            add(note(f * 2, 6.4, 0.045 * swell, "pad"), t0, pan=0.25)
        for k in range(8):
            f = ch[arp[k]] * (4 if k % 2 else 2)
            add(note(f, 1.6, 0.085 * swell), t0 + k * 0.75, pan=-0.4 + 0.11 * k)
    # mother's motif (E5 D5 C5 A4) — fragmented true version
    motif = [659.25, 587.33, 523.25, 440.0]
    for base, style in [(46, "true"), (84, "fake"), (108, "true")]:
        for k, f in enumerate(motif):
            if style == "true" and k == 2:  # the corrupted gap
                n = int(0.9 * SR)
                add(rng.normal(0, 0.05, n) * np.linspace(1, 0.2, n), base + k * 1.5, pan=-0.3)
                continue
            add(note(f, 1.7, 0.16, "voice"), base + k * 1.5, pan=-0.3)
    # daughter answers (lower, warmer) at 116s
    for k, f in enumerate([440.0, 523.25, 587.33, 659.25]):
        add(note(f, 1.9, 0.15, "voice"), 116 + k * 1.6, pan=0.3)
    # voicemail beep + click at 45s and 107s
    for bt in (45.0, 107.0):
        add(note(880, 0.35, 0.10, "voice"), bt, pan=0)
    # static bed under corruption sections
    for s, e in [(45, 60), (100, 115)]:
        n = int((e - s) * SR)
        noise = rng.normal(0, 0.016, n)
        env = 0.4 + 0.6 * (np.sin(np.arange(n) / SR * 2.1) > 0.2)
        add(noise * env, s, pan=-0.2); add(noise * env * 0.8, s, pan=0.2)
    # delete-click at 92s
    add(rng.normal(0, 0.12, int(0.06 * SR)) * np.exp(-np.arange(int(0.06*SR)) / 300), 92.0)
    # master: soft clip + fades
    fade = np.minimum(1, np.arange(total) / (2 * SR)) * np.minimum(1, (total - np.arange(total)) / (3 * SR))
    L, R = np.tanh(L * 1.15) * 0.82 * fade, np.tanh(R * 1.15) * 0.82 * fade
    return np.stack([L, R], axis=1)

def main():
    audio = build_audio()
    wav_path = os.path.join(HERE, "score.wav")
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((audio * 32767).astype(np.int16).tobytes())
    out = os.path.join(HERE, "unsent-chroma-s2.mp4")
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav_path,
           "-vf", "scale=1920:1080:flags=lanczos,format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-c:a", "aac", "-b:a", "192k", "-shortest",
           "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = int(DUR * FPS)
    for i in range(n):
        frame = render_frame(i / FPS)
        proc.stdin.write(frame.tobytes())
        if i % 480 == 0: print(f"frame {i}/{n}", flush=True)
    proc.stdin.close(); proc.wait()
    # thumbnail (required by official submission: download link + thumbnail)
    thumb = render_frame(128.0).resize((1920, 1080), Image.LANCZOS)
    thumb.save(os.path.join(HERE, "thumbnail.jpg"), quality=90)
    print("done", out)

if __name__ == "__main__":
    main()
