# GeoUltra roadmap

What is planned, what is being looked into, and what is known not to
work yet. Please check this list before opening an issue: if your idea or
problem is here, a comment on the linked issue helps more than a new one.
Anything not listed is welcome as a new issue
(see [CONTRIBUTING.md](../CONTRIBUTING.md)).

This is a plan, not a promise: there are no dates, and the order can
change. The details and the reasons behind each item are in the design
record, [docs/design/DESIGN.md](design/DESIGN.md).

## Fixed in 0.9.1 Beta 2 (released 2026-12-04)

[Release notes and download](https://github.com/xahmol/geoultra/releases/tag/v0.9.1-beta2).

- Double click at 1 MHz (Ultimate II+ or turbo off) ([#7](https://github.com/xahmol/geoultra/issues/7))
- Much faster screen drawing at 1 MHz: text, rectangles, file list clicks (first part of [#12](https://github.com/xahmol/geoultra/issues/12))
- geoPaint's scroll tool ([#5](https://github.com/xahmol/geoultra/issues/5))
- 1351 mouse: pointer jumping to the other screen edge on a fast move ([#4](https://github.com/xahmol/geoultra/issues/4))
- File box: drive letters working when the list is empty ([#3](https://github.com/xahmol/geoultra/issues/3))
- Calendar (DeskPack): month title ([#8](https://github.com/xahmol/geoultra/issues/8))
- Year 2000: Berkeley's programs (geoWrite, geoMerge, geoPublish, geoLaser, geoPubLaser) and Calendar show 2026, not 1926; corrected in memory only ([#10](https://github.com/xahmol/geoultra/issues/10))
- Fonts and desk accessories found in every folder above the current one, not only in the root
- Colour in GU PDF: geoPaint pictures printed with their ink and background colours (in geoPaint's colour mode)
- Text clipped at the margins (geoPublish columns) ([#1](https://github.com/xahmol/geoultra/issues/1))
- The repository can be cloned on Windows ([#2](https://github.com/xahmol/geoultra/issues/2))
- A USB stick in the Ultimate's internal port (`/USB2`) found and shown ([#14](https://github.com/xahmol/geoultra/issues/14))
- Copying onto a device's root (for example a file from the SD card onto `usb0` in the sidebar) works; a copy that would lose a long name is refused before anything is deleted
- GU PDF: a black and white geoPaint picture prints on white again, not on the screen's grey
- Two panes: a file dropped on a folder in the other pane goes into that folder (it went into the other pane's own folder)

## In progress

- Speed at 1 MHz: the rest of the desktop and the kernal measured action by action, and every unnecessary redraw removed ([#12](https://github.com/xahmol/geoultra/issues/12))

## Planned

Before 1.0 (the Ultimate 64 family: Ultimate 64, Ultimate 64 Elite,
C64 Ultimate; and a C64 with an Ultimate II+ or II+L). A Beta 3 comes
first, with the fixes found since Beta 2, the new upgrade path and the
Ultimate II+ basics, so testers can try them before 1.0:

- The Ultimate II+ and II+L on a C64: most of the work is done (the speed
  at 1 MHz, [#12](https://github.com/xahmol/geoultra/issues/12)); still to
  do: the start and the settings without the U64's turbo and palette,
  the cartridge and the REU as the II+ offers them, and tests on a real
  II+ and II+L

- `gufetch`: a gush command showing the system, memory, drives, session and network at a glance
- Settings: room for more pages, and a Compatibility page (the year-2000 correction, the protection bypass)
- `ifconfig` in gush: every network interface the Ultimate has (wired and WiFi on the Ultimate 64 Elite II, WiFi on the II+L), a disabled one shown as such ([#6](https://github.com/xahmol/geoultra/issues/6))
- Validate for a disk from the desktop ([#11](https://github.com/xahmol/geoultra/issues/11))
- Copying files with long names (more than 8.3) between two places on the Ultimate: the Ultimate's own COPY shortens them, so GeoUltra refuses such copies for now; the file engine to copy them itself
- USB sticks: removing one safely from GeoUltra, a retry when writing back to a removed stick fails, a choice of the home device
- All of the Ultimate's devices from its root listing instead of a fixed list (usb0-usb2, sd): any device name in paths, the desktop's sidebar and gush showing what the Ultimate lists (also network links), the home folder searched in a fixed order (USB sticks, SD, then others; never Temp)
- The technical reference and the developer guide completed

After 1.0:

- The C128
- Epson printing: a choice between true proportions (80 dpi) and the page height GEOS 2.0 prints
- GU PDF colour options: as on screen (default), ink on white paper, or black and white
- Wheels compatibility: programs that need Wheels' own extensions (Todd Elliott's geoPublish upgrade, DotView)
- PostScript printing from geoPublish
- Text and PostScript files that keep a GEOS header link (Wrong Is Write's output) copied to the Ultimate as plain files, and a way to make such a file plain on its drive
- More programs tested: geoProgrammer 2.1 (assembler, linker, debugger), Wrong Is Write, programs built with Bo Zimmerman's geoModules, Bruce Thomas's GEOS games collection (104 games on five D81s), the Ultimate GEOS boot set's 1541U RTC and M64DBL (right button double-clicks)
- Network programs, smallest first: fetching a file from a web address, a plain text editor for the Ultimate's files, a calendar desk accessory, a music desk accessory (Ultimate 64), GUlliver (Gopher first, later simple web sites such as FrogFind), a BBS terminal (PETSCII and ANSI; X-Modem behaviour from Bo Zimmerman's geoModules as a reference, read only)
- Own colour sample pictures and a geoPublish sample document (the document format, as far as known: [GEOPUBLISH_FORMAT.md](reference/GEOPUBLISH_FORMAT.md))

## Being looked into

- BlackJack from DeskPack Plus: no cards drawn ([#9](https://github.com/xahmol/geoultra/issues/9))
- Programs patched for MegaPatch 3 that use its kernal extensions ([#13](https://github.com/xahmol/geoultra/issues/13))
- The pointer chosen in the Preference Manager: fixed (the picture from msePicPtr, as GEOS 2.0), waiting for a hand test ([#15](https://github.com/xahmol/geoultra/issues/15))
- Opening a geoPaint document by double-clicking it starts geoPaint without the document: fixed, waiting for a hand test ([#16](https://github.com/xahmol/geoultra/issues/16))
- geoWrite's close not responding after a document was closed ([#17](https://github.com/xahmol/geoultra/issues/17))
- A dialog box does not clear the colours below it (the desktop's coloured headings show through): fixed for the kernal's own boxes (System error, mount a disk with a desktop), waiting for a hand test ([#18](https://github.com/xahmol/geoultra/issues/18))
- Changing drive and reading a long file list at 1 MHz still slow; an hourglass pointer while the system is busy: the hourglass now until the list is drawn, the speed round next ([#20](https://github.com/xahmol/geoultra/issues/20))
- Themes: programs that do not follow the theme (geoPaint, for example) still get its palette; they should get the standard palette: fixed (programs, desk accessories and task switches from the task list), waiting for a hand test; C= + RUN/STOP from the desktop still keeps the theme's palette ([#19](https://github.com/xahmol/geoultra/issues/19))
- GU PDF: the file is complete only some time after the print dialog closes, when gupdf.tmp is gone: now in the manual ([#21](https://github.com/xahmol/geoultra/issues/21))
- Copies within the Ultimate of files with names longer than 8.3: refused now, to be done by GeoUltra's file engine ([#22](https://github.com/xahmol/geoultra/issues/22))

## Known limitations

- GEOS 2.0's own deskTop does not list drive E's desk accessories in its geos menu; GeoUltra's desktop and applications such as geoWrite do.
- After the year-2000 correction a program adds 2000 to every two-digit year, so an old file's date from 1988 shows as 2088 (as with Werner Weicht's patches). It can be switched off with `y2k=off` in the `[system]` section of SETTINGS.INI.
- With JiffyDOS as the Ultimate's kernal ROM, a BASIC program started from GeoUltra may need RUN typed by hand.
- GEOS has many versions, add-ons and patched programs; GeoUltra aims to run existing GEOS 2.0 applications, but not every program has been tried. Reports of what works and what does not are very welcome.
