#!/usr/bin/env python3
"""Record GeoUltra Companion for a video: the real program on a screen of its own
(Xvfb) with the tests' made-up Ultimate behind it (tests/companion/fakes.py), so
that no address, folder or file of a real one can be in the picture.

  companionrec.py OUTDIR [SCENE ...]

Needs DISPLAY on an Xvfb started with -fbdir FBDIR (env XFB: its file), 1440 x 768
(shown 1.33 times as large); the pictures are read from there. A take: frames.bin and take.json as the other recorders',
with "rgb" pictures (vice128edit.py)."""
import json
import os
import shutil
import socket
import struct
import sys
import tempfile
import threading
import time
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "tests", "companion"), os.path.join(ROOT, "tools")]
import companion                                            # noqa: E402
companion.VERSION = os.environ.get("VIDEO_VERSION", companion.VERSION)
from companion import diskimage, github, settings, window  # noqa: E402
from fakes import FakeUltimate, crt, members, versioned, zipped  # noqa: E402

HOST, RATE = "ultimate-64", 50
VERSION = os.environ.get("VIDEO_VERSION", "1.0.0")
_look = socket.getaddrinfo
socket.getaddrinfo = lambda host, *a, **k: _look("127.0.0.1" if host == HOST else host, *a, **k)


class Recorder:
    def __init__(self, folder):
        os.makedirs(folder, exist_ok=True)
        self.folder, self.marks, self.index, self.shown, self.done = folder, [], [], [], False
        self.data = open(os.path.join(folder, "frames.bin"), "wb")
        self.screen = np.memmap(os.environ["XFB"], np.uint8, "r")
        size, _, _, _, self.w, self.h = struct.unpack(">6I", bytes(self.screen[:24]))
        colours = struct.unpack(">I", bytes(self.screen[76:80]))[0]
        self.start = size + 12 * colours
        self.last = None
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        begin = time.monotonic()
        while not self.done:
            n = len(self.shown)
            wait = begin + n / RATE - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            new = self.screen[self.start:self.start + self.w * self.h * 4].reshape(self.h, self.w, 4)[:, :, 2::-1].copy()
            if self.last is None or not np.array_equal(new, self.last):
                self.last = new
                packed = zlib.compress(new.tobytes(), 1)
                self.index.append((self.data.tell(), len(packed)))
                self.data.write(packed)
            late = int((time.monotonic() - begin) * RATE) - n
            self.shown += [len(self.index) - 1] * max(1, late)

    def mark(self, name):
        from PIL import Image
        self.marks.append((name, len(self.shown)))
        Image.fromarray(self.last).save(os.path.join(self.folder, "s%02d-%s.png" % (len(self.marks), name)))
        print("%6.1f s  %s" % (len(self.shown) / RATE, name), flush=True)

    def close(self):
        self.done = True
        self.thread.join()
        self.data.close()
        with open(os.path.join(self.folder, "take.json"), "w") as f:
            json.dump({"rate": RATE, "wide": False, "rgb": True, "size": (self.w, self.h), "index": self.index,
                       "shown": self.shown, "marks": self.marks}, f)
        print("%.1f s, %d pictures" % (len(self.shown) / RATE, len(self.index)))


class Hand:
    """The pointer and the keys in the Companion's window."""
    def __init__(self, app, r):
        self.app, self.r, self.at = app, r, (640, 500)
        app.after(200, self.boxes)
        self.box_since = 0

    def boxes(self):
        """The system's message boxes wait for an answer: read, then OK or Yes."""
        app = self.app
        if int(app.tk.call("winfo", "exists", ".__tk__messagebox")):
            self.box_since = self.box_since or time.monotonic()
            if time.monotonic() - self.box_since > 3:
                self.r.mark("box")
                for b in ("yes", "ok"):
                    if int(app.tk.call("winfo", "exists", ".__tk__messagebox." + b)):
                        app.tk.call(".__tk__messagebox." + b, "invoke")
                        break
                self.box_since = 0
        app.after(200, self.boxes)

    def wait(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            self.app.update()
            time.sleep(0.005)

    def job(self, after=1.0):
        while self.app.job:
            self.wait(0.05)
        self.wait(after)

    def to(self, x, y):
        x0, y0 = self.at
        n = max(12, int(((x - x0) ** 2 + (y - y0) ** 2) ** 0.5 / 15))
        for i in range(1, n + 1):
            k = i / n
            k = k * k * (3 - 2 * k)
            self.app.event_generate("<Motion>", warp=True, x=round(x0 + (x - x0) * k) - self.app.winfo_rootx(),
                                    y=round(y0 + (y - y0) * k) - self.app.winfo_rooty())
            self.wait(0.02)
        self.at = (x, y)

    def over(self, w, x=None, y=None):
        self.app.update()
        self.to(w.winfo_rootx() + (w.winfo_width() // 2 if x is None else x),
                w.winfo_rooty() + (w.winfo_height() // 2 if y is None else y))

    def press(self, w, after=0.6):
        """A button, also seen as pressed."""
        self.over(w)
        w.state(["pressed"])
        self.wait(0.15)
        w.state(["!pressed"])
        w.invoke()
        self.wait(after)

    def type(self, w, text):
        self.over(w, 40)
        w.focus_force()
        for c in text:
            w.insert("end", c)
            self.wait(0.08)

    def tab(self, name):
        tabs, n = self.app.tabs, window.TABS.index(name)
        for x in range(5, tabs.winfo_width(), 5):
            if str(tabs.tk.call(tabs._w, "index", "@%d,12" % x)) == str(n):
                self.over(tabs, x + 60, 16)
                break
        tabs.select(n)
        self.wait(0.8)

    def row(self, tree, item, x=60):
        """A line of a list chosen."""
        tree.see(item)
        self.app.update()
        bx, by, bw, bh = tree.bbox(item, tree["columns"][0] if str(tree["show"][0]) == "headings" else "#0")
        self.over(tree, bx + x, by + bh // 2)
        tree.selection_set(item)
        tree.focus(item)
        self.wait(0.6)


def widgets(parent, kind):
    for w in parent.winfo_children():
        if w.winfo_class() == kind:
            yield w
        yield from widgets(w, kind)


def stick():
    """The made-up Ultimate's files."""
    read = lambda p: open(os.path.join(ROOT, "build", p), "rb").read()
    old = versioned(crt(1), 0, 9, 7)
    home = "/USB0/GEOULTRA/"
    return {"/USB0/geoultra64.crt": old, "/USB0/geoultra64.cfg": b"[C64 and Cartridge Settings]\n",
            home + "SETTINGS.INI": b"[system]\r\nversion=0.9.7\r\n", home + "MOUNTS.INI": b"[drives]\r\n",
            home + "disks/samples.d81": read("samples/geoultra-samples.d81"),
            home + "print/Brochure.ps": read("samples/brochure.ps"), home + "print/Quick start.ps": read("samples/quickstart.ps")}


def ultimates(app, h, r, u):
    r.mark("empty")
    h.press(app.list_buttons["add"])
    box = next(w for w in app.winfo_children() if isinstance(w, window.UltimateBox))
    box.geometry("+330+190")
    fields = list(widgets(box.body, "TEntry"))
    h.type(fields[0], "Ultimate 64")
    h.type(fields[1], HOST)
    h.press(box.find_button, 0.2)
    h.job(1.5)
    r.mark("found")
    h.press(box.ok_button, 0.2)
    h.job(1.5)
    r.mark("added")


def upgrading(app, h, r, u):
    h.tab("upgrade")
    data = zipped(members(VERSION))
    found = github.Found(VERSION, os.environ.get("VIDEO_DATE", time.strftime("%Y-%m-%d")), False, github.FILES + "x", len(data), "")
    real = github.download
    github.newest = lambda betas: found
    github.download = lambda f, step: real(f, step, lambda url, limit, s: data)
    h.press(app.github_button, 0.2)
    h.job()
    r.mark("release")
    h.press(app.start_button, 0.2)
    h.job(1.5)
    r.mark("upgraded")


def printing(app, h, r, u):
    h.tab("prints")
    h.wait(0.5)
    h.press(app.print_buttons["fetch"], 0.2)
    h.job(1.5)
    r.mark("fetched")
    rows = app.print_list.get_children()
    h.row(app.print_list, rows[0])
    r.mark("row")


def disks(app, h, r, u):
    h.tab(window.TABS[-1])
    t = app.disk_tab
    left, right = t.panes
    for i, f in left.lines.items():
        if f.name == "samples.d81":
            h.row(left.list, i)
    left.open()
    h.job()
    r.mark("image")
    h.over(next(w for w in widgets(t, "TCheckbutton")))
    app.disk_icons.set(True)
    t.change_view()
    h.wait(2)
    r.mark("icons")
    app.disk_icons.set(False)
    t.change_view()
    h.wait(0.6)
    lines = {f.name: i for i, f in left.lines.items()}
    h.row(left.list, lines["Quick start"])
    h.press(t.buttons["about"], 0.3)
    box = next(w for w in app.winfo_children() if type(w).__name__ == "AboutBox")
    box.geometry("+300+60")
    h.wait(2.5)
    r.mark("about")
    h.press(box.buttons["after"], 2.5)
    r.mark("next")
    h.press(box.buttons["close"])
    h.press(t.buttons["copy"], 0.3)
    h.job(1.5)
    r.mark("copied")
    lines = {f.name: i for i, f in right.lines.items()}
    h.row(right.list, lines["work.dnp"])
    t.activate(1)
    right.open()
    h.job()
    r.mark("native")
    h.press(t.buttons["size"], 0.5)
    box = next(w for w in app.winfo_children() if type(w).__name__ == "SizeBox")
    box.geometry("+420+240")
    h.wait(1.5)
    r.mark("size")
    box.size.set("")
    h.type(box.spin, "64")
    h.wait(1)
    r.mark("larger")
    h.press(box.ok_button, 2)
    r.mark("resized")


def pointer(app, h, r, u):
    h.tab("pointers")
    t = app.pointer_tab
    h.over(t.new)
    t.start(1)
    h.wait(1)
    r.mark("pointers")
    for b in widgets(t, "TButton"):
        if b["text"] in ("Invert", "Undo"):
            h.press(b, 1)
    h.type(t.name, "My pointer")
    for b in widgets(t, "TButton"):
        if b["text"] == "Save on the Ultimate":
            h.press(b, 0.3)
            h.job(1.5)
            break
    r.mark("saved")


def web(app, h, r, u):
    h.tab("ultimates")
    h.over(app.web_box, 15)
    r.mark("web")


SCENES = {f.__name__: f for f in (ultimates, upgrading, printing, disks, pointer, web)}


def main():
    if os.environ.get("FAULT"):                     # (where it stands when it hangs)
        import faulthandler
        faulthandler.dump_traceback_later(int(os.environ["FAULT"]), exit=True)
    out, names = sys.argv[1], sys.argv[2:] or list(SCENES)
    folder = "/tmp/GeoUltra"                        # (it can be seen in the window: nobody's own folder)
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    private = tempfile.mkdtemp(prefix="companion-")
    os.environ["GEOULTRA_COMPANION_SETTINGS"] = file = os.path.join(private, "settings.json")
    own = settings.Settings.load()
    own.disk_folders, own.print_folder = [folder, folder], os.path.join(folder, "prints")
    own.save()
    print("settings:", os.path.exists(file))
    shutil.copy(os.path.join(ROOT, "build", "samples", "geoultra-samples.d81"), os.path.join(folder, "samples.d81"))
    diskimage.create(os.path.join(folder, "work.dnp"), "Work", 16)
    os.makedirs(os.path.join(folder, "prints"))
    with FakeUltimate(files=stick()) as u:
        u.info.update(product="Ultimate 64-II", firmware_version="3.16", hostname=HOST)
        import tkinter as tk
        made = tk.Tk.__init__

        def larger(self, *a, **k):                  # (letters for a video on a phone)
            made(self, *a, **k)
            self.tk.call("tk", "scaling", 1.5)
            self.option_add("*cursor", "left_ptr")
            self.configure(cursor="left_ptr")
        tk.Tk.__init__ = larger
        app = window.App(u.ports)
        app.folder = folder
        import tkinter.ttk as ttk
        ttk.Style(app).configure("Treeview", rowheight=30)
        ttk.Style(app).configure("Files.Treeview", rowheight=30)
        app.update()
        app.geometry("1440x%d+0+0" % (738 - app.bar.winfo_reqheight() + 4))
        app.update()
        print("asked for", app.winfo_reqwidth(), app.winfo_reqheight(), "has", app.winfo_width(), app.winfo_height())
        r = Recorder(out)
        h = Hand(app, r)
        h.wait(1)
        try:
            for n in names:
                SCENES[n](app, h, r, u)
                h.wait(1)
        finally:
            r.mark("end")
            r.close()
        app.leave()


if __name__ == "__main__":
    main()
