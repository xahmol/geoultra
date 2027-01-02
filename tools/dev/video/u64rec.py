#!/usr/bin/env python3
"""Record GeoUltra on the Ultimate 64 for a video: takes as vice128.py's (DIR/
frames.bin, DIR/take.json), from the VIC stream with the palette of each moment
(frames.py's rule: never fixed colours). vice128edit.py makes the videos.

  with Session(crt, files) as s:
      r = s.part(DIR, mounts={"A": "programs.dnp"}, settings="...")
      r.click(...); r.still(); r.mark("name"); r.close()

The user's own home folder /USB0/GEOULTRA is renamed to GEOULTRA.own for the
session and a clean one made; at the end GeoUltra is off first, the clean one
goes and the own one comes back, with the cartridge in the flash as it was.
`u64rec.py restore` does that after a session that was killed. Never under `timeout`.

The pointer moves by pilot.py's routine, 50 times a second in the C64 itself; keys
go into the kernal's queue. Reads stop the C64 for a moment: a picture shifted
by one is repaired (frames.py)."""
import ftplib
import io
import json
import os
import posixpath
import struct
import sys
import threading
import time
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [HERE, os.path.join(ROOT, "tests", "engine"), os.path.join(ROOT, "tools", "dev"), os.path.join(ROOT, "tools")]
import localcfg                                             # noqa: E402
sys.path.insert(0, os.path.join(localcfg.GEOUTOOLS, "tests", "e2e"))
import pilot                                                # noqa: E402
from feu64 import U64                                       # noqa: E402
from frames import HDR, mended                              # noqa: E402
from u64shot import PaletteStream                           # noqa: E402
from ultimate import Ultimate                               # noqa: E402

HOME, OWN = "/USB0/GEOULTRA", "/USB0/GEOULTRA.own"
FLASH = "/Flash/carts/geoultra64.crt"
KEPT = os.path.join(ROOT, "build", "video", "flash-kept.crt")
PORT = 11002                    # (11000 is OBS's on the Windows side)
RATE = 50
W, H = 384, 272


class Stream(PaletteStream):
    must = True


def labels(path):
    out = {}
    for line in open(path):
        p = line.split()
        out.setdefault(p[2].lstrip("."), int(p[1], 16))
    return out


class Files:
    """The Ultimate's files by FTP, a connection for each job (it drops idle ones)."""
    def __init__(self, ip):
        self.ip = ip

    def _do(self, job):
        for attempt in range(4):
            try:
                f = ftplib.FTP(self.ip, timeout=60)
                f.login()
                try:
                    return job(f)
                finally:
                    f.close()
            except ftplib.error_perm:
                raise
            except (OSError, EOFError, ftplib.Error):
                if attempt == 3:
                    raise
                time.sleep(5)

    def names(self, folder):
        lines = []
        self._do(lambda f: (f.cwd(folder), lines.clear(), f.retrlines("LIST", lines.append)))
        return [(x.split(None, 8)[8], x[0] == "d") for x in lines]

    def there(self, path):
        return posixpath.basename(path).lower() in [n.lower() for n, _ in self.names(posixpath.dirname(path))]

    def get(self, path):
        b = io.BytesIO()
        self._do(lambda f: (b.seek(0), b.truncate(), f.retrbinary("RETR " + path, b.write)))
        return b.getvalue()

    def put(self, path, data):
        self._do(lambda f: f.storbinary("STOR " + path, io.BytesIO(data)))

    def mkdir(self, path):
        self._do(lambda f: f.mkd(path))

    def rename(self, a, b):
        self._do(lambda f: f.rename(a, b))

    def remove(self, path):
        for n, folder in self.names(path):
            if folder:
                self.remove(path + "/" + n)
            else:
                self._do(lambda f: f.delete(path + "/" + n))
        self._do(lambda f: f.rmd(path))


def give_back(files):
    """The user's own folder again; the clean one goes only when the own one is there."""
    if files.there(OWN):
        if files.there(HOME):
            files.remove(HOME)
        files.rename(OWN, HOME)
    if os.path.exists(KEPT):
        kept = open(KEPT, "rb").read()
        files.put(FLASH, kept)
        if files.get(FLASH) == kept:
            os.remove(KEPT)
    print("the user's folder back:", files.there(HOME) and not files.there(OWN),
          "- cartridge file back:", not os.path.exists(KEPT), flush=True)


class Session:
    def __init__(self, crt, tree):
        """TREE: {path below GEOULTRA: bytes}, the clean home's files."""
        self.crt, self.tree = crt, tree

    def __enter__(self):
        self.u = U64()
        self.ult = Ultimate(self.u.ip)
        self.files = Files(self.u.ip)
        if self.files.there(OWN):
            raise SystemExit("an earlier session was not put back: u64rec.py restore")
        self.u.cart_none()                      # BASIC: no GeoUltra runs on the own folder
        self.u._req("PUT", self.u.rest + "/machine:reboot")
        time.sleep(8)
        os.makedirs(os.path.dirname(KEPT), exist_ok=True)
        with open(KEPT, "wb") as f:
            f.write(self.files.get(FLASH))
        self.files.rename(HOME, OWN)
        try:
            self.files.mkdir(HOME)
            made = set()
            for path, data in self.tree.items():
                self.need(posixpath.dirname(path), made)
                self.files.put(HOME + "/" + path, data)
            self.files.put(FLASH, open(self.crt, "rb").read())
        except BaseException:
            self.__exit__()
            raise
        return self

    def prints(self, folder):
        """What was printed in this session, fetched."""
        os.makedirs(folder, exist_ok=True)
        for n, sub in self.files.names(HOME + "/print"):
            if not sub:
                with open(os.path.join(folder, n), "wb") as f:
                    f.write(self.files.get(HOME + "/print/" + n))

    def need(self, folder, made):
        if folder and folder not in made:
            self.need(posixpath.dirname(folder), made)
            self.files.mkdir(HOME + "/" + folder)
            made.add(folder)

    def part(self, folder, ini, fresh=(), boot=False):
        """A new take. INI: {name: text} of the home folder (None: none); FRESH: paths of the tree
        sent again (an image a take before changed); BOOT: recorded from the reboot on."""
        self.u._req("PUT", self.u.rest + self.u.CART + "?value=")
        self.u._req("PUT", self.u.rest + "/machine:reboot")
        time.sleep(6)
        have = [n for n, _ in self.files.names(HOME)]
        for n in have:                          # (what a session before left: HIBERNAT.BIN, RECENT.INI)
            if n.upper() in ("HIBERNAT.BIN", "HIBERNAT.OLD", "RECENT.INI", "MOUNTS.INI", "SETTINGS.INI"):
                self.files._do(lambda f: f.delete(HOME + "/" + n))
        for n, text in ini.items():
            self.files.put(HOME + "/" + n, text.replace("\n", "\r\n").encode("latin1"))
        for path in fresh:
            self.files.put(HOME + "/" + path, self.tree[path])
        self.u._req("PUT", self.u.rest + self.u.CART + "?value=geoultra64.crt")
        r = Recorder(self.u, self.ult, folder) if boot else None
        self.u._req("PUT", self.u.rest + "/machine:reboot")
        if r:
            r.again()
        tick = labels(os.path.join(ROOT, "build", "desktop", "desktop.lbl"))["ClockTick"]
        for _ in range(60):
            time.sleep(1)
            if int.from_bytes(self.u.read(0x849B, 2), "little") == tick:
                break
        else:
            raise RuntimeError("no desktop")
        time.sleep(3)
        r = r or Recorder(self.u, self.ult, folder)
        r.p.at()
        return r

    def __exit__(self, *_):
        try:
            self.u._req("PUT", self.u.rest + self.u.CART + "?value=")
            self.u._req("PUT", self.u.rest + "/machine:reboot")
            time.sleep(8)
        finally:
            give_back(self.files)


class Pilot(pilot.Pilot):
    """pilot.py's, put in again whenever a program or a dialog took its vector."""
    def at(self):
        pos = self.b.read(0x3A, 3)
        self.x, self.y = pos[0] | pos[1] << 8, pos[2]

    def _cmd(self, *a, **k):
        if self.b.read(pilot.INT_BOT, 2) != bytes([pilot.BASE & 255, pilot.BASE >> 8]):
            x, y = self.x, self.y
            self.install()
            self.x, self.y = x, y
        super()._cmd(*a, **k)


class Recorder:
    def __init__(self, u, ult, folder):
        os.makedirs(folder, exist_ok=True)
        self.u, self.folder = u, folder
        self.p = Pilot(pilot.U64(ult))
        self.kernal = labels(os.path.join(ROOT, "build", "kernal64.lbl"))
        self.data = open(os.path.join(folder, "frames.bin"), "wb")
        self.index, self.shown, self.marks, self.palettes = [], [], [], []
        self.moved = time.monotonic()           # when the picture last changed (not a cursor)
        self.acted = 0                          # the last click or key
        self.last, self.lost, self.failed, self.done = None, 0, None, False
        self.stream = Stream(ult, PORT).__enter__()
        self.thread = threading.Thread(target=self._guard, daemon=True)
        self.thread.start()
        while self.last is None:
            time.sleep(0.05)
            self._ok()

    # --- the stream, in its own thread
    def _guard(self):
        try:
            self._receive()
        except BaseException as e:              # (said by the next call)
            self.failed = e

    def _receive(self):
        s, good, fid, pal, number = self.stream, None, None, None, None
        cur = np.zeros((H, W), np.uint8)
        s.sock.settimeout(1)
        while not self.done:
            try:
                data, addr = s.sock.recvfrom(2048)
            except OSError:
                continue
            if addr[0] != s.source or len(data) < HDR:
                continue
            _, frame, line, width, per, bpp, kind = struct.unpack_from("<HHHHBBH", data)
            if kind == 1:
                pal = [list(data[HDR + 3 * i:HDR + 3 * i + 3]) for i in range(16)]
                continue
            if width != W or bpp != 4:
                continue
            last, line = line & 0x8000, line & 0x7FFF
            rows = np.frombuffer(data, np.uint8, offset=HDR)[:per * 192].reshape(-1, 192)
            rows = rows[:H - line]
            cur[line:line + len(rows), 0::2] = rows & 15
            cur[line:line + len(rows), 1::2] = rows >> 4
            if not last or pal is None:
                continue
            new = mended(good, cur)
            if number is not None:              # lost pictures: the one before, for as long
                gap = min(50, (frame - number - 1) & 0xFFFF)
                self.lost += gap
                self.shown += [len(self.index) - 1] * gap
            number = frame
            if not self.palettes or self.palettes[-1] != pal:
                self.palettes.append(pal)
                good = None
            if good is None or not np.array_equal(new, good):
                n = H * W if good is None else int(np.count_nonzero(new != good))
                if n > 130:                     # (a cursor: 64)
                    self.moved = time.monotonic()
                good = new
                packed = zlib.compress(new.tobytes(), 1)
                self.index.append((self.data.tell(), len(packed), len(self.palettes) - 1))
                self.data.write(packed)
                self.last = new
            self.shown.append(len(self.index) - 1)

    def again(self):
        """After a reboot, which stops the stream."""
        for _ in range(3):
            time.sleep(0.7)
            self.stream.u._json("PUT", "/v1/streams/video:start", {
                "ip": "%s:%d" % (self.stream.GROUP, self.stream.port), "palette": "1"}, retry=True)

    def reboot(self):
        """Off and on again, recorded."""
        self.acted = time.monotonic()
        self.u._req("PUT", self.u.rest + "/machine:reboot")
        self.again()

    def _ok(self):
        if self.failed:
            raise self.failed

    # --- what a scene does
    def wait(self, seconds):
        time.sleep(seconds)
        self._ok()

    def still(self, seconds=0.7, most=20):
        """Until the picture has stood still for SECONDS."""
        end, start = time.monotonic() + most, time.monotonic()
        while time.monotonic() < end and time.monotonic() - max(start, self.moved) < seconds:
            time.sleep(0.05)
        self._ok()

    def change(self, most=20, seconds=0.7, since=None):
        """Until the picture changes (after SINCE), and then stands still."""
        start = since or self.acted or time.monotonic()
        while self.moved < start and time.monotonic() < start + most:
            time.sleep(0.05)
            self._ok()
        self.still(seconds, most)

    def mark(self, name):
        self.marks.append((name, len(self.shown)))
        print("%6.1f s  %s" % (len(self.shown) / RATE, name), flush=True)
        self.png("s%02d-%s" % (len(self.marks), name))

    def move(self, x, y, speed=3):
        self.p.glide(x, y, speed)
        self._ok()

    def click(self, x, y, after=0.5):
        self.p.glide(x, y)
        self.acted = time.monotonic()
        self.p.click(x, y, 0.12, after)
        self._ok()

    def open(self, x, y):
        """A row of the desktop: selected, and opened with RETURN."""
        self.click(x, y, 0.3)
        self.still(0.3)
        self.key(13, 0.1)
        self.change()

    def menu2(self):
        """The right button, where the pointer is (guMouse2's press bit)."""
        self.acted = time.monotonic()
        self.u.write(0xC0E6, [0x40])
        self.change(5)

    def drag(self, x, y, x1, y1, after=0.5):
        self.p.drag(x, y, x1, y1, after)
        self._ok()

    def key(self, code, after=0.3):
        """A key in the kernal's queue; a letter for CODE, 0x80 added for C=."""
        code = ord(code) if isinstance(code, str) else code
        self.acted = time.monotonic()
        head = self.u.read(self.kernal["qHead"], 1)[0]
        self.u.write(self.kernal["keyQueue"] + head, [code])
        self.u.write(self.kernal["qHead"], [(head + 1) & 15])
        self.u.write(0x39, [self.u.read(0x39, 1)[0] | 0x80])
        self.wait(after)

    def tasks(self):
        """C= RUN/STOP: the task list."""
        self.u.write(self.kernal["taskReq"], [0x80])
        self.change(5)

    def cbm(self, letter, after=0.5):
        self.key(0x80 + ord(letter), after)

    def type(self, text, after=0.07):
        for c in text:
            self.key(13 if c == "\n" else ord(c), after)

    def png(self, name):
        from PIL import Image
        im = np.array(self.palettes[-1], np.uint8)[self.last[35:235, 32:352]]
        Image.fromarray(im).resize((640, 400), Image.NEAREST).save(os.path.join(self.folder, name + ".png"))

    def close(self):
        self.done = True
        self.thread.join()
        self.stream.__exit__(None, None, None)
        self.data.close()
        with open(os.path.join(self.folder, "take.json"), "w") as f:
            json.dump({"rate": RATE, "wide": False, "size": (W, H), "palettes": self.palettes, "index": self.index,
                       "shown": self.shown, "marks": self.marks}, f)
        print("%.1f s, %d pictures, %d lost" % (len(self.shown) / RATE, len(self.index), self.lost), flush=True)
        self._ok()


if __name__ == "__main__":
    if sys.argv[1:] == ["restore"]:
        u = U64()
        u._req("PUT", u.rest + u.CART + "?value=")
        u._req("PUT", u.rest + "/machine:reboot")
        time.sleep(8)
        give_back(Files(u.ip))
    else:
        print(__doc__)
