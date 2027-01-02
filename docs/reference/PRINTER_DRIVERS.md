# Printer drivers on GeoUltra

For assembler programmers (ca65/ld65). The GEOS 2.0 interface is HG2G's; this page adds what GeoUltra does with it. See also [`GEOS_API_REFERENCE.md`](GEOS_API_REFERENCE.md) (the eight entries), [`DIFFERENCES.md`](DIFFERENCES.md) ("Printing") and [`src/printer/CLAUDE.md`](../../src/printer/CLAUDE.md). Nothing here is promised to stay as it is. Written with an AI from the code
(2026-12-29). To offer a driver for GeoUltra: [Submitting a driver](#submitting-a-driver).

<!-- toc -->
<ul>
<li><a href="#what-a-driver-is">What a driver is</a>
</li>
<li><a href="#what-geoultra-adds-the-print-queue">What GeoUltra adds: the print queue</a>
</li>
<li><a href="#geoultra128">GeoUltra128</a>
</li>
<li><a href="#sending-to-the-printer">Sending to the printer</a>
</li>
<li><a href="#a-minimal-driver">A minimal driver</a>
</li>
<li><a href="#build-and-install">Build and install</a>
</li>
<li><a href="#test">Test</a>
</li>
<li><a href="#submitting-a-driver">Submitting a driver</a>
<ul>
<li><a href="#before-you-start-a-driver">Before you start a driver</a></li>
<li><a href="#what-it-must-do">What it must do</a></li>
<li><a href="#tests-to-pass">Tests to pass</a></li>
<li><a href="#what-to-send">What to send</a></li>
<li><a href="#use-of-ai-and-where-the-code-comes-from">Use of AI, and where the code comes from</a></li>
<li><a href="#licence">Licence</a></li>
<li><a href="#after-that">After that</a></li>
</ul></li>
</ul>
<!-- /toc -->

## What a driver is

A GEOS file of type PRINTER, loaded at `$7900`, up to `$7F3F` (`$640` bytes, variables included). Applications load it and call a jump table of eight entries at its start. <!-- src: src/printer/epson.s:6-9; src/printer/printer.cfg:3 -->

| Address | Entry | In | Out |
| --- | --- | --- | --- |
| `$7900` | `InitForPrint`, once per document | none | none |
| `$7903` | `StartPrint`, each graphics page | `r1` work buffer, 1920 bytes | `X` = 0, or an error |
| `$7906` | `PrintBuffer`, one card row | `r0` 640 bytes, `r1`, `r2` 80 colour bytes or 0 | none |
| `$7909` | `StopPrint`, ends a page | `r0` 640-byte scratch area, `r1` | `X` = 0, or an error |
| `$790C` | `GetDimensions` | none | `X` cards across, `Y` card rows, `A` 0 (graphics and text) or `$FF` (text only) |
| `$790F` | `PrintASCII` | `r0` zero-ended ASCII string, `r1` 640 bytes | none |
| `$7912` | `StartASCII`, each text page | `r1` 640 bytes | `X` = 0, or an error |
| `$7915` | `SetNLQ`, after `StartASCII` | `r1` | none |
<!-- src: docs/reference/GEOS_API_REFERENCE.md:2358-2464 -->

- `GetDimensions` destroys nothing. The others may destroy `A`, `X`, `Y` and `r0`-`r15`; HG2G leaves `X` out of the list for `StartPrint` and `StartASCII`, which return in it. <!-- src: docs/reference/GEOS_API_REFERENCE.md:2358-2464 -->
- **Band:** 8 printer lines of 80 cards, in card order (8 bytes a card, the top row first, bit 7 the leftmost dot). A colour byte holds the ink in the high nibble, the paper in the low one. <!-- src: docs/reference/GEOS_API_REFERENCE.md:2399-2410; src/printer/epson.s:19-23 -->
- **Work buffer:** the application keeps it from the start of a page to its end. Keep state between calls in it, at its start: after ASCII printing it may be only 640 bytes. <!-- src: src/printer/epson.s:28-30 -->
- **Dimensions:** usually 80 x 94. GeoUltra's Epson and PDF drivers answer 80 x 94, the MPS driver 60 x 88. <!-- src: src/printer/CLAUDE.md:22 -->
- **The version in the file header must be 2.0 or later** (`version = "V2.0"` in the `.toml`; `$8159` "V", `$815A` the digit): geoWrite 2.x uses `StartASCII`, `PrintASCII` and `SetNLQ` only then. With a lower one it takes the driver for one of GEOS 1.x and sends draft and NLQ text to device 4 itself, past the driver and the print queue. <!-- src: geoWrite 2.1's print code, read 2026-12-30; tests/print/gwcross.py -->
- **ASCII mode** takes 80 columns by 66 lines. CR ends a line. A driver without near letter quality may make `SetNLQ` do something close (GU Epson: emphasised) or nothing. <!-- src: docs/reference/GEOS_API_REFERENCE.md:2386-2423; src/printer/epson.s:24-25 -->
- **File header:** type PRINTER (9), load address `$7900`, a sequential file. <!-- src: tools/dev/geosapp.py:53; src/printer/pdfa4.toml -->

## What GeoUltra adds: the print queue

When a PRINTER file with load address `$7900` is loaded through `GetFile`/`LdFile`, the kernal keeps a copy of it in the REU and replaces seven entries (not `GetDimensions`) with a jump into the spooler. So a driver must start with its eight 3-byte entries. <!-- src: src/kernal/spool.s:391-467; src/kernal/load.s:135 -->

**At the program's call** the spooler records the request and returns:

- Kept: the 640 bytes of a band, its 80 colour bytes, an ASCII string. Not kept: the program's work buffer and `StopPrint`'s `r0`. <!-- src: src/kernal/spool.s:590-640 -->
- A string of more than 254 characters is kept in parts: the driver gets
  several `PrintASCII` calls for it. So a call does not mean a new line. <!-- src: src/kernal/spool.s Cut; tests/spool/sp7.py -->
- `X` = 0, or `DEV_NOT_FOUND` when the call did not fit a paused queue and was dropped. Do not rely on the carry. <!-- src: src/kernal/spool.s:545-552; src/inc/spoolput.inc -->
- A full queue: the call waits while earlier records are printed. `StartPrint` waits for room for a whole page. At most 15 jobs wait. <!-- src: src/kernal/spool.s:498,525-545,1030-1055 -->

**Playback** is one record at each end of `MainLoop`, so possibly while the same or another program runs. <!-- src: src/kernal/spool.s:36-40,700-780 -->

| At a played call | Value |
| --- | --- |
| Driver | at `$7900`, restored with its own variables as the last played call left them |
| `r1` | `$6000`, the spooler's work buffer (1920 bytes), kept between calls |
| `r0` | `$6780`, the band (also at `StopPrint`, where its contents are whatever the program had there); for `PrintASCII` the string at `$6A50` |
| `r2` | `$6A00`, or 0 |
| `$6000`-`$6B4F`, `$7900`-`$7F3F` | the running program's bytes are saved and put back after |
<!-- src: src/kernal/spool.s:128-133,826-880,907-935 -->

So a driver must:

- clear `StopPrint`'s scratch area itself if it needs zeros; <!-- src: src/kernal/spool.s:826-865 -->
- not keep pointers to the program's buffers, or read the program's memory;
- use only `r0`-`r15` of the zero page, or save and restore what else it uses (the spooler saves none of it for you); <!-- src: src/kernal/spool.s:907-960 -->
- set `X` = 0 at `StartPrint`, `StartASCII` and `StopPrint` when all is well. Another value pauses the queue with that error and keeps the record to try again. <!-- src: src/kernal/spool.s:1115-1140 -->

**Errors the program sees:** not the printer's. They appear later, as "print paused". The playback checks `X` of `StartPrint`, `StartASCII` and `StopPrint`. So a driver without text pages must return an error at `StartASCII`, and one that has them `X` = 0. <!-- src: src/kernal/spool.s Play; tests/spool/sp7.py -->

**Four driver slots:** jobs with the same driver share one, with its variables as the last played call left them: set everything a document needs in `InitForPrint`. A slot that a waiting job uses is not given to another driver; only a fifth different driver, with four in use by waiting jobs, replaces one. <!-- src: src/kernal/spool.s Load; tests/spool/sp7.py -->

The queue is on by default. Its variable `spOn` exists for the tests; a program should not change it. <!-- src: src/kernal/spool.s:204-207 -->

## GeoUltra128

- The driver is the same file as on the C64. It lies in RAM block 1; a played call is made with I/O visible. <!-- src: Makefile:1289-1293; src/kernal/spool.s:883; src/inc/machine.inc:71-80 -->
- After `InitForIO` the KERNAL's entries `$FF90`-`$FFE9` can be called, as on GEOS 128. No printer driver has been tried through them yet; GeoUltra's own have serial routines of their own. <!-- src: src/kernal/kcall128.s -->
- `$D8C0`-`$DFFF` of block 1 is kept free for a printer driver, as GEOS 128's deskTop uses it. Open: whether anything on GeoUltra128 puts a driver there, or what a program that loads it from there gets (it would not pass the queue's hook). <!-- src: docs/design/C128.md:905-915; src/kernal/load.s:135 -->

## Sending to the printer

- `InitForIO` turns interrupts and sprites off, sets 1 MHz (also the U64's turbo) and, on the C64, maps the KERNAL ROM in; `DoneWithIO` undoes it. Between the two, call no GEOS routine on the C64. <!-- src: src/drivers/reudrv.s:107-170; .claude/skills/geoultra-rom-and-hardware/SKILL.md:40 -->
- **IEC device 4:** GeoUltra's Epson and MPS drivers use [`src/printer/prnserial.inc`](../../src/printer/prnserial.inc) (`Open`, `Put`, `Close`, `Hold`; define `PRN_SA` and `wb`). It works with any KERNAL ROM. `Close` returns `X` = 0 even if a byte was not taken. <!-- src: src/printer/prnserial.inc:1-40,72-135 -->
- **The Ultimate's virtual printer** answers as device 4 and writes PNG pages. The desktop sets its emulation only for the names "GU Epson FX-80" and "GU Commodore MPS"; for your own driver set it in the Ultimate's menu. <!-- src: src/desktop/prnult.s:1-12 -->
- **PDF:** "GU PDF A4" and "GU PDF Letter" write files through the file engine, with no printer. **PostScript:** GU PostScript is an application that converts geoWrite documents, not a printer driver. <!-- src: src/printer/CLAUDE.md:12-13; src/psw/CLAUDE.md:6 -->

## A minimal driver

Needed: the eight entries, `GetDimensions`, the page calls with `X`, and code that reaches the device. This skeleton prints text only. **It was assembled with ca65/ld65 (451 bytes) and packed with `geosapp.py`, but not run.** It sends ASCII unchanged; a Commodore-mode printer may swap upper and lower case. Because it refuses `StartPrint`, a graphics job under the queue pauses it.

```
; mini.s: a text-only GEOS printer driver for device 4. A sketch.
        .include "geos.inc"

PRN_SA  = $67                   ; SECOND: channel 7 (mixed case on a CBM printer)
wb      = r4                    ; prnserial.inc wants this name (Work)
str     = r3

        .segment "CODE"
        jmp InitForPrint        ; $7900
        jmp StartPrint          ; $7903
        jmp PrintBuffer         ; $7906
        jmp StopPrint           ; $7909
        jmp GetDimensions       ; $790C
        jmp PrintASCII          ; $790F
        jmp StartASCII          ; $7912
        jmp SetNLQ              ; $7915

GetDimensions:                  ; X cards across, Y card rows
        ldx #80
        ldy #94
        lda #$FF                ; HG2G: text only
InitForPrint:
SetNLQ: rts

StartPrint:                     ; no graphics: an error
        ldx #DEV_NOT_FOUND
        sec
PrintBuffer:
        rts

StartASCII:                     ; X = 0 when the printer answers
        jsr Open
        bcs Done
        jmp Close

StopPrint:                      ; end the page
        jsr Open
        bcs Done
        lda #$0C                ; form feed
        jsr Put
        jmp Close

PrintASCII:                     ; r0: a zero-ended string
        lda r0L 
        sta str
        lda r0H
        sta str+1
        jsr Open
        bcs Done
@next:  ldy #0
        lda (str),y
        beq @end
        jsr Put                 ; no ASCII to PETSCII step here
        inc str
        bne @next
        inc str+1
        bne @next
@end:   jmp Close
Done:   rts
        .include "prnserial.inc"
```

## Build and install

`mini.toml`:

```
[file]
name  = "Mini Text"
type  = "PRINTER"
class = "Mini Text"
version = "V2.0"        # below 2.0 geoWrite prints its text pages past the driver
load  = 0x7900
```

From the source tree: <!-- src: Makefile:1289-1293 -->

    ca65 -g -I src/inc -I src/printer -o mini.o mini.s
    ld65 -C src/printer/printer.cfg -m mini.map -Ln mini.lbl -o mini.bin mini.o
    python3 tools/dev/geosapp.py mini.toml mini.bin mini.cvt

ld65 stops if the driver exceeds `$640` bytes. Put the CVT on a disk as in [`DEVELOPER_GUIDE.md`](DEVELOPER_GUIDE.md#building).

**Choose it:** open the driver on the desktop (or "use as printer"); the desktop stores its name in `PrntFilename` and as `[desktop] printer=` in `SETTINGS.INI`. Settings' Printing page offers only GeoUltra's four. <!-- src: src/desktop/open.s:80-83; src/desktop/inifile.s:767-786; src/settings/pprint.s:1-12 -->
Keep it on the disk the program prints from: `FindFile` looks there and in the parent folders; drive E holds only GeoUltra's. <!-- src: src/kernal/rootmerge.s:231; docs/reference/DIFFERENCES.md:56 -->

## Test

1. Call the entries from a small caller first, then from an application. [`tests/print/epcall.s`](../../tests/print/epcall.s) is a model; it runs from `$0340`. <!-- src: tests/print/epcall.s:1-12 -->
2. Test direct and queued. Queued, the job prints only once your program returns to `MainLoop` (or the queue fills). <!-- src: src/kernal/spool.s:36-40; tests/print/epcall.s -->
3. [`tests/spool/logdrv.s`](../../tests/spool/logdrv.s) with `sp3.py` shows how the queue calls a driver. <!-- src: tests/spool/sp3.py:1-15 -->
4. VICE can write what device 4 receives to a file: `tests/print/ep1.py` passes `-devicebackend4 1 -busdevice4 -pr4drv raw -pr4output text -pr4txtdev 1 -prtxtdev2 FILE` through `APPRUN_VICE_ARGS`. This works for GeoUltra's serial routines; the skeleton was not tried with it. <!-- src: tests/print/ep1.py:120-128; tools/dev/harness/apprun.py:23 -->
5. GeoUltra's own tests: `make test-print`. On hardware, also with the printer switched off: the queue must pause and resume. <!-- src: Makefile:1328; src/kernal/spool.s:1115-1140 -->

## Submitting a driver

What a printer driver needs before it can become part of GeoUltra. The general rules are in [`CONTRIBUTING.md`](../../CONTRIBUTING.md).

The eight entries at `$7900` are GEOS 2.0's and stay as they are. How the print queue calls them may still change in details; such a
change is listed in the [changelog](../CHANGELOG.md). Drivers for input devices and real drives: please wait until their interface is
fixed ([`DRIVERS.md`](../design/DRIVERS.md)).

You do not have to submit a driver: anybody can install one from a disk, so you can also publish it yourself.

### Before you start a driver

1. **Open an issue** with the printer's name, how it is connected, and what the driver should do that GeoUltra's own four do
   not. Where an accepted driver goes (with GeoUltra on drive E, or as a separate file) is agreed there: room on drive E is limited.
2. **Have the printer**, or somebody who tests with it. An emulated printer alone is enough only for a driver that is made for that
   emulation.
3. Look at GeoUltra's own: [`epson.s`](../../src/printer/epson.s) and [`mps.s`](../../src/printer/mps.s), with
   [`prnserial.inc`](../../src/printer/prnserial.inc) for device 4.

### What it must do

- Be **one file** for the C64 and the C128, loaded at `$7900`, up to `$7F3F`, its variables included.
- Start with the **eight entries** in their order, and keep to what each may destroy ([What a driver is](#what-a-driver-is)).
- Have **version 2.0 or later** in its file header, or geoWrite sends draft and near letter quality text past it.
- Return `X` = 0 from `StartPrint`, `StartASCII` and `StopPrint` when all is well, and an error when the printer does not answer. It must
  never wait for a printer without a time limit.
- Work **from the print queue**, by the rules in [What GeoUltra adds](#what-geoultra-adds-the-print-queue).
- Leave interrupts, the processor port, the sprites and the speed as it found them: `InitForIO` and `DoneWithIO` around each transfer.
- Carry a **name of its own**, at most 16 characters, without "GU": that is for GeoUltra's own.

### Tests to pass

Say for each one: passed, failed, or not done and why. An honest "not done" is fine; a test that was not run and is reported as
passed is not.

**Needed for every driver**

| # | Test | Passed when |
| --- | --- | --- |
| 1 | Build it with the commands of [Build and install](#build-and-install) | no errors or warnings; it ends at `$7F3F` or before (the map file) |
| 2 | geoPaint: a page with lines along all four edges, thin diagonals, a circle and a black area | nothing missing or doubled, no gaps between the bands, the circle is round |
| 3 | geoWrite: two pages or more, high quality | each page on its own sheet, the margins right |
| 4 | geoWrite: the same in draft and in near letter quality | readable text, or a clear error if the driver has no text pages |
| 5 | Two documents, one after the other, without a restart | the second one starts on a fresh page with nothing left from the first |
| 6 | The print queue: print, then go on working in the program | the program stays usable, the print is the same |
| 7 | The printer switched off | the queue pauses with a message; once it is on again, the print can go on |
| 8 | A page with text and empty areas, compared with one of GeoUltra's own drivers | the same content in the same place |

**Needed when it applies**

| # | For | Test | Passed when |
| --- | --- | --- | --- |
| 9 | Colour | a geoPaint picture with all sixteen colours | each is recognisable, text stays black |
| 10 | Its own code for the bus | JiffyDOS and the standard ROM; on an Ultimate 64 also with turbo on | the same print each time |
| 11 | More than one paper size or resolution | test 2 with each | as test 2 |

**Good to have**

- GeoUltra128, in 40 and in 80 columns. If you cannot test it, say so, and the release notes will too.
- The same driver on GEOS 2.0: it uses the same interface there.
- An automated test like [`tests/print/ep1.py`](../../tests/print/ep1.py): it prints known dots to an emulated printer and compares what arrives
  dot for dot.

If you changed anything of GeoUltra's own (not only added files), `make test-print` and the other tests of
[`CONTRIBUTING.md`](../../CONTRIBUTING.md), section 5, must pass as well.

### What to send

A pull request, or if you do not work with Git, an issue with the files attached:

- the **source** (ca65) and its `.toml`, with a comment at the top: what it is for, who wrote it, sources used;
- the **test results**, by the numbers above, with the printer's model, how it is connected, the computer, the Ultimate with its firmware
  version, and the GeoUltra version;
- **photos or scans** of tests 2, 3 and 4 (and 9), or the PNG pages of the Ultimate's virtual printer;
- a few lines for the **manual**: which printers, which settings on the printer, known limits.

A copy of this list for the pull request:

```
Driver:
Printer(s) tested, connection:
Computer, Ultimate, firmware:
GeoUltra version:
Tests 1-8:
Tests 9-11 (or: does not apply):
Not tested:
Use of AI:
```

### Use of AI, and where the code comes from

**Drivers written with an AI are welcome.** [`CONTRIBUTING.md`](../../CONTRIBUTING.md), sections 2 and 7, applies:

- Say which tool wrote what, also in the commits (`Co-Authored-By:`).
- You answer for every line: understand it, and test it on the printer yourself. An AI can write a driver that looks right and prints
  nothing.
- **No code from GEOS's own printer drivers**, or from other non-free ones, neither copied by you nor given to an AI to rewrite. Use the
  printer's manual, HG2G and GeoUltra's sources, and name them in a comment.

### Licence

A submitted driver is published under GeoUltra's licence, the GNU GPL version 3, with your name in its source. Each commit needs your sign-off
(`git commit -s`; [`CONTRIBUTING.md`](../../CONTRIBUTING.md), section 9). `prnserial.inc` is under the same licence, which also matters for a driver you
publish yourself with it in.

### After that

The driver is read and tried here as far as the hardware allows. Somebody has to be reachable for questions about a printer that is not
here: a driver that breaks and that nobody can test may be taken out again. Releases name who wrote it and with which printers it was tested.
