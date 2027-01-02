#!/usr/bin/env python3
"""A video from takes of vice128.py, u64rec.py and companionrec.py: 1920x1080, 50 fps, H.264, with captions, a
title and closing card and Piper's voice "Alba".
80 columns: each pixel 2 wide and 4 high, 40 columns: 4 x 4; never blurred.

Usage: vice128edit.py SCRIPT.json OUT.mp4

SCRIPT.json: {"title": {"lines": [[text, size, bold]], "voice": text},
"scenes": [{"take": DIR, "from": mark, "to": mark, "caption": text, "voice": text,
"chapter": text, "hold": s, "read": {mark: s}}] (no "from": the take's start),
"closing": {as title}}; DIRs beside it, or from the folder of the environment's TAKES.
Without "take": "images": [files] beside each other, or "lines": [as title] under each other. What moves is at real speed; where the
picture stands still, HOLD s are kept (0.8), READ's at a mark (waits.py)."""
import json
import os
import subprocess
import sys
import tempfile
import wave
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from waits import timeline

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(os.path.dirname(HERE), "splash", "idi8b-logo.png")
W, H, FPS, STRIP = 1920, 1080, 50, 56
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
SHARE = os.path.expanduser("~/.local/share/")
LEAD, TAIL = 0.3, 0.6                       # s before and after a voice line
# How names are said (Piper takes phonemes in double square brackets; it reads "guru" as "gyooroo").
SAY = {"GUlliver": "Gulliver", "GUru": "[[ɡˈuːɹuː]]", "GEOS": "[[dʒˈiːɒs]]",
       "Gideon Zweijtzer": "[[xxˈiːdeɪɒn]] [[swˈeɪtsɜː]]"}    # (Dutch: the G as the ch in "loch"; hard_g)
TOP = {True: 11, False: 9}                  # the first of the 256 lines shown


def font(size, bold=False):
    return ImageFont.truetype(FONT % ("-Bold" if bold else ""), size)


def band(x, rate, low, high):
    f = np.fft.rfftfreq(len(x), 1 / rate)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (low / np.maximum(f, 1)) ** 6) / (1 + (f / high) ** 6), len(x))


def hard_g(x, rate):
    """The Dutch G made louder: Alba hardly knows the sound and says it 20 dB below the vowel after it.
    X with the longest weak rustle before a vowel at 14 dB below that vowel; ValueError if there is none."""
    x, n = x.astype(float), int(rate * 0.01)
    f = np.fft.rfftfreq(2 * n, 1 / rate)
    power = [np.abs(np.fft.rfft(x[i:i + 2 * n] * np.hanning(2 * n))) ** 2 for i in range(0, len(x) - 2 * n, n)]
    level = np.array([10 * np.log10(p.sum() + 1) for p in power])
    pitch = np.array([(p * f).sum() / (p.sum() + 1) for p in power])
    weak = (level < level.max() - 12) & (level > level.max() - 36) & (pitch > 700)
    best, start = (0, 0), None
    for k in range(len(weak)):
        if weak[k] and start is None:
            start = k
        elif not weak[k] and start is not None:
            if pitch[k:k + 4].max() < 600 and k - start > best[1] - best[0]:
                best = (start, k)
            start = None
    i, j = best[0] * n, best[1] * n
    if j - i < 0.09 * rate:
        raise ValueError("no G found")
    t = np.arange(j - i) / rate
    edge = np.clip(np.minimum(t, t[::-1]) / 0.02, 0, 1)
    rustle = band(np.random.default_rng(1).standard_normal(j - i), rate, 900, 2600)
    own = band(x[i:j], rate, 500, 5000)
    loud = 0.25 * np.sqrt((x[j + n:j + 7 * n] ** 2).mean())
    x[i:j] = x[i:j] * (1 - edge) + edge * loud * (0.7 * own / own.std() + 0.3 * rustle / rustle.std())
    hard_g.found = (i / rate, j / rate)
    return np.clip(x, -32768, 32767).astype(np.int16)


def voice(text, path):
    dutch = "Gideon" in text
    for name, said in SAY.items():
        text = text.replace(name, said)
    for turn in range(5):                   # (Piper says it a little differently each time)
        subprocess.run([SHARE + "venvs/piper/bin/piper", "-m", SHARE + "piper-voices/en_GB-alba-medium.onnx",
                        "--length-scale", "1.05", "-f", path], input=text.encode(), check=True, capture_output=True)
        with wave.open(path) as w:
            rate, x = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), np.int16)
        if not dutch:
            return rate, x
        try:
            return rate, hard_g(x, rate)
        except ValueError:
            pass
    raise SystemExit("no G found to make harder in: " + text)


def card(lines):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    logo = Image.open(LOGO).convert("RGBA")
    k = max(1, 260 // logo.height)
    logo = logo.resize((logo.width * k, logo.height * k), Image.NEAREST)
    y = (H - logo.height - 70 - sum(s * 1.6 for _, s, _ in lines)) / 2
    im.paste(logo, ((W - logo.width) // 2, int(y)), logo)
    y += logo.height + 70
    for n, (text, size, bold) in enumerate(lines):
        f = font(size, bold)
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=(255,) * 3 if bold else (200,) * 3)
        y += size * 1.6
    return np.asarray(im)


def still(scene, strip, base):
    """A scene of pictures beside each other, or of lines of text."""
    if "lines" in scene:
        out = card(scene["lines"]).copy()
    else:
        pictures = [Image.open(os.path.join(base, n)).convert("RGB") for n in scene["images"]]
        room = (W - 60) // len(pictures) - 40
        im = Image.new("RGB", (W, H), (40, 40, 40))
        for i, p in enumerate(pictures):
            k = min(room / p.width, (H - STRIP - 50) / p.height)
            p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
            im.paste(p, (30 + i * (room + 40) + 20 + (room - p.width) // 2, (H - STRIP - p.height) // 2))
        out = np.array(im)
    out[H - STRIP:] = strip
    return out.tobytes()


class Take:
    def __init__(self, folder):
        with open(os.path.join(folder, "take.json")) as f:
            self.__dict__.update(json.load(f))
        self.data = open(os.path.join(folder, "frames.bin"), "rb")
        self.at = dict(self.marks)
        # a U64's take has a palette for each picture, VICE's one for all
        self.rgb = getattr(self, "rgb", False)
        if not self.rgb:
            self.colours = np.array(getattr(self, "palettes", None) or [self.palette], np.uint8)
        self.last = (None, None)

    def pixels(self, i):
        at, size = self.index[i][:2]
        self.data.seek(at)
        w, h = self.size
        return np.frombuffer(zlib.decompress(self.data.read(size)), np.uint8).reshape((h, w, 3) if self.rgb else (h, w))

    def changed(self, a, b):
        """The changed pixels of each 1/50 s from A to B."""
        out, last, pix = [], None, None
        for n in range(a, b):
            i, c = self.shown[n], 0
            if i != last:
                new = self.pixels(i)
                c = 0 if pix is None else int(np.count_nonzero(new != pix))
                last, pix = i, new
            out.append(c)
        return out

    def picture(self, n, strip):
        """The video's picture at the take's 1/50 s N."""
        i = self.shown[min(n, len(self.shown) - 1)]
        if self.last[0] != i:
            pix = self.pixels(i)
            if self.rgb:                        # (a window of a PC: smooth)
                rgb = np.asarray(Image.fromarray(pix).resize((W, H - STRIP), Image.LANCZOS))
            else:
                top = TOP[self.wide]
                pal = self.index[i][2] if len(self.index[i]) > 2 else 0
                rgb = self.colours[pal][pix[top:top + 256]].repeat(4, axis=0).repeat(2 if self.wide else 4, axis=1)
            left = (W - rgb.shape[1]) // 2
            out = np.zeros((H, W, 3), np.uint8)
            out[:1024, left:left + rgb.shape[1]] = rgb
            out[1024:] = strip
            self.last = (i, out.tobytes())
        return self.last[1]


def main():
    path, out = sys.argv[1:3]
    script = json.load(open(path))
    base = os.environ.get("TAKES") or os.path.dirname(path)
    tmp = tempfile.mkdtemp()
    silent = os.path.join(tmp, "v.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast",
                           "-threads", "4", "-crf", "14", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    sound, chapters, count = [], [], 0

    def speak(text, lead):
        rate, clip = voice(text, os.path.join(tmp, "line.wav"))
        sound.append((count / FPS + lead, rate, clip))
        return len(clip) / rate

    def show_card(c, name):
        nonlocal count
        chapters.append((count / FPS, name))
        n = round((speak(c["voice"], 0.5) + 1.5) * FPS)
        pic = card(c["lines"]).tobytes()
        for _ in range(n):
            ff.stdin.write(pic)
        count += n

    show_card(script["title"], "Intro")
    takes = {}
    for s in script["scenes"]:
        im = Image.new("RGB", (W, STRIP))
        d = ImageDraw.Draw(im)
        d.text(((W - d.textlength(s["caption"], font=font(28))) / 2, 12), s["caption"], font=font(28), fill=(235,) * 3)
        strip = np.asarray(im)
        if s["chapter"]:                    # (none: still the one before)
            chapters.append((count / FPS, s["chapter"]))
        need = round((speak(s["voice"], LEAD) + LEAD + TAIL) * FPS)
        if "take" not in s:
            pic = still(s, strip, base)
            for _ in range(need):
                ff.stdin.write(pic)
            count += need
            continue
        t = takes.get(s["take"]) or Take(os.path.join(base, s["take"]))
        takes[s["take"]] = t
        t.last = (None, None)               # (another caption)
        a, b = t.at[s["from"]] if "from" in s else 0, t.at[s["to"]]
        read = [(t.at[mark] - a, seconds) for mark, seconds in s.get("read", {}).items()]
        shown = timeline(t.changed(a, b), need, s.get("hold", 0.8), read)
        n = max(need, len(shown))
        for k in range(n):                  # (a longer voice line: the last picture stays)
            ff.stdin.write(t.picture(a + shown[min(k, len(shown) - 1)], strip))
        print("%s: %.1f s of %.1f" % (s["chapter"] or s["caption"], n / FPS, (b - a) / FPS), flush=True)
        count += n
    show_card(script["closing"], "Credits")
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")

    rate = sound[0][1]
    track = np.zeros(int((count / FPS + 1) * rate), np.int16)
    for at, _, clip in sound:
        i = int(at * rate)
        track[i:i + len(clip)] = clip[:len(track) - i]
    with wave.open(os.path.join(tmp, "v.wav"), "wb") as w:
        w.setparams((1, 2, rate, 0, "NONE", ""))
        w.writeframes(track.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", os.path.join(tmp, "v.wav"), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    with open(out + ".chapters.txt", "w") as f:
        for at, name in chapters:
            f.write("%d:%02d %s\n" % (at // 60, at % 60, name))
    print("%s: %.1f s" % (out, count / FPS))


if __name__ == "__main__":
    main()
