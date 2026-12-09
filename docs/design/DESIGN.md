# GeoUltra: design decisions

> **Design record.** This document records how a part of GeoUltra was
> decided and planned; parts describe plans that changed later. The
> manuals (docs/manuals/) describe GeoUltra as it is.

2026-10-28, Xander Mol (with Claude). Supersedes the route and phase
recommendations in [`FEASIBILITY.md`](FEASIBILITY.md), which stays as the
background analysis.

## Decisions

| Topic | Decision |
| --- | --- |
| Route | Free-standing clean-room kernal from the start; no hybrid/patch release. The user's GEOS 2.0 is only the test oracle. |
| Target order | Ultimate 64 family first (U64, Elite, C64 Ultimate): turbo and palette from the start. Then a C64 with an Ultimate II+ (same `.crt`, no turbo/palette), then the C128 with an Ultimate II+ |
| Clean-room rule | mist64/geos and area6510 (MP3, GDOS64) sources may be read to answer behaviour questions; no code, tables or structure are copied, and a comment credits the source wherever behaviour was derived from it |
| C64 boot medium | Protovision Megabyter cartridge (CRT type 86), image at most 1 MiB, so the same `.crt` runs in VICE 3.10 and on the Ultimate |
| C128 boot medium | Separate Ultimate C128 cartridge (CRT "C128 CARTRIDGE", type 1 subtype 2) |
| Kernal, drivers, desktop | All in assembler (ca65/ld65); the desktop is new, not a deskTop/TopDesk patch |
| REU | 16 MB required |
| Swapping | Desk accessory swap, task switcher, print spooler and clipboard all in the REU |
| Mounting | Whole images in the REU now; data structures ready for a later track-cache mode |
| `ramExpSize` | Configurable: by default a small legacy size (bank 0 plus a sandbox old applications may use freely; the rest is invisible to them), a desktop setting reports 255 banks. Default legacy size 512 KB (8 banks: bank 0 plus a 7-bank sandbox) |
| Extended API | A second, GEOS-style jump table (one entry per routine, r-registers in and out) at a fixed published address, found through a `GU` signature in the info area |
| Turbo | Maximum speed, with a per-application list (by permanent name string) of programs that need 1 MHz, and 1 MHz automatically around IEC transfers |
| Image protection | Before the first write-back after a mount, the image is copied once into `GEOULTRA/BACKUP/` under its own name (the firmware's copy command takes a destination folder and keeps the name, so `<name>.bak` beside the image is not possible with it; an older copy of that name is replaced); after that changed runs are written in place. Central folder confirmed by the user (2026-10-29) |
| Write-back | Automatic: changed runs a few seconds after the last write (from MainLoop, never inside a disk call), and on unmount, `EnterDeskTop`, `ToBasic` and reset recovery |
| Home folder | `GEOULTRA` folder for settings, mount list, backups and task state, searched on `/Usb0`, `/Usb1`, `/SD` in that order (first found wins; created on the first device present) |
| Mount dialogue | A file browser on the Ultimate file system (UCI directory commands) mounts an image into drive A-D, unmounts (with write-back) and creates new images. Reachable from the new desktop, from inside any application as a desk accessory (`geoMount`, so every application's GEOS menu offers it) and by a hot key checked in the IRQ like the task switcher. A mount on the drive an application is using behaves like a disk change on real GEOS: the application sees the new disk at its next `OpenDisk`. Formats: D64 (35 and 40 tracks), D71, D81, DNP; G64 (GCR, confirmed) is decoded to blocks at mount time (read-only first; writing back would need re-encoding) |
| System drive | (User, 2026-10-29.) A read-only drive with GeoUltra's own GEOS files (desk accessories such as GU Folder and the settings DA, fonts, drivers, tools), built by our own tools into the cartridge image and copied to the REU at boot (banks 2-17, "ROM mirror"). It is drive **E** (device 12; since 2026-11-06 a native image with folders, `/e/bin` for gush's commands, shown by the file engine in a free drive slot when a path names it, user's decisions), outside A-D: GEOS 2.0's variables and existing applications know only A-D, so applications never get E as their drive and all four letters stay free for the user's images; GeoUltra's kernal and the new desktop use it ("E: System"), the kernal switching to it only briefly and invisibly. **Merging**: when an application lists desk accessories or fonts (`FindFTypes` for `DESK_ACC` or `FONT`), the kernal adds those of drive E to the list, and loading one that is not on the application's drive falls back to E, so every application's geos menu and font menu offer them. **The drive's root folder too** (user, 2026-11-04, built): applications in a folder of a native drive also get the root folder's desk accessories and fonts, before drive E's; **since 2026-12-02 every folder above** (the user's choice: a geoPublish in Publishing/MegaPatch did not find fonts in Publishing): the parents in turn up to the root, each folder header's parent link at $22/$23 (rootmerge.s, module 17; tests/drives/folders.py). **Built (2026-10-29)**: E's blocks show as tracks 221-255 of every drive (the image relocated at build time), so applications that keep track/sector pairs (geoWrite's fonts) read them too; checked in VICE with GU Folder and a test font in geoWrite 2.0 (ARCHITECTURE "System drive"). Not on native drives with more than 220 tracks |
| Directories | Approved by the user 2026-10-29 (design with mock-ups: https://claude.ai/artifact/LuumH5NBYSykn74ByyJYA8 (private Claude page)). **On disk**: native (DNP) drives get CMD native subdirectories (CBM type DIR entries with their own header and directory chain, as CMD HD/RAMLink, MegaPatch3, Wheels and GDOS64 write them), created, entered, renamed, moved and deleted (with contents after a confirmation); 1581 images: CBM DOS partitions that meet the sub-directory rules (whole tracks, at least 120 blocks, track 40 outside) act as folders, also nested, created (size rounded to tracks), entered and deleted (built 2026-11-04 and checked against the real 1581 DOS: entering, leaving, using, creating with a size in tracks, deleting when empty); 1541/1571 stay flat. **Long names** on top: the normal 16-character names stay (a valid disk for every system and application); GeoUltra keeps long names (up to 60 characters, mixed case) in one file per folder, `GU.LONGNAMES` (USR, sequential: per file its directory block and slot, short name and long name), short names made from the long name (first 13 characters, then `~1`, `~2` to stay unique), entries whose short name changed elsewhere repaired; the desktop hides the file; a setting per drive switches long names off. The 18-page directory limit stays for 1541/1581, native folders allow more. **Kernal**: a current folder or partition per drive; `OpenDisk`, `Get/PutDirHead`, the BAM, directory, file and VLIR routines work inside it, so existing applications see it as the whole disk; a change behaves like a disk change (noticed at the next `OpenDisk`); kept in a hibernated session and per task; extended jump table: `GetCurDir`, `SetCurDir`, `DirUp`, `MakeDir`, `RemoveDir`, `GetLongName`, `SetLongName`, `MoveFile` (re-link within a drive). **Existing applications** reach other folders three ways: the `GU Folder` desk accessory (each drive's current folder, links to the mount dialogue), folders listed in `DBGETFILES` (`..` and `/name` before the files; choosing one enters it, only real file names go back to the application; on by default, a setting turns the listing off for an application), and keys in file dialogs (RETURN on a folder enters, DEL goes up). **Ultimate file system**: a full file manager in the desktop (browse USB/SD in the same views and two panes; copy, move, rename, delete with confirmation, new folder; mount into A-D, unmount with write-back, create D64/D71/D81/DNP images; GEOS files leave as `.cvt` and come back as GEOS files, other files plain, folders recursively; mounted images cannot be moved, renamed or deleted). Build order: native folders and the current folder in kernal and driver with the extended jump table, then 1581 partitions; `DBGETFILES` with folders and keys, GU Folder; desktop core with the modern view, the Ultimate file manager and the mount dialogue; long names; classic view |
| Desktop | New, own design (user, 2026-10-29, replacing the earlier Workbench-style idea; mock-ups: https://claude.ai/artifact/2yrZuKGyDceuaFJ2Do4gsq (private Claude page)). One core (drives, directories, sorting, copy, move, delete, rename, mount, starting applications, task bar, hibernation) with interchangeable views, each a VLIR record of the desktop application loaded on demand. **Modern** (default): GEOS menu bar and conventions kept (geos menu with desk accessories, file / view menus); sidebar with drives A-D, Ultimate folders and recent documents; the current directory in a list; an action strip for the selection; a task bar with running applications and Suspend. Views of the list, switched with a key or the view menu: list (names), detailed (name, type, size, date; sortable), icons (from the GEOS file headers). Two panes as an option (key or `view > two panes`) for copying and moving between drives and directories. **Classic** (a setting, `desktop > style`, also by key): GEOS 2.0-like notepad with pages and icons, drive icons on the right, on the same core. Overlapping windows (TopDesk style): possibly later, only on demand. Stays a normal GEOS application towards the kernal (`EnterDeskTop` starts it) **Order and first milestone (user, 2026-11-06):** after gush step 3, first the file engine's read-only drive E by path (`/e`: listing, stat, read, copy from it; programs and gush's external commands found in `/e/bin`), then the desktop. Milestone 1: the Modern view with the list view only: menu bar (geos menu with the desk accessories, file, view), sidebar with drives A-D, E and the Ultimate's roots, the current folder as a list of names; open or start, copy, move, delete, rename, new folder, all through the file engine. The Ultimate's file system is a full peer of the drives (browse, copy to and from with CVT as in gush, delete, rename, folders; a disk image opened mounts it, asking for the drive). No task bar yet (room kept in the layout; it comes with the task switcher). While it was built the new desktop was opt-in (`SETTINGS.INI` `[system] desktop=geoultra`); since 2026-11-11 (user) it is the default and the cold start ends in it, `desktop=geos` brings back GEOS 2.0's deskTop. The detailed and icon views, two panes and the Classic style follow as their own steps **Details (user, 2026-11-06, second design round):** the list in GeoUltra's own system font with columns at fixed pixel positions (name, type, size, date; long names clipped at their column); copying and moving by copy or cut, then paste in the destination (the same later in two panes); the sidebar holds drives A-D, drive E, the Ultimate's roots, favourite folders (kept in `SETTINGS.INI`) and recent documents; keys: cursor up and down move the selection, SHIFT extends it, RETURN opens, cursor left goes up a folder, DEL deletes (asking), and the menus carry GEOS-style C= shortcuts (C=C copy, C=X cut, C=V paste, C=R rename, C=N new folder, C=Q quit) |
| Mouse pointer | Several pointer designs to choose from (user, 2026-10-30, for the roadmap): a set of own sprite shapes (classic arrow and others) chosen on the settings card (desktop page) and in SETTINGS.INI, applied at boot and when changed; applications that set their own pointer keep doing so. Designs and details to work out (phase 3, with the settings application) |
| Shell: gush | (User, 2026-11-04: name and roadmap.) **gush**, the GeoUltra shell: a command-line terminal with Linux-like syntax, inspired by Maurice Randall's geoShell (GEOS 64/128 and Wheels, 1992/2000; its own syntax, resident and loadable "transient" commands) but not a copy of it. One tree for everything: the GEOS drives and the Ultimate's file system (`/a/Writing`, `/e`, `/usb0/Geos`), `cp` between them converting GEOS files to and from CVT. Commands: `ls` (`-l`), `cd`, `pwd`, `cp`, `mv`, `rm`, `mkdir`, `rmdir`, `cat`/`more`, `df`, `find`, starting programs by name along a `PATH`; Ultimate: `mount`/`umount`, `free` (REU), `turbo`, `date`/`ntp`, `reboot`, later network (`wget`). External commands as GEOS files in `/e/bin` with a documented interface. A text console with line editing and history (narrow font, about 53 columns on 40-column screens). In assembler (ca65), like the other core applications (decision 2026-11-04, "Languages"). **Scripting** (user, 2026-11-04): scripts are text files (on GEOS drives or the Ultimate's file system), started by name or with `source`, plus a startup script; variables (`NAME=value`, `$NAME`, an environment with `PATH`), script arguments (`$1`-`$9`, `$#`) and the exit status `$?`; `if`/`then`/`else`/`fi`, `for`/`while` loops, `test`/`[ ]` (file exists, string and number comparisons), comments, `echo` and `read`; redirection into files (`>`, `>>`), pipes later (through temporary files in the REU). Steps: (1) core: console, parser, about 15 file commands on GEOS drives, starting programs; (2) the Ultimate file system, CVT conversion, mount and system commands; (3) scripting as above, external commands, network. Built on the file-manager engine that the desktop uses too (a shared library); gush is that engine's first user, before the graphical file manager (cheaper to build and test with scripted commands). Phase 3 |
| gush and file engine decisions | (User, 2026-11-04, design questions.) **Paths:** one tree with drive letters at the root: `/a`-`/d` the GEOS drives, `/e` the system drive, `/usb0`, `/usb1`, `/sd` the Ultimate's file system. **Names:** exact and case-sensitive, `*` and `?` wildcards, quotes or backslash for spaces. **Copying:** GEOS files to the Ultimate's file system become `.cvt` automatically and convert back when copied to a GEOS drive; plain SEQ/PRG copied as they are. **Safety:** every delete and overwrite asks, unless `-f`. **Engine interface:** path-string calls for whole-file operations (stat, directory listing, copy, move, delete, mkdir, mount) and handles for streams (`cat`, redirection, later pipes). **Build order:** the engine first, as its own deliverable with its own test suite (VICE and U64 scripts like the conformance harness), then gush on it, then the desktop. **gush form:** a full-screen GEOS application first, a smaller desk-accessory version later. **Console:** about 53 columns with an own 6-pixel font; line editor with cursor keys and history, completion (on a key the C64 has, e.g. `<-`), Emacs keys (CTRL+A/E/K/U, CTRL+C). **Settings:** `gushrc` (startup script) and `gush_history` in the GEOULTRA folder. **Starting applications:** by name, replacing gush as the desktop does (`geoWrite letter` opens the document); with the task switcher gush stays as a task. **Step 1** includes the Ultimate's file system (`ls`, `cd`, raw `cp` on `/usb0` etc.); CVT, mount and system commands in step 2, scripting, external commands and network in step 3. **gush step 1 design** (user, 2026-11-04): docs/design/GUSH.md (own 6x8 font, status line, started by a boot setting and from GU Folder, later from GeoUltra's desktop menu and a button). **Long names before gush** (user, 2026-11-04): long names in the kernal's files and the engine come right after engine step E3, so that gush, CVT and the engine's interface are made once for them; the desktop, `DBGETFILES` and GU Folder parts keep their place (docs/design/FILE_ENGINE.md, "Long names") |
| gush step 2 and engine E4 decisions | (User, 2026-11-05, design questions.) CVT automatic both ways with `cp -R` for raw; `mount`/`umount` like the mount dialogue (write-back, `MOUNTS.INI` updated, the drive's type follows the image, not for gush's own drive or drive E); `mkimg` for d64/d71/d81/dnp; `free`, `turbo` (session, `-s` saves), `date`; NTP (2026-11-05, replacing "no ntp"): one kernal module from GeoUTime's logic, a boot step when `SETTINGS.INI` `[time] ntp=` is set and `ntp` in gush; a mouse click places gush's cursor, `reboot` (`-u` the Ultimate); `cat` on an Ultimate `.cvt` as on GEOS drives. Details: docs/design/GUSH.md "Step 2" |
| gush step 3 decisions | (User, 2026-11-05, design questions.) POSIX sh subset for scripts; external commands as loadable modules in gush's memory with a table of gush routines; PATH `/e/bin`, then GEOULTRA/bin; `>`, `>>`, `<` for all output and pipes through an REU temporary file, both in step 3; completion on the `<-` key; 100 history lines in GEOULTRA/gush_history; `wget`, `ifconfig`, `ping`/`host`; FTP/HTTP server on the roadmap. Details: docs/design/GUSH.md "Step 3" |
| Languages | (User, 2026-11-04.) Kernal, drivers and the core OS applications (desktop, gush, file manager, settings, mount dialogue, GU Folder) in assembler (ca65/ld65). The file engine they share (paths over the GEOS drives and the Ultimate's file system, CVT conversion, copying, mounting) is a kernal extension: overlay modules in the REU reached through the extension jump table, so it costs none of an application's memory and third-party applications can use it. C (Oscar64 with geos-oscar64) only for other tools and tests. Reasons: size above all (C code 1.5-3 times larger, about 23 KB of application memory), speed on 1 MHz machines (the Ultimate II+ target), and no C runtime or compiler quirks (zero page shared with GEOS, REU DMA buffers that needed `volatile`, the Oscar64 fast-call patch) |
| Printing | Native support for the Ultimate's virtual printer (the IEC printer emulation, device 4, rendered to PNG on the Ultimate file system): an own GeoUltra driver in Epson FX-80 mode, default when the virtual printer is enabled; the print spooler in the REU feeds every driver. Print to file in a print folder in GEOULTRA: PDF with one 1-bit page image per page (own PDF writer in the driver), and PostScript the GEOS way (corrected 2026-11-15 from the user's pointer to lyonlabs.lillianskinner.ca, "GEOS on request"): not a printer driver's stream but the geoLaser programs (geoLaser for geoWrite documents, geoPubLaser for geoPublish; both on the user's disks with the LW fonts), which read the document and write a CBM SEQ file `PS.…` on drive A or B; on GeoUltra that file is already on the Ultimate's file system (the drives are images), so the work is: geoLaser and geoPubLaser checked on GeoUltra, and `PS.*` files easy to pick up (copied out of the image to the print folder, pushed to the PC receiver). **Verified 2026-11-15 (VICE):** the lyonlabs geoLasrDiskA (Berkeley's GEOLASER V2.1 with a patch of about 600 bytes that writes the output as a SEQ file through SetDevice, SetNextFree, PutBlock, GetFreeDirBlk and PutDirHead instead of the serial port; the drive a single byte) runs on GeoUltra: a document on drive B (1581 image) gave `PS.ReadMe 1581` (52 KB, one page) on drive A (1541 image), which ps2pdf turns into a correct PDF. geoLaser ignores `dataFileName` (it always asks through its own file selector) and keeps the two drives' BAMs itself when they differ (curDirHead, dir2Head, the 1581's $9C80): a native output drive other than the document's is untested. **Decided (the user, 2026-11-15):** keep this route too, with (1) the desktop picking up new `PS.*` files on drives A and B after geoLaser ends (moved to the print folder as `.ps`, deleted from the image, pushed to the PC receiver when set) and (2) "make PostScript with geoLaser": the user's own geoLaser started for a document, which a one-time kernal hook pre-selects in the next DBGETFILES box (geoLaser cannot be shipped: Berkeley's; the user's copy). Still to test: LW fonts (real text), several pages, a native output drive, geoPubLaser, the U64. **Decided (the user, 2026-11-19, with GU PostScript working):** of this route only the pickup stays, the files moved; no "make PostScript with geoLaser" item. **Done (2026-11-19):** src/desktop/pickup.s (overlay 9, at the desktop's first tick with the CVT font import): each CBM SEQ file "PS.<name>" in the root of drives A-D is copied raw to GEOULTRA/print/<name>.ps (an older one replaced) and deleted from the image, and a note says so; four a drive per start, the rest at the next. Test tests/print/pickupu64.py (U64: the bytes on the stick the same, the file gone from the image, the user's files put back). Found on the way: fontact.s's two FE_COPY calls left r3 (the progress routine) as it happened to be; 0 now. Network push of finished jobs (firmware 3.15 network commands): HTTP upload to a GeoUltra receiver script on the PC (Python, in this repo) by default, which stores the jobs and runs `ps2pdf` on PostScript ones (real-text PDFs, LW fonts as outlines), or FTP upload to any server as the alternative; address, port and method in the settings. Real text directly in a C64-made PDF is not planned (a printer driver only sees pixel bands; PostScript to PDF needs an interpreter). **The virtual printer drivers (the user, 2026-11-16):** the Ultimate's printer emulation (firmware 3.15: Commodore MPS by default, Epson FX-80/JX-80, IBM; the emulation only in its menu: the C64 cannot set it, and the REST API is not reachable from UCI) gets two drivers of our own on drive E: **GU Epson FX-80** and **GU Commodore MPS**; Settings' printing page says which one matches the Ultimate's emulation setting. GU Epson FX-80: 80 dpi across (ESC * 4: 640 dots, 8 inches, the firmware's PNG has 240 dpi across, 216 down) and **exactly 80 dpi down**: the pins are 1/72" apart, a GEOS row 1/80", so each 8-row band goes out in three head passes at 1/216" offsets (ESC J), every row at round(row x 2.7)/216" (the cycle repeats every five bands: 22, 21, 22, 21, 22); **colour** (Epson JX-80, ESC r; the firmware mixes its inks as C, M, Y and K): PrintBuffer's 80 colour bytes (r2, HG2G) give each card's ink and paper colour, the 16 C64 colours mapped to inks (some dithered), a pass per ink in use; r2 = 0 prints black only, without colour commands; ASCII printing (StartASCII, PrintASCII) as Epson text, CR as CR LF, SetNLQ as emphasised (ESC E: the FX-80 has no NLQ). GetDimensions 80 x 94 cards, as GEOS's Epson drivers, so documents paginate the same. GU Commodore MPS: the MPS-801/803 bit image (7 dots, 60 cards across, as GEOS's Commodore drivers). **Choosing the printer (the user, 2026-11-16):** all four ways: the desktop takes GU Epson FX-80 from drive E at its start unless another was chosen; a double-click on a printer driver makes it the printer (as GEOS 2.0); its context menu's "use as printer"; Settings' printing page. The name goes into PrntFilename ($8465), kept as SETTINGS.INI `[desktop] printer=` (beside the desktop's other keys, which it reads at its start). **Done 2026-11-16:** the desktop (inifile.s DeskRead, UsePrinter; open.s; ctxmenu.s: "use as printer" as the first item's text for a printer driver), Settings' ninth page Printing (pprint.s: the two drivers, the note on the Ultimate's emulation, the printer in use); tests d27.py (VICE, 6 checks), s8.py (VICE, 5 checks). **Two kernal fixes found on the way (2026-11-16):** (1) FindFile's fallback to drive E (and to the root folder) took only desk accessories and fonts, so an application on another drive did not find GU Epson FX-80 (the U64 test: GetFile X=5): printer drivers now too (sysdrive.s, rootmerge.s; ep1.py loads it from E); (2) the spooler's playback did not put the driver back into its slot after a call (module 111 SwapOut), so a driver's own variables did not last from call to call as with a driver GEOS keeps loaded (the PDF driver needs them): now it does (sp3.py checks a count the test driver keeps in its memory). **The PDF drivers (2026-11-16; the user: files named after the program and the date and time, A4 with a Letter choice):** GU PDF A4 and GU PDF Letter (src/printer/pdf.s, one source; 1.4 KB): a page is one 1-bit image mask, 640 x 752 (80 x 94 cards, as the Epson drivers), drawn 8" x 9.4" centred on the paper, its rows uncompressed (60160 bytes a page: a PackBits coder did not fit the 1600 bytes beside the rest; a page costs 60 KB on the stick); the file `GEOULTRA/print/<program>-20YYMMDD-HHMMSS.pdf` (the folder made when missing; the program's name from FE_SPOOL 5, the job's when the spooler plays it; seconds so two jobs in a minute keep apart) is a whole PDF after every page: the first page writes catalog, image, content, page, page tree, xref and trailer; each further page is an incremental update (its objects, the page tree again, an xref, a trailer with /Prev), as GEOS gives a driver no "end of document". The PDF text lives in scripts (pdfdata.s: text with codes for numbers and offsets) in the data files pdfa4 and pdfletter on drive E, read into the work area for StartPrint and StopPrint (the driver alone was 2.3 KB). The file is opened for each call (written, or appended to) and closed again, so no Ultimate file stays open while other programs run. ASCII printing is not offered. **Kernal for it:** FE_SPOOL 5 (the printing program's name; spOn $40 while the playback calls a driver), and the playback keeps the overlay scratch $9F70-$9FFF (its own state, and the file engine's work area, which a driver calling the engine overwrites) in REU bank 27 from just before the driver's call to SwapOut (module 111 Keep). Settings' Printing page: Epson, MPS, PDF A4, PDF Letter. Tests: pdfsim.py (py65, both drivers: path, calls, mutool reads the PDF without a repair, every page's image, the paper), pdf1.py (VICE, 9 checks: the same with the scripts read from drive E for real, and through the spooler). **No printer (2026-11-16, found on the U64 when its printer did not answer):** (1) the Epson and MPS drivers' StartPrint went on to Close after a failed Open (a second UNLSN with the ROM no longer mapped: a jump into RAM at $FFAE); (2) their Open now clears the ROM's buffered-byte flag ($94 bit 7, $A3) before LISTEN: the program's own value there (its zero page) made the ROM send a byte first, and with no device its error path returned to nowhere; (3) InitForIO's interrupt routine (IoIrq, reudrv.s) acknowledges VIC and CIA 1: a flag pending when InitForIO masked them called it again for ever once the ROM let interrupts in (a driver played from MainLoop). ep1.py and mp1.py print with "device not present" (DEV_NOT_FOUND, the program goes on); a second job after the queue paused on that error is recorded as usual. Firmware 3.15a switches its IEC printer on only when the IEC processor is set up again (the newer firmware's #1083: at once): the U64 test (prnu64.py) keeps the SoftIEC drive on while it runs and puts it back. **Found on the U64 (2026-11-16, BASIC `OPEN4,4:PRINT#4,"HELLO"CHR$(12):CLOSE4` through the REST API, the cartridge off for the session):** (1) firmware 3.15a's printer writes pages only while the SoftIEC drive is on (its manual: one switch, "IEC Drive and Printer"; off, the C64 sees a device but no page comes; Settings' Printing page says so); (2) with the JiffyDOS 6.01 KERNAL the Ultimate's printer does not work even from BASIC (RUN hangs, no page), with the stock KERNAL it prints at once; our drivers use the KERNAL's serial routines, so on a JiffyDOS machine they cannot print to it. **Own serial routines (the user, 2026-11-16):** the Epson and MPS drivers now send with serial bus code of their own (src/printer/prnserial.inc: ATN with LISTEN and SECOND, a device answering within 1 ms, about 1 ms for the devices to see ATN before the first byte as the KERNAL waits, then each byte with the standard handshake, UNLISTEN; written from Michael Steil's "Commodore Peripheral Bus: Part 4: Standard Serial", no code taken), so they print the same with any KERNAL ROM (stock, JiffyDOS, Dolphin); the ROM's zero page and $02A1 are no longer touched. VICE's own printer 4 (`-devicebackend4 1 -busdevice4`, raw to a file) receives them on the bus: ep1.py and mp1.py check what it got (the ROM's routines are no longer stopped at). **The Ultimate's printer set up by GeoUltra (the user, 2026-11-16):** geoultra64.cfg (applied when the cartridge is started from the Ultimate's file browser; `make deploy` puts it beside the .crt) switches on the SoftIEC drive and the IEC printer at bus 4 with the Epson emulation; and whenever GU Epson FX-80 or GU Commodore MPS is the printer (the desktop's start, a driver chosen), the desktop applies the SoftIEC drive, the printer at bus 4 and the matching emulation itself (src/desktop/prnult.s: /Temp/uci_config.cfg and UCI control $50 through FE_UCI, as the kernal's ApplyCfg; in the Ultimate's memory only); the output type stays the user's; the output file goes to GeoUltra's print folder beside the PDFs (the user's choice, 2026-11-16: the firmware's "Output file" is a name prefix, not a folder, so `/Usb0/printer` gave `/Usb0/printer-001.png`): `GEOULTRA/print/epson` or `mps`, pages `epson-001.png` and so on, the folder made when missing. The drivers wait up to about 30 s for a byte's acknowledgement (3.15a's printer takes a byte only after drawing the last 256). **Fixed (2026-11-16, the user's geoWrite on the U64: the menu bar broken at geoWrite's start, the screen after printing, PDF A4 too):** the spooler's four printer driver slots were in REU bank 1 at $E800, where they did not fit: the third covered the job table, the fourth ran into bank 2, the kernal's overlay modules. Unnoticed until printer drivers were found on drive E (geoWrite then loads one at its start and again to print). The slots are now in bank 27 at $2000-$38FF, the ring from page $40 (8 KB less queue); the queue's mark is "GUS2", so a header from an older hibernation (the ring from page $20) counts as none. **The menu bar at geoWrite's start (2026-11-16, the user's U64; not from printing):** the clipboard store's map transfers (scrapblk.inc MapRegs) moved 324 bytes instead of 68 (BlkRegs' length 256 kept its high byte), so each read of the map ran 256 bytes past the overlay scratch ($9F70-$9FFF) into $A000-$A0B3, the first card row of the screen: geoWrite looks for a text scrap at its start, which wiped its menu bar's top (white in VICE, where the clipboard bank is empty; the clipboard's bytes on the U64). There since the store was built (2026-11-15); found by watching REU transfers in VICE. **Garbled printouts from geoWrite (2026-11-16, the user's U64: "Error 1:02 reading page", the page printed as garbage; VICE: "reading printer driver"):** geoWrite switches drives with SetDevice alone (its document's drive, its own to load the printer driver, back) and reopens the document by name; a 1581 or native drive took its directory's first block from curDirHead's link, which holds the header of the drive read last, so the other drive's directory was searched. FirstDirBlock now takes it from the drive's own state (the current folder's or partition's header, read; module 117, folders.s; the resident driver area was full). Showed only since printer drivers are found from other drives. Test tests/print/gwcross.py (VICE: geoWrite in a native folder, the document on a 1581 at A, printed with GU Epson FX-80); conformance 301/301, 1581 28/28, folders and native tests pass. apprun.py: APPRUN_DRIVE_A puts another image (a D81 too) on drive A. **Still "reading page" after a PDF print (the same day):** the file engine uses GEOS's buffers $8100-$84FF as scratch (engine.inc), where geoWrite keeps its open document's record index; the spooler's playback keeps them ($8100-$841D: fileHeader, curDirHead, fileTrScTab and dirEntryBuf; until 2026-11-18 the whole page $8400, whose system variables after dirEntryBuf, appMain among them, were turned back after each call: the U64 print test hung) around every driver call (module 111 Keep and SwapOut, bank 27 $3A00 after the driver slots: every StartPrint, PrintBuffer and StopPrint comes through it, as catching is always on); tests/print/pdf1.py checks them. **A character a line missing in printouts (the user's XAMA letter, 2026-11-16: the '8' of 6826, the '0' of 085; PDF and Epson alike):** geoWrite draws a 640-dot print line as two card rows of the background screen (x 0-324 in rows 144-151 with rightMargin 639, the rest in 152-159), relying on GEOS's linear bitmap: past x 319 a character runs on into the next card row. GeoUltra's DrawRow drew only x < 320, so the character on the seam was lost; it now draws anything inside the bitmap's 8000 bytes (text.s; 4 bytes less code). Reproduced and checked in VICE with the user's document; conformance 301/301 and 28/28. A first attempt in GU PDF itself used DoRAMOp, whose banks are the program's legacy view (8 banks on the user's U64): bank 27 was refused, nothing kept, and a multi-page document printed blank after page 1 with geoWrite's pages blank too (the user, the same evening). **The previous page printed again (the user's U64, 2026-11-16; fixed 2026-11-18):** in PNG mode the Ultimate's firmware hands its 256-byte buffer to the emulation only when it is full or at an ATN addressed to the printer (1541ultimate software/io/printer/iec_printer.cc), not at UNLISTEN, so a page's last bytes, its form feed among them, waited for the next job, which then printed the previous page. The drivers' Close now sends CLOSE on the channel after UNLISTEN (LISTEN, $E0 + channel, UNLISTEN, as BASIC's CLOSE). Checked on the U64: prnu64.py all passed (the Epson page appears after its own job, its circle measured; MPS; PDF); before, its Epson page did not come within 10 minutes. **"Disk near full" while printing (the user's U64 and VICE, 2026-11-18):** geoWrite's print loads the printer driver with GetFile from its own drive, opens the document again and checks the free space with CalcBlksFree on curDirHead without GetDirHead (testDiskNotFull2). Under GEOS 2.0 that is still the document disk's BAM; on GeoUltra the driver is on drive E, so the search on geoWrite's drive ran through the whole directory into the border block, and the driver's GetBorder loaded that drive's header into curDirHead (GetDirHead): geoWrite counted 2 free blocks and quit mid-print (the queue then paused). GetBorder now reads only the header block into diskBlkBuf (module 117 Border; r5 left at curDirHead as GEOS 2.0 does), curDirHead untouched. Found by tracing geoWrite's kernal calls in VICE. **A side effect found three days later (2026-11-19, tests/engine/e1.py, e2.py, long.py: 138, 123 and 85 failures, bisected to 44f4407):** since FirstDirBlock goes through module 117, FindFile makes a nested overlay call on a 1581 or native drive, and module 18's Set81 (SetCurDir on a 1581: a partition as a folder) read its slot from its own module byte (slot81) after FindFile: fetched anew, 0, so drive A's folder was set instead of the current drive's. Set81 now takes the slot from curDrive. An audit of the other overlay modules that call FindFile and keep bytes of their own (modules 15, 17, 92) found no other case. `make test-engine` had not been in the regression runs of that week. **Speed (2026-11-18/19, measured on the U64 with tests/print/epsonspeed.py and epsondirect.py):** a page through GU Epson FX-80 took 45 s even when empty and up to 5.5 minutes when black. The empty page's time was the driver's own work, not the bus nor the spooler (an empty page straight through the driver: 39 s; InitForIO/DoneWithIO 94 times: nothing; the spooler in VICE: about 75 ms a record): Build turned all 8 rows of every card into columns for each pass, about 1000 cycles a card at 1 MHz. Now a card without a dot in the pass's rows gets 8 empty columns at once, and the others turn only the pass's 1-4 rows (an `asl row; ror a` chain entered at the last row): an empty page 39 s -> 11 s, a black page 322 -> 302 s, ep1.py's dot-exact checks unchanged. The rest of a dense page is the bytes: about 1.5 ms each, our bus routine's timing (60 us data valid, from the specification's typical values) and the firmware's acknowledgements. The bit timing now uses the IEC specification's minimums (set-up 20 us, data valid 20 us, 100 us between bytes; black page 261 s), and `[print] fastbus=on` (guPrnFast, $C0FC, the user's choice of 2026-11-19) a faster one the Ultimate's printer takes (set-up 5 us, 30 us between bytes: 210 s; prnu64.py passes, the circle measured): below the specification, so off for a real printer. The drivers also keep the printer listening between a page's bands (Hold; StopPrint's Close ends the page): no ATN per band, which did not measurably save time itself but keeps the firmware drawing whole buffers. **Progress (the user, 2026-11-16):** geoWrite's print dialogue is its own, so the progress is shown by GeoUltra's queue indicator and window: the playback counts the playing job's pages and rows (header Q_PAGE, Q_BAND; module 113 Progress) and keeps its percentage (Q_PCT, 94 rows a page), `FE_SPOOL` 0 returns it in r1H; the menu bar shows "printing 2/5, 45%", the window the percentage as the job's state; sp3.py checks 100% after a played page. **The Ultimate's printer pages (the user, 2026-11-16):** the firmware's "Output file" is a name prefix (`/Usb0/printer` gave `/Usb0/printer-001.png` beside the folder), so the desktop sets it to the print folder: `GEOULTRA/print/epson` or `mps`. **GU Epson FX-80 done (2026-11-16):** src/printer/epson.s (1 KB of the 1600; src/printer: the kernal links every file in src/drivers), on drive E; the ROM's serial routines between InitForIO and DoneWithIO, its zero page ($90, $94, $95, $A3-$A5) and $02A1 put back after each call (the ROM's LISTEN loops until the RS-232 flags at $02A1 are 0: under GEOS they hold anything; ~/.claude/geos_reference.md); state in the work buffer (r1) as HG2G says, so it works spooled too. Test tests/print/ep1.py (`make test-print`, VICE, 13 checks: ten bands of random dots in black and in colour, every dot at exactly 80 dpi both ways and in the right ink; the same bytes through the spooler; ASCII, NLQ, FF). VICE's own printer does not answer on GeoUltra's cartridge (bus or traps: "device not present", while BASIC prints), so the test stops at LISTEN, SECOND, CIOUT and UNLSN and answers as a printer; the serial path itself is for the U64. **GU Commodore MPS done (2026-11-16):** src/printer/mps.s (764 bytes), on drive E: 60 cards, 7 rows a pass (the rest of a call's 8 kept per card in the work buffer for the next, StopPrint prints what is left), 88 card rows (704 rows of 1/72"; 90 until 2026-11-18: the Ultimate's default page is 10", 720 rows, but its MPS emulation starts a new page once the head passes the height less its 27 pixels, so the last band of a full page landed on a second page, found by prnu64.py on the U64; GEOS's 94 would run over further), blank stretches as CHR$(26) n b and lines cut after their last dot; ASCII as PETSCII on channel 7 (the firmware selects the lower case set at each SECOND 7), SetNLQ as CHR$(31). The serial part shared with the Epson driver (src/printer/prnserial.inc). Test tests/print/mp1.py (VICE, 9 checks: every dot, the same bytes spooled, the runs, ASCII and NLQ) |
| System patterns | Own pixel designs, but at each of the 32 numbers the same kind of pattern as GEOS 2.0 (lines, dots, bricks, ...), so application screens (title bars, scroll areas) look as intended |
| Mount list | `MOUNTS.INI` in the GEOULTRA folder (searched on `/USB0`, `/USB1`, `/SD`), section `[drives]` with `A=/USB0/Geos/GEOS64.D81` and so on; GeoUltra creates the folder with an empty list on the first device present when none exists |
| Hibernation | The running state survives a power cycle: the system bank, the current task's 64 KB with its VIC, SID and CIA registers, the suspended tasks, spooler and clipboard (only banks in use) are written with `SAVE_REU` to a hibernation file in GEOULTRA (drives are not in it: their changes go to the image files by write-back first). Saved by a Suspend command (desktop menu and hot key, then "safe to switch off"), automatically at quiet moments (a while without input, after the write-back), and when leaving with ToBASIC or a reset from the menu. At boot a valid hibernation file is loaded back and the session resumes automatically; a key held at power-on (C=) starts fresh. Quiet moment: a setting (SETTINGS.INI and the settings card, "off" possible), default 30 s without a key or mouse button after a change (user, 2026-10-29; done: `[system] hibernate=` seconds, `0` off). The applications' legacy REU: only the banks applications wrote to are saved (tracked in `DoRAMOp`; user, 2026-10-29) |
| Themes | A theme sets the 16 palette colours (firmware 3.15a palette control on the U64; not yet released for the C64 Ultimate (user, 2026-11-11); applies to every program, original GEOS applications included), GEOS's colour defaults (desktop background, notepad and pad colours `$8FE8-$8FF0`, border, pointer), the desktop pattern and optionally the system font style (same metrics, so dialogs stay right). Built-in presets (classic GEOS grey, idi8b colours, dark, high contrast) plus an editor page in GeoUltra Settings; themes are INI files in GEOULTRA/THEMES. On an Ultimate II+ (no palette control) only the colour choices apply. GeoUltra's desktop (user, 2026-11-06): a theme is a set of design elements (title bar, headings, selection, cursor, icons, scroll strip, status line, ...) each with a style and colours by name, never palette numbers; default theme GeoUltra (docs/design/DESKTOP.md, "Look and themes") |
| Hardware wording | Peripherals (drives, interfaces, mice and other input devices, printers, expansions) are supported on a best-effort basis: the documentation lists what was tested on which hardware and never promises that all devices work |
| AI transparency | Fully open about the use of AI: the README's "Use of AI" says who decides and who writes, every commit written with AI carries a `Co-Authored-By: Claude` line, and release notes, posts and blog texts mention it |
| Compatibility wording | GeoUltra aims at the GEOS 2.0 interface and is checked against GEOS 2.0; the documentation never promises full or 100% compatibility (the GEOS world has many versions, add-ons and developments, some lost), and names what was actually tested |
| Boot mounts | Restore the last session from the mount list (with its write-back state), plus the read-only system drive |
| System font | New 9-point design with the BSW metrics (height, baseline, similar widths), so old applications' dialogs and menus lay out correctly |
| System font folder | **Decided by the user (2026-11-18):** fonts installed once for every disk: a font file on any disk gets "install as system font" in its context menu, a system font "uninstall"; the system copy wins when a disk has a font with the same ID (one entry per ID in a program's font list, no duplicates); fonts only on a disk stay visible (a document with its own font still opens right); a Settings switch "disk fonts: show / hide" (show by default: hiding breaks programs and documents that bring their own fonts). The zimmers.net collection is on the user's stick in subfolders of `GEOULTRA/fonts` (1184 CVT files, not in the repo). **Assumed (to confirm with the user):** the installed set is the CVT files directly in `GEOULTRA/fonts` (its subfolders are a library to install from, never loaded whole); at the cold start they are copied into drive E (a `fonts` folder in E's REU image, about 280 KB free: a few dozen fonts), so every program finds them through E as today's GU fonts; install writes the CVT there and into E, uninstall deletes both. Steps: (1) E writable for the install (kernal: a flag the engine and the driver honour, never for programs); (2) the copy at the cold start; (3) system copy wins (sysdrive.s module 116, today the disk's copy wins); (4) the context menu items; (5) the Settings switch. Most of it needs the Ultimate's file system: tests on the U64. **Found while starting step 1 (2026-11-18, VICE):** letting the driver write E's tracks is not enough: E's BAM is kept out of the native drives' working copy (reudrv.s DirHead, `sysActive`), so a file copied to E would get its blocks from the borrowed slot's drive's BAM. **Decided by the user (2026-11-18, after that):** the installed fonts live in a DNP of their own, `GEOULTRA/FONTS.DNP`, **8 tracks (512 KB, about 2000 blocks, some 100 fonts)**, loaded into 8 REU banks at the cold start and relocated there to tracks of their own (238-245, below the scrap store's 246-247 and E's 248-255; the largest native drive GeoUltra mounts goes from 245 to 237 tracks), searched after drive E like a second system drive (read-only for programs). Installing and uninstalling mount FONTS.DNP like any image in a free drive letter (the tested write path, written back), then reload it; with A-D all in use: a message "free a drive letter to install fonts". The installed set also includes the CVT files directly in `GEOULTRA/fonts` (the subfolders are a library): imported into FONTS.DNP at the cold start (before MOUNTS.INI, while letters are free), names already there skipped, the CVT kept (uninstall deletes both). The zimmers.net archive readers' question is closed the same day: the Zipcode, EMUTIL RLE and ARK readers were dropped (no samples to check them). Steps: (A) REU banks and tracks; (B) the driver's reads of tracks 238-245; (C) loading and relocating at the cold start; (D) FindFTypes and FindFile also through it; (E) system copy wins, the hide switch; (F) the import, install and uninstall in the desktop. **A-E done (2026-11-18/19):** banks 180-187 and tracks 238-245 (sysdrive.inc, engine.inc, mount.s, reudrv.s Locate); FONTS.DNP loaded and relocated at the cold start (mount.s modules 121-122, fontblk.inc; byte for byte as tools/dev/sysreloc.py, tests/fonts/f1reloc.py); found by FindFTypes and FindFile's fallback (sysdrive.s module 123, Enter showing sysShow's bank; f2search.py); one entry per font ID by the user's rules of 2026-11-18 (asked again because of the rule of 2026-11-15): **an installed font wins over a disk's, a disk's over E's GU fonts**, so a program's list is the drive's fonts, then the installed ones (before E's, so a full list keeps them), then E's (module 15, modules 116 and 124: IDs read on each part's drive, MARKED entries taken out from the end); `[system] diskfonts=hide` (fontsOn bit 6, read at the cold start by module 121) leaves the drives' fonts out (f3rules.py). On the U64: fu64.py (FONTS.DNP from the stick, found on track 238, the keys read; the user's files put back). Open: (F) the desktop's install and uninstall, the CVT import, the Settings switch. **Decided for F (the user, 2026-11-19):** the installed fonts appear as a read-only path `/f` (the file engine, next to `/e`), shown in the desktop both as a folder "installed fonts" at the top of drive E's list and through `go > system fonts` (the sidebar has no room left); "install as system font" in a font file's context menu, "uninstall" in a font's under `/f`, both by mounting FONTS.DNP in a free letter (none free: "Free a drive letter to install fonts."); a change takes effect at the next start, the desktop offering "Restart now?" (hibernation brings the session back); CVT files dropped into `GEOULTRA/fonts` are installed by the desktop at its start, then the restart offered once. The diskfonts switch on a Settings page. **F1-F2 done (2026-11-19):** `/f` (enginepath.s, sysenter.s module 125) and the desktop's folder and go menu item. **The restart keeps the session (2026-11-19):** `FE_REBOOT` with Y = 1 saves the session and reboots without deleting HIBERNAT.BIN; the cold start's fontsOn and guPrnFast survive the resume through REU bank 17 `$FF00` (tests/fonts/restartu64.py). **F3 done (2026-11-19):** item 1 of a font file's context menu is "install as system font", under `/f` "uninstall" (ctxmenu.s isFont; list.s TaskOrMount); src/desktop/fontact.s (overlay 3 first, overlay 7 since the fifteenth sweep): a free letter (A-D, none: "No drive letter free. / Free one to install fonts."), FONTS.DNP made with 8 tracks when missing (`FE_MKIMG`), mounted, the font copied in (`FE_COPY`) or deleted (with its CVT in `GEOULTRA/fonts`), unmounted, then "Done. Restart now?" (YES: `FE_REBOOT` Y = 1). Room: IconLayout moved to overlay 1. Tests: tests/desktop/d32u64.py (U64, 6 checks: install, the resumed session, `/f` listing it, uninstall; the user's files put back), d33.py (VICE: the menu item). **F4 done (2026-11-19):** the desktop's first tick after its start (theme.s ClockTick, fontDue; so the question comes over the drawn desktop) reads the top of `GEOULTRA/fonts` (fontact.s Import): a `.cvt` file whose name `/f` does not have is copied into FONTS.DNP (made and mounted in a free letter on the first one; FE_COPY converts it), then "Done. Restart now? / Fonts from GEOULTRA/fonts". One already in FONTS.DNP but not active yet (the restart refused) is skipped by FE_COPY (FILE_EXISTS): no question again, though FONTS.DNP is mounted for it at each desktop start until the next boot. No Ultimate, no folder, no free letter: nothing, quietly. Test tests/desktop/d34u64.py (U64, 9 checks: two CVT files from the user's library put at the top and removed again). (fontact.s moved to overlay 7 in the fifteenth sweep: overlay 3 had become full.) **F5 done (2026-11-19):** Settings' Printing page (the System page is full) has the rows "Fonts: all / system only" (`[system] diskfonts=hide`) and "Timing: standard / fast" (`[print] fastbus=on`), with a note that both count from the next start (pprint.s; s8.py). **Step F complete.** |
| Input driver | 1351 mouse in port 1 in the ROM (also what the U64's USB mouse emulation presents); other drivers load as files |
| Task switcher | Hot key checked in the IRQ (for example C= + RUN/STOP) opens a task list; also a desktop menu entry. A switch saves the whole 64 KB of the task to its REU bank (about 65 ms each way at 1 MHz) plus its VIC, SID and CIA registers, and only at the top of MainLoop (the IRQ just sets a flag), never inside a disk call. Before leaving a task with a changed open file (`fileWritten`), the file is committed as `UpdateRecordFile` does and stays locked for the other tasks (open, delete, rename fail with a clear message) until its task closes it; on return the task's current drive's BAM is read again. Each task has its own legacy REU area. Same approach as MegaPatch3's TaskManager (behaviour idea only). **Decided by the user (2026-11-14):** the hot key is C= + RUN/STOP, in any application; it opens a small popup drawn by the kernal over the screen (each task's application, the current one marked, "new task", "close task"; RETURN or a click switches, RUN/STOP cancels; the screen given back after). New tasks both ways: "new task" in the popup (the current task suspended, a fresh desktop in a free slot; what is started there runs in that task; an application that quits returns its task to the desktop) and "open in new task" in the desktop (context menu and a key). The desktop shows a compact indicator at its status line's right end in both one- and two-pane mode ("3 tasks", a click opens the same popup); task buttons did not fit beside two panes. The number of slots: Settings' REU page (tasks=). **How it is built (2026-11-14, in parts):** (1) resident room: a few bytes moved out of KEXT into an overlay, so the interrupt can check the keyboard matrix for C= + RUN/STOP (one column: RUN/STOP row 7, C= row 5; $DC00 put back after) before the hibernation tick and set a request; MainLoop's write-back check (before its Ultimate test, so VICE works too) then calls the task module at the top of MainLoop, never inside a disk call. (2) The switch: the task table (each slot's state and application name) in REU bank 1, the current task's number in RAM (each snapshot keeps its own); a switch stashes the chips' state and all 64 KB to the slot's bank (19 + n) and fetches the other's, continuing where it left off (hibernation's Snap and Resume, with the bank as a parameter); "new task" stashes the current one and starts the desktop in a free slot; "close task" frees a slot. (3) The popup (a kernal module: the list, keys and clicks, the screen given back). (4) Each task its own legacy REU area (192 + n x size). (5) Open files: a changed one committed and locked for the other tasks. (6) Hibernation with several tasks: the snapshot into the current task's bank, every used slot's bank and the table into the file (until then auto-hibernation only with one task). (7) The desktop: the indicator, "open in new task". U64 and VICE tests for each part. **All seven parts done (2026-11-15):** src/kernal/task.s: TaskTick in the interrupt, TaskCheck at MainLoop's end, the popup (modules 95, 97), the switch and a new task (96: the fetch inline, Away called only from there), the table and closing (98); the task's name from AppGate (module 15) and EnterDeskTop (module 0); TaskInit at the cold start. Part 4: a new task's legacy REU area is 192 + n x ramExpSize (legacyBase, reu.s, kept in each snapshot); `[system] tasks=` (1-8, read by module 92 with the auto-execs, also with SHIFT held) sets taskSlots, and a slot is offered only while its area fits below bank 256 ("new task" does nothing when none is free). Part 5: leaving a task with a VLIR file open commits it (UpdateRecordFile, module 96 Commit) and records it in the task's table entry (its drive and index block); OpenRecordFile (TaskFind, resident), the file engine's delete, rename, move, overwrite and write (module 98 Locked/InTask through local stubs) refuse it in the other tasks with FE_IN_TASK ($52; the desktop: "It is open in another task."); back in a task its drive's BAM is read again. Apps' own DeleteFile/RenameFile calls are not checked (the resident kernal is full). Part 6: hibernation with tasks: the snapshot goes into the current task's bank (hibBank, RamSetup's operand), the file (signature GUHIB2) holds bank 1, the task banks 19 to 19 + span - 1 (span: the highest used slot + 1), bank 18 and span x ramExpSize legacy banks (before, a fixed 8 legacy banks: a larger legacy= lost the rest); header + 8 to + 10 the current task, span and legacy banks, which module 9 reads before loading. Tests: tests/desktop/d23.py (VICE, 17 checks), tasku64.py (U64, 9 checks: each task's own RAM and legacy area), hibtasku64.py (U64, 10 checks: two tasks through a suspend and a reboot, then one). Open: bank 18 (desk accessory swap) is shared, so a desk accessory open in two tasks at once would overwrite the other's swap; a disk image's REU copy (imgFlags) is cleared only in the resumed task. Part 7: FE_TASK (32, module 99: Y = 0 the count, 1 the popup, 2 a new task opening r0's path, FE_NO_TASK $53 when no slot is free, 3 the path taken by the new desktop; the path waits in REU bank 1 at $E600; the popup and the new task run from TaskCheck at MainLoop's end, outside the engine call, whose work area the popup's table copy would overwrite); the desktop: "N tasks" before the free space at the status line's right end (list.s TaskWords; a click opens the popup, TaskPress; the line drawn again when back, taskRedraw), "open in new task" in the context menu, the file menu and C=W (actions.s OpenTask, overlay 2), a new task's desktop opens the waiting path (TaskTake, side.s TaskOpen). Moved on the way: the task VIC registers out of $1F00 (slots 5 and up reached the dirty maps at $2000) and the popup's colour save out of its bitmap save; on 2026-11-15 all task areas again, to bank 1 $D000-$E63F, as $A000-$BFFF is the native drives' BAM working copy (a popup over a native drive would have damaged its BAM; bank 1's map now in ARCHITECTURE.md); TaskCheck's inline OvlCall skipped RtcCheck after a popup. Test d24.py (VICE, 7 checks). Not done: the indicator is not redrawn after the hot key's popup in the desktop (only after its own click or "open in new task") |
| Clipboard | **Decided by the user (2026-11-15):** one shared clipboard. GEOS programs exchange cut/copy/paste through scrap files on their own disk (HG2G "File formats"; pagetable.com, Inside geoWrite 8): sequential files named after their type, five characters and " Scrap" ("Text  Scrap", "Photo Scrap", "Calc  Scrap", ...). GeoUltra keeps every such file in one scrap store in REU banks 29-30, whatever the program's drive, so copy in one program and paste in another works across drives and tasks, and the store goes into the hibernation file. Programs still see ordinary scrap files. The desktop shows the clipboard (the text scrap's text, the photo scrap's picture), clears it, and saves a scrap as a normal file. **How it is to be built (in parts):** (1) resident room: rarely used resident routines moved into overlay modules (the resident kernal is full); (2) the scrap store: a small native image (2 tracks) in banks 29-30, formatted at the cold start, in the hibernation file; (3) the redirect: FindFile, SaveFile, DeleteFile (and GetFile/ReadFile through FindFile) of a scrap name work in the store (a hidden drive slot) and come back to the program's drive; (4) the desktop: show, clear, save as file; (5) tests: geoWrite copy, paste in another drive's geoWrite and in another task; geoPaint's photo scrap **Part 1 done (2026-11-15):** the file box's press (GfPress, 93 bytes of KEXT) moved into module 100; the resident GfPress only ends the dialog with the module's answer (DbCommand, RstrFrmDialogue leave through the dialog's stack, so not from an overlay): KEXT 77 bytes free. **Parts 2-3 done (2026-11-15):** src/kernal/scrap.s. The store: banks 29-30 read and written as tracks 246-247 of every drive (reudrv.s Locate: locSys $40, writable also on a write-protected drive, no dirty map; native drives of more than 245 tracks keep their own tracks there, as with E's above 247); block 0 a directory block of 8 entries, block 1 "GUSC" and the block map, the files as on a disk; made empty when the mark is missing (the REU after power-on). The jump table's FindFile, DeleteFile and SaveFile, and GetFile's lookup, go to modules 101 (find), 102 (delete), 103-104 (save: data, then the entry; the map and a save's bookkeeping in the overlay scratch $9F70): a scrap name to the store (FindFile: else the drive's own scrap, as before), any other name to the routine itself; folders.s calls SysFindFile directly (a folder module's own bytes would not survive the nested call). Hibernation (GUHIB3) saves banks 29-30 after bank 1. Tests: tests/apps/clipboard.py (VICE: geoWrite's "Text  Scrap" in the store, found from drive B and drive A, read through A, deleted through A), hibtasku64.py (file sizes with the store). Hand test (the harness's click on geoWrite's paste item does not arrive): copy text in geoWrite on one drive, quit, open a document on another drive, paste. **Part 4 done (2026-11-15):** the desktop's "disk" menu (refresh only, which the view menu has too) became "clipboard" (the user's choice: the file and geos menus were full): show (a dialog: the text scrap's size and first characters, the photo scrap's size and the picture when it fits 7.9 KB, the other scraps by number), save as file (each scrap, its name asked, proposed "Text  Scrap 1", into the folder shown on drive A-D; scraps up to 7.9 KB), clear (asked first; every scrap in the store deleted). src/desktop/clip.s in overlay 3 (overlay 7 was full); the data goes through the background screen, the desktop drawn anew after. Room: Derive into overlay 1 (380 bytes of the core). Test tests/desktop/d25.py (VICE, 8 checks). Part 5 (geoWrite and geoPaint across drives and tasks) stays a hand test |
| PC tools GUI | **Decided (the user, 2026-11-19): after Beta 1.** One window ("GeoUltra Tools", Tkinter: in Python on Windows, macOS and Linux, no packages) over gwtool, gptool and geosdisk: open an image or CVT, see its documents, pictures and fonts, pick an action (Word, Markdown, PostScript, convert, merge, PNG and back), the output place, the warnings in a pane; PyInstaller programs per system from a GitHub release job. To solve then: writing D64/D81 without VICE's c1541 on Windows (geosdisk writes images in Python, or VICE is looked for), drag and drop (an extra package: dialogues first), an unsigned macOS build |
| Fonts | **Decided (the user, 2026-11-15):** GeoUltra ships its own GEOS fonts (Berkeley's University, California, Roma, LW fonts and the LW_Plus set cannot be shipped: users load their own copies). Source: TeX Gyre (GUST Font Licence, permissive), which covers the LaserWriter Plus set with the same widths: Termes (Times), Heros (Helvetica), Cursor (Courier), Pagella (Palatino), Bonum (Bookman), Schola (New Century Schoolbook), Adventor (Avant Garde), Chorus (Zapf Chancery); licence and credits in the README and in each font's info text (checked per family before shipping). Rendered into GEOS bitmap fonts by our own tool at GEOS's 80 dpi in the usual sizes (9, 10, 12, 14, 18, 24). Font IDs (the user, 2026-11-15, after finding that the LW system is eleven IDs, 27-37, which geoLaser maps in one table: ID - 27 is the family in its `/fonts` array): our look-alikes take every LW ID they cover: 27 Times (LW_Roma) Termes, 28 Helvetica (LW_Cal) Heros, 30 Courier (LW_Barrows) Cursor, 31 Avant Garde (LW_Giannini) Adventor, 32 Bookman (LW_Bacon) Bonum, 33 Helvetica Narrow (LW_Haviland) Heros Condensed, 34 New Century Schoolbook (LW_Piedmont) Schola, 35 Palatino (LW_Cowell) Pagella, 36 Zapf Chancery (LW_Galey) Chorus; so LW and LW_Plus documents open with them when the user has no LW fonts (line breaks may shift slightly where the bitmap widths differ: tested on real documents first). 29 Symbol (LW_Greek) and 37 Zapf Dingbats (LW_Shattuck): none of ours (TeX Gyre has neither; URW's are AGPL): users bring their own, and the PostScript writer still maps 29 and 37 to the printer's Symbol and ZapfDingbats. Licence: GUST Font Licence = LPPL 1.3c plus a request (not a requirement) to rename derived fonts, which the GU names do; the LPPL's marking of a changed version by the info text and the README credit. The PostScript writer maps them to the printer's built-in fonts (real outline text). Built next, on their own, before printing (useful on screen and for the PDF driver too). **Glyphs (the user, 2026-11-16, after seeing FreeType's small sizes):** tools/mkgeosfont.py renders the outline font (widths: design advance x size / 1000 rounded, which matches LW_Roma's widths best: 10 or fewer of 95 differ from 10 points up; baseline at the ascenders' top; overhanging ink moved into the cell), and **hybrid** where a hand-tuned bitmap exists: the X11 75-dpi Adobe fonts (font-adobe-75dpi: Times, Helvetica, Courier, New Century Schoolbook, Symbol at 8-24 pixels; permissive licence, its copyright and permission notices kept in the README; 1.5-6% wider than LW, so their shapes are centred in our LW-width cells, not their widths) for 10-14 points (at 18 and up Adobe's two-pixel stems look bold, the rendering is better); Symbol (29) from Adobe's bitmaps (its widths theirs); glyphs that do not fit their cell, and poor ones at 9 points, drawn by hand (tools/fonts/gu*_fix.py, --fix). First: GU Serif (27), its fixes for f t w y W at 10, t W at 12, w / at 14; geoWrite 2.1 shows the LW copy of GeoUTools' manual with it (VICE). Test tests/fonts/mkgeosfont_test.py (13 checks). All ten families build (`make fonts`, tools/dev/mkgufonts.py; 2026-11-16): GU Serif 27, GU Sans 28, GU Symbol 29 (Adobe's bitmaps, 8-24), GU Mono 30, GU Geometric 31, GU Book 32, GU Narrow 33, GU School 34, GU Classic 35, GU Script 36 (names proposed, the user may change them). Source fonts: copies in the repository (the user, 2026-11-16): tools/fonts/src/texgyre (the regular faces, GUST licence, READMEs), tools/fonts/src/adobe75 (10-14 of Times, Helvetica, Courier, New Century Schoolbook; Symbol 8-24; COPYRIGHT.txt); credits in the README. PIL 10's PCF reader shifted fonts whose code table does not start at 0 (Symbol): mkgeosfont.py reads the table itself. 9 points (2026-11-16): GU Serif's lowercase drawn by hand (Adobe's Times at 8 pixels is a row smaller than a 9-point GEOS font); GU Sans and GU School take Adobe's 8-pixel shapes (their capitals are 6 rows, as GEOS's 9 points: --pcf-map 9=8); GU Sans' fixes for f, / and \ at 10-12. Polish (2026-11-16): a glyph from Adobe's bitmaps wider than its cell is narrowed automatically (mkgeosfont.py squeeze: a column equal to its neighbour first, else the inner one with the least ink), which took care of GU School's 10-14 and the rest; GU Mono's 9 from Adobe's 8-pixel Courier (its cell width is exactly Courier's 9-point 5 pixels; capitals a row lower); GU Book and GU Classic: f, t and T at 9-10 drawn by hand (tools/fonts/gubook_fix.py, guclassic_fix.py); GU Geometric and GU Narrow read well as rendered; GU Script stays rough at 9-10 (a script face at that size). Open: the `$` and the accent marks lose a row in some sizes (minor); **One entry per ID (2026-11-16):** module 116 (sysdrive.s) after E's fonts are added to an application's list: E's fonts whose ID a font of the drive's has are left out (a place freed so stays empty); tests/fonts/fontlist.py (VICE, 4 checks: without fonts on B E's ten, the first seven with room for 7; with the user's LW_Roma on B no GU Serif); conformance files' fonts case compares X only now (E's fonts are added on purpose). **On drive E (2026-11-16):** the ten fonts in E's root (src/sysdrive.toml; drive E 8 tracks, now about 220 KB used; the cartridge 402 KB): FindFTypes lists them after the drive's own fonts (a 7-name limit as geoWrite's menu: the first seven), and geoWrite 2.1 opens the LW copy of GeoUTools' manual with GU Serif from E (VICE). **Users' own fonts (the user, 2026-11-15):** they keep working as now; ours live on drive E, after the user's in every list (FindFTypes adds E's fonts only while the caller's list has room; FindFile falls back to E only when the name is not found), all of them visible while room is left. A font of ours whose ID the user already has (e.g. their own LW_Roma, ID 27) is left out of the list (a kernal rule in SysFTypes: one entry per ID, the user's), so documents and font menus see only the user's font. Names: "GU" and a word of our own ("GU Serif", "GU Sans", "GU Mono", ...), never a trademarked name (Times, Helvetica, Palatino, ITC's names) nor a Berkeley file name; the info text says what it follows ("after TeX Gyre Termes, metric-compatible with Times"); the GUST licence's clause on renamed derivatives checked before shipping |
| PostScript writer | **Decided (the user, 2026-11-15): GeoUltra's own geoWrite-to-PostScript writer**, clean-room from the documented geoWrite file format (HG2G, pagetable.com "Inside geoWrite"), not from geoLaser's code (read for behaviour only). Started from the desktop ("make PostScript" in a geoWrite document's context menu: a short options box, pages and paper size), as a small GeoUltra application on its own, and as a gush command for scripts. Fonts as geoLaser does: LW fonts to the LaserWriter's built-in fonts as real outline text, every other GEOS font drawn from its own bitmap glyphs; font ID 0 (BSW, 40 columns) and ID 128 (BSW128, GEOS 128's 80-column system font, HG2G's font table; no font file: documents from geoWrite 128 use it) count as the system font and are drawn from GeoUltra's own system font (clean-room: no Berkeley glyphs), optionally as a PostScript font for real text (which changes the line widths). Test material: GeoUTools' geoWrite manuals (docs/geowrite-manual-en.cvt, -de.cvt: 11 pages, pictures, styles, BSW and BSW128); geoLaser's output of the same as a reference (VICE, 2026-11-15: about 60 KB a page with bitmap fonts, 663 KB for the manual, which an 800 KB 1581 image could not hold whole; an LW copy 53 KB for 11 pages, real text). Output: `.ps` straight to the Ultimate (the print folder in GEOULTRA, or a chosen folder; no disk image limit), optionally pushed on to the PC receiver for a real-text PDF (ps2pdf). First version geoWrite (text, fonts, styles, rulers, pictures as bitmaps); geoPublish later. In the order of work after printing (the virtual printer and PDF drivers). The geoLaser route (above, Printing) stays for users who prefer it and for geoPublish meanwhile. **Decided (the user, 2026-11-19):** the C64 writer in assembler (ca65, as the core applications; the geoWrite reading shared with the gush command as an include), and a PC version first: `gwtool.py ps`, whose output is the reference the C64 writer's `.ps` is compared with in its tests. **The PC writer done (2026-11-19):** tools/gwps.py, `gwtool.py ps` (docs/manuals/TOOLS_MANUAL.md "PostScript"): geoWrite's line measure (pagetable.com, part 7), the LW/GU IDs 27-37 as the LaserWriter's fonts (each word at geoWrite's x, fitted to its width), other fonts as Type 3 fonts from their bitmaps drawn as GeoUltra's kernal draws them, BSW/BSW128 as GeoUltra's system font, pictures as image masks. Checked against geoWrite itself: tests/print/psref.py prints GeoUTools' manual with geoWrite 2.1 in VICE (GU Epson FX-80, the stream read back to GEOS dots) and compares each page with gwps's PostScript rendered by ghostscript at 80 dpi: all 11 pages dot for dot. Learnt from it: 2 dots of leading under each line, a space that passes the right margin ends the line with its word kept, pictures centred between the margins on a card and 2 rows up into the line above's leading, the underline row is the line only. **Checked further (2026-11-19, the user's choice to verify first):** a test document of psref.py's own (`--doc=features`: header and footer, the four alignments, 1.5 and 2 spacing, GU Serif/Sans/Mono 10-24 mixed, reverse and italic, decimal tabs, a hanging indent, BSW128; GU fonts drawn from their bitmaps on both sides, gwps real=False, `gwtool ps --bitmap`): all 3 pages dot for dot. Learnt: with 1.5 and 2 spacing the room goes above the text; a line's height is from the fonts with characters on it; a reversed space is drawn plain; the body starts at the file header's header height, the footer ends at its footer height; a "Write Image V2.0" document is printed as a 480-dot page whatever its margins (gwtool's wide `fromdocx`/`frommd` documents now get V2.1). Not checked: real text on a LaserWriter, other bitmap fonts, superscript and subscript. **Decided (the user, 2026-11-19, after the PC writer):** those rules are checked against geoWrite before the C64 writer is built on them (a test document with them, printed by geoWrite in VICE); the C64 writer draws non-LW fonts as Type 3 fonts as gwps does (small files, text stays text, its output comparable with the PC reference); it is built first as a file-engine extension with a gush command (scriptable tests in VICE against `gwtool ps`), the desktop's "make PostScript" item on top of it next, the stand-alone application last. **Changed (the user, the same day, on the sizes: the writer about 4-6 KB, an engine module 496 bytes):** a GEOS application "GU PostScript" on drive E that takes a document as "open with" does (dataFileName), with three ways in: the desktop's "make PostScript", a gush command that starts it with a document (the scriptable tests), and on its own; one code base, the application's whole memory. **Decided (the user, 2026-11-19):** its name "GU PostScript"; when it starts with a document, a short box: paper (A4, Letter) and look (real text, C64 look: every font from its bitmaps), defaulting to SETTINGS.INI `[print] paper=` and `pslook=` (a row on Settings' Printing page); always the whole document, written to `GEOULTRA/print/<document>.ps`. **Steps:** (P1) the application and its output: the document read page by page (OpenRecordFile, ReadRecord), the layout as gwps (tools/gwps.py, the reference), the system font as a Type 3 font, PostScript written through the file engine to the print folder; tested in VICE (the file engine's Ultimate calls answered by the test, as tests/print/pdf1.py) against `gwtool ps` on GeoUTools' manual, both rendered by ghostscript; (P2) other bitmap fonts (found by ID as geoWrite finds them) and the styles; (P3) LW/GU fonts as real text, the look option; (P4) pictures, header and footer, title page; (P5) the options box and the Settings row; (P6) the gush command and the desktop's "make PostScript"; U64 test. **P1 done (2026-11-19):** src/psw (psw.s, out.s, font.s, layout.s, emit.s, picture.s; about 7 KB; docs/reference/PSW.md): the two passes, the system font's Type 3 fonts, geoWrite's line measure ported from gwps, pictures, header and footer, A4; tests/print/psc64.py: on GeoUTools' manual (11 pages, pictures) its file is gwtool ps's byte for byte (96,108 bytes). Found on the way: GEOS does not clear an application's BSS (a table's count started as garbage): the application clears it at its start. **P2 done (2026-11-19):** fonts other than the system font, found as geoWrite finds them (font.s: FindFTypes over the FONT files, which on GeoUltra include drive E's GU fonts and the installed ones; the header's ID at $80; the size's record): a slot per font ID (up to 16: widths, height, baseline, file name; slot 0 the system font, also for a font not found); the document closed after the first pass while the fonts are looked for and their images read for the Type 3 glyphs (one record file open at a time), opened again for the pages. tests/print/psc64.py --doc=features (GU Serif, Sans and Mono at 10-24 points from drive E, header and footer, alignments, spacings, decimal tabs) is `gwtool ps --bitmap`'s file byte for byte (28,017 bytes), the manual still too. Found: a font slot switch used the decimal tab's scratch word (a decimal stop saw no width); the test's click let the first engine calls slip past when the application was quick (GEOS's icons act on the press). **P3 done (2026-11-19):** font IDs 27-37 as the printer's own fonts, real text (realtext.s, as gwps real_text: each word at geoWrite's x and fitted to its width, bold and italic as the families' faces, reverse as a box with white text, underline as a line, outline stroked), switched by `real` (on; the options box sets it in P5); their glyphs left out of the Type 3 fonts. psc64.py --doc=features with real text: gwtool ps's file byte for byte (11,590 bytes). The variables (BSS) moved to $5960-$5FFF, free since the picture buffer moved. **P4 (pictures, header and footer, title page) came with P1-P2** (tested: pictures and header/footer; a title page not yet). **P5 done (2026-11-19):** the options box (options.s): "PostScript of <document>", a status line ("Paper A4, real text"), the buttons A4, Letter, Real, C64 (GeoUltra's button style, tools/dev/mkicons.py), OK and Cancel; defaults from SETTINGS.INI (`[print] paper=letter`, `pslook=c64`, read through the file engine at the start); Settings' Printing page has the rows "Paper" and "PS look" (s8.py). psc64.py clicks through the box (OK; `--letter`, `--c64` first): the manual and the features document (A4 real text, Letter C64 look) are gwtool ps's files byte for byte. The buffers from $2D00 now, chained in psw.inc (an assert keeps them below the variables). **P6 done (2026-11-19):** GU PostScript on drive E (sysdrive.toml); it finds its document's drive by the disk's name (DocDrive, as geoWrite). **Decided (the user):** in the desktop the context menu's second item reads "make PostScript" on a geoWrite 2.x document (its class checked through FE_STAT: ctxmenu.s IsWrite) instead of "open in new task" ("a new task is for applications"); MakePS selects the document and starts GU PostScript from drive E (open.s RunE, resident because Leave calls another overlay). For that, the engine's new **FE_RUNDOC** (35, module 55 entry 3): an application on drive E with a document (LdApplic with ST_LD_DATA; FE_RUNSYS unchanged, its callers leave r1 and r2 as they happen to be); gush passes a document to a program on E through it (`"/e/GU PostScript" "/b/letter"`). **The desktop's ninth overlay (the user's choice):** overlay 7 (the context menu) was full, so the font installer (fontact.s) moved to an overlay 9 of its own; bank 6 now holds overlays $0000-$8FFF, the history at $9000 and the icon cache from $A000 (icons kept for the first 376 entries instead of 440). Found: FE_RUNDOC's option first lived in module 55's own bytes, which the nested Enter call fetches again (now on the stack). Tests: tests/print/psent.py (VICE: gush and the desktop, each file gwtool ps's byte for byte). **On the U64 (2026-11-19):** tests/print/psu64.py, the desktop's "make PostScript" on GeoUTools' manual: the file in GEOULTRA/print is gwtool ps's byte for byte, written in about a minute. Found there: the file engine uses GEOS's buffers $8100-$84FF as scratch (as the PDF driver's notes say), and fileHeader holds the open document's record index, so only page 1 was written; out.s keeps those 1 KB around every engine call. **The PostScript writer is complete**; next in the user's order: the geoLaser route (PS.* pickup) |
| Print spooler | **Decided by the user (2026-11-15):** the spooler now, before printing. It catches the printer driver's calls (not the bytes to the printer: the driver sends those through the C64 ROM, which GeoUltra's kernal RAM covers): when a printer driver is loaded at $7900 (LdFile, GEOS type PRINTER), GeoUltra keeps the real driver in the REU and puts its own entries in front of StartPrint, PrintBuffer, StopPrint and the ASCII ones (HG2G "Printer drivers": InitForPrint $7900, StartPrint $7903, PrintBuffer $7906, StopPrint $7909, GetDimensions $790C, PrintASCII $790F, StartASCII $7912, SetNLQ $7915); a job's calls and their data (a row: 640 bytes in high resolution, so a page is about 50 KB) go into the queue and the program goes on at once; GetDimensions and InitForPrint go to the real driver. The queue is played to the printer from MainLoop in the background, a row per pass: the real driver fetched into $7900 for the call, the program's bytes there given back after. The queue's size: Settings' REU page (`[system] spool=`, 128 KB to 2 MB, taken from the drives' area); a job larger than the free room waits (the program prints at the printer's pace then). The desktop: a status indicator ("printing 2/5"), a queue window (the jobs, cancel per job), pause and resume. Hibernation keeps the queue (the banks in use). **To be built in parts:** (1) the queue in the REU and its size setting; (2) the driver's entries caught at LdFile and the recording; (3) the playback from MainLoop; (4) the desktop: indicator, window, pause; (5) hibernation; tests with GeoUltra's own test driver in VICE and the Ultimate's virtual printer on the U64. **Part 1 done (2026-11-15):** src/kernal/spool.s: banks 27-28 always; `[system] spool=` (128, 256, 512, 1024, 2048 KB; read with tasks= by module 92 at the cold start, its first and fourth characters mapped by module 105) takes up to 30 more at the top of the drives' area, from bank 187 down, as far as no mounted REU drive uses them (spoolExtra, spoolBase; the U64 with a 128-track drive C: 13 more, 175-187); FE_MOUNT and the disk images gone into stay below (driveLimit, the engine's Banks0). Settings' REU page: a spooler stepper (the second row, with the tasks), the spooler's banks light blue in the map and the legend. Tests: tests/spool/sp1.py (VICE, 4 checks), spu64.py (U64), settings s6.py (spool= written, the banks shown). **Part 2 done (2026-11-15):** LdFile ends in SpoolLd (module 106: ReadFile, then a PRINTER file at $7900 kept in one of four driver slots in REU bank 1 at $E800, its entries but GetDimensions made `jsr SpoolEnt`); SpoolEnt (11 resident bytes) drops the entry's return address, which tells the entry, and goes to module 107, which makes a request (type, data, colours) for module 108, which writes it into the queue (a ring over the spooler's banks, its header in bank 1 at $E700 with head, tail, jobs, open; made empty when its mark is missing): a job starts with T_DRIVER and its slot; then T_INIT, T_START, T_ROW (640 bytes) or T_ROWC (and 80 colour bytes), T_STOP, T_SASCII, T_ASCII (the string and its zero), T_NLQ. A full queue drops the call for now (part 3 makes the program wait). Catching is switched off (spOn) until the playback exists, so printing stays as it was; conformance's printer driver case compares from $7918 (the entries are caught by design). Test tests/spool/sp2.py (VICE, 6 checks: the Epson MX-80 driver caught, a job of two rows recorded byte for byte). **Part 3 done (2026-11-15):** the playback. TaskCheck now reacts to any taskReq bit (beq for bpl): bit $20, set by the recording and by each played record while work remains, makes the task module (95) call module 109 (Step: a record at the tail; T_DRIVER sets the job's driver slot; any other a driver call through module 110; a StartPrint or StopPrint error pauses the queue with Q_ERR and keeps the record), with the popup's $80 too. Module 110 (Run): module 111 lends the driver memory (the program's $7900-$7F3F and $6000-$6B4F kept in bank 27's first 8 KB, the ring from page $20; the job's driver from its slot, its work area kept there between calls), the data from the tail, the call (r0 data, r1 work area, r2 colours), then all given back. A T_ASCII record carries its length. Spooling is on (spOn $80). Tests: tests/spool/sp3.py (VICE, 4 checks: a page through tests/spool/logdrv.s, a logging test driver, directly and spooled: the same calls and row sums; the program's memory given back), sp2.py; conformance load 14/14. A full queue (2026-11-15): the call waits (module 112, from the recording's start: records played until the call and a few bytes fit, the program then at the printer's pace as without the spooler); paused (a printer error) or larger than the whole queue, the call is dropped whole (never a record without its data). Test tests/spool/sp4.py (VICE, 4 checks: 250 rows, more than the 2-bank queue holds, all reach the driver in order). **Part 4, kernal (2026-11-15):** the user's decisions: the indicator in the menu bar left of the date ("printing 2/5": job 2 of the 5 since the queue was last empty; "print paused"), as the status line has no room with two panes; the queue window from a click on it and from a menu item; cancelling the job printing stops at once (StopPrint once to end the page). A job table (REU bank 1 `$FA00`, 16 entries: number, cancelled, pages, the program's name from taskName); T_DRIVER carries the job's number; the header gains Q_PJOB, Q_BASE, Q_INPAGE (moved to scratch `$9FC0`); the playback (modules 109, 113; 110 passes data over with an REU verify, which writes nothing) skips a cancelled job; at most 15 jobs wait (a new one waits, module 112); `FE_SPOOL` (33, module 114): state, pause, resume, cancel, the job list. Test tests/spool/sp5.py (VICE, 8 checks). **Part 4, desktop (2026-11-15):** src/desktop/spool.s: the indicator in the menu bar (once a second `FE_SPOOL` from ClockTick; "printing 2/5", "print paused", short forms where a 12-hour clock leaves less room), the queue window from a click on it and from geos > print queue (a line per job with its cancel button, pause or resume, close; it follows the queue while open); docs/design/DESKTOP.md. `FE_SPOOL` makes the queue's header when it is missing (VICE: no cold start's SpoolInit). Test tests/desktop/d26.py (VICE, 10 checks: paused, the window's lines, cancel, resume, the window and indicator following the queue). **Part 5 done (2026-11-15):** hibernation keeps the queue: the file's parts moved into module 115 (modules 8 and 9 had 6 and 4 bytes left, now about 100 each), with banks 27-28 always and the extra banks while records are in the queue; the sizes and the first extra bank in the header (the resume runs before SpoolInit, which sets spoolBase). Tests: tests/spool/hibspoolu64.py (U64, 6 checks: spool=256 for the test, a paused queue with records, the file's size, header and data back after a reboot; the user's SETTINGS.INI and HIBERNAT.BIN put back), hibtasku64.py (sizes + 2 banks). Open: the Ultimate's virtual printer on the U64 is a hand test. d12 and d16 (failing already before the spooler) fixed in the fourteenth sweep. **A cancelled job behind a printer error (2026-11-18, the user's U64):** the queue paused on an error stayed paused when its job was cancelled ("cancel does nothing"), and new jobs were then dropped while it was full; now the playback, finding the queue paused by an error (Q_ERR) with the playing job cancelled, lifts the pause and passes the job over (module 113 Unpause); a pause by hand stays (sp5.py). **Printing and the automatic hibernation save (2026-11-18, found by tests/spool/hibprintu64.py on the U64):** the session is saved after 30 s without input, and during a long print nobody touches anything, so a snapshot was taken mid-print; switched off after the print had ended, the resume played the rest again (pages twice, a PDF with wrong offsets). The automatic save now waits while the queue plays (records in it, not paused; spool.s module 120, writeback.s) and counts again, so the session is saved 30 s after the queue ran empty; a paused queue may be saved. An explicit suspend during a print stays the user's choice. ****A cold start found an old queue (2026-11-19, the U64):** the REU keeps its contents across a reboot, so a queue left paused by an earlier session showed "print paused" after a cold start, its jobs still waiting; the cold start (module 105, which a resumed session does not reach) now clears the queue's mark, and an empty queue is made (d34u64.py). A print into a paused, full queue (2026-11-18):** its rows were dropped one by one and the program never knew (an empty or cut page later); StartPrint now needs room for a whole page of rows (PAGE_NEED, 94 rows: it waits for it while the queue plays) and, paused without that room, returns DEV_NOT_FOUND as without a printer, so the program stops with its own message (module 107; sp6.py). |
| Settings | `GeoUltra Settings`: an application with index-card pages (GDOS64 style), also a desk accessory and a desktop menu entry. Pages: drives (mount list, write-back, backups), memory (legacy REU size, task slots), Ultimate (turbo, REU, clock/NTP), input, printing (virtual printer, print to file, network push), desktop (colours, palette, view defaults), system (serial number, hot keys, boot options). One readable INI-style file in GEOULTRA (`[section]`, `key=value`), editable on a PC too; applied at boot and when saved |
| Real IEC drives | Best effort. Aim: own turbo disk drivers per drive type (1541, 1581, 1571, then CMD FD/HD), clean-room, turbo off around every transfer. Route: first an import/export tool in the desktop (whole disk to an REU image drive and back, for CBM-DOS drives that follow the standard protocol, phase 3); then a slow universal IEC driver (standard serial protocol, also the base for drive detection and turbo code upload, and a fallback to try with devices such as SD2IEC or Pi1541 and drives without a turbo driver); then the turbo drivers, one drive type at a time (phase 6). Which drives and devices work is decided by testing, not promised. Drivers live in the `$9000` area (the C64 Kernal ROM hides `$E000` while it is mapped) and may use zero page `$90-$9F` |
| Boot splash | Shown by the boot ROM during a cold boot only (skipped on reset recovery), no artificial delay: light-blue "U" logo with dithered shadow, desktop window with pointer, folder/floppy/printer icons, "GeoUltra", tagline "Graphical desktop for the Ultimate", and a narrow black band (cell rows 22-24) with a compact redraw of the idreamtin8bits (idi8b) logo on the left (64 x 20, every bar of the original as a 1-pixel bar, each letter in its own colour cells) and the version line (since 2026-11-14 the full version as GeoUltra info shows it, vMAJOR.MINOR.PATCH-YYYYMMDD-HHMM, read from the built kernal's info block; the user's request) and boot status line stacked to its right (light red for errors such as no REU or no Command Interface). Generated by `tools/dev/splash/mksplash.py` (320 x 200 hires bitmap and colour matrix) |
| Colours | The desktop's dark grey on light grey stays the base; subtle colour accents in the idi8b logo colours (light blue, purple, light red; light green and cyan only on dark backgrounds), also in the desktop itself |
| Serial number | `GetSerialNumber` returns, in this order: the serial listed for the running application in `[serials]` of SETTINGS.INI (`permanent name=hex`), the serial the running application stored when it was installed (opt-in, see below), the `[system]` choice (`serial=hex`, or the user's own GEOS 2.0 boot disk: read from a mounted drive's `GEOBOOT`, file block 82 offset 183, as found on the user's disks; done), else GeoUltra's own default. Measures (user, 2026-10-29): (1) **jump table repair**: a copy of the jump table in the REU, restored at `EnterDeskTop` and `StartAppl`, so that sabotage by applications that find a foreign serial (the deskTop increments the `LdDeskAcc` vector; done, see ARCHITECTURE) and damage by buggy programs do not persist; (2) **install on GeoUltra** (done, without a table: a hook behind `NewDisk` answers the drive-code check, ARCHITECTURE "Install on GeoUltra"): an application's first-run check of its original disk (drive code looking for the gap signature, impossible on REU drives) passes, so it keys itself to the user's serial as on a 1541; only on 1541 images (D64) made from the original disk, as such checks accept only 1541/1571 drive types; not yet tried with a real original's image (none in the user's collection); (3) **expected serial per application** (done, `src/kernal/bypass.s`): instead of a table per application, the instructions after the call are examined for the comparison with `r0` and the stored number is read from there (ARCHITECTURE, "Serial number per application"); a table only for applications whose check does not follow the call; (4) **re-key on request**: the Serial card rewrites an application's stored serial to the user's own (backup first). (2)-(4) bypass Berkeley's copy protection: in public releases, off by default, switched on in SETTINGS.INI (`[system] protection=bypass`); the documentation says so plainly. UI: a "Serial numbers" card in GeoUltra Settings (application and desk accessory) showing the number in use and its source, the choice (own GEOS boot disk with "Find on drives", fixed number, GeoUltra default), the bypass switch and the per-application list; "Add..." takes an application's serial from the image of the GEOS boot disk it was installed under, by hand entry, or from applications that keep it readable (GEOMERGE). When an application ends right after starting or shows its known refusal dialog, a notice explains the setting and opens the card with that application filled in. Public releases include (2)-(4), arranged to keep the take-down risk low (user, 2026-10-29): all bypass code in one separate source file and overlay module (`src/kernal/bypass.s`) with its own notice at the top, nothing else depending on it; `make BYPASS=0` builds GeoUltra without it, so a take-down can remove only that module; the per-application table holds only permanent names, offsets, keys and lengths: no Berkeley code, byte patterns or extracted serial numbers; no GEOS software in the repository or releases; wording in code, docs, release notes and posts says "use your licensed applications", never "crack" or "unprotect", and never advertises running unlicensed copies; jump table repair (1) stays in the normal kernal (it is general robustness). Disclaimer (user, 2026-10-29): README, DESIGN and the Settings card state that the measures are only for applications of which the user owns a licensed copy; on screen, switching the bypass on shows once (and the card always shows in small text): "For applications you own a licensed copy of. GEOS software is still under copyright; use is your own responsibility." The refusal notice repeats the first sentence. Background: pagetable.com 149 ("Copy Protection Traps in GEOS for C64") and 240 ("Inside geoWrite 5: Copy Protection") **Decided (the user, 2026-11-19, before Beta 1):** the full design is built now; the card is a tenth page "Serials" in GeoUltra Settings (the side list's rows 14 dots apart so ten fit); `[serials]` keys are the class only (`geoWrite=58B5`: every version, any case, trailing spaces ignored); a change takes effect at once (Settings hands the INI text to the kernal on Save, a new engine call). **Steps:** (S1) kernal: `[serials]` parsed into REU bank 17 `$F000` (a count, 32 entries of 12 characters and a word) at the cold start and by `FE_SERIALS`; GetSerialNumber asks it first (the running application's class: the task name); (S2) Settings: ten pages; (S3) the card: the number in use and its source, the choice (own boot disk / fixed / GeoUltra default), the bypass switch with its disclaimer, the list with Add (by hand) and Remove; (S4) Add from a boot disk's image ("Find on drives") and from GEOMERGE; (S5) the refusal notice after a failed start, opening the card with the application filled in; (S6) re-key with a backup. **S1-S3 done (2026-11-19):** src/kernal/serials.s: module 126 parses `[serials]` into REU bank 17 `$F000` (at the cold start from SETTINGS.INI's text, mount.s module 122; and by FE_SERIALS, 36), module 127 looks the running application's class up for GetSerialNumber (which now asks it first; the system's own number moved into module 127 to fit the resident kernal); tests/engine/serials.py (VICE). Modules 126 and 127 were the last numbers overlay.s reached (one asl: 0-127); since 2026-11-26 the loader takes the carry into the bank, so modules 128-254 follow in REU bank 3. Settings: ten pages, the side list from y 16 (rows on whole cards for the mark's colours, so not 14 dots apart as first chosen: the same room by starting higher), the Serials page (pser.s; s9.py); "GeoUltra" is written as `serial=4755`, GeoUltra's own number (`SERIAL`, now in geos.inc), so the kernal needs no new key (the cold start's code had no room for one). **Decided for S5-S6 (the user, 2026-11-19):** S5 recognises the known refusal texts when DoDlgBox shows them (a short list of fixed texts, no application code) and then offers "Settings > Serials" with the application's class filled in; S6 re-keys the selected `[serials]` application (only with the bypass on, in bypass.s): its file found on the drives, a CVT backup in `GEOULTRA/backup/<name>.cvt` first, its stored serial changed to the one GeoUltra gives, the `[serials]` line then removed. S4's GEOMERGE route waits for a sample (where it keeps the number is not known here). **S4 done (2026-11-19), the boot disk route:** "from disk" on the Serials page finds the first drive A-D with GEOS 2.0's GEOBOOT (as the cold start: its 83rd block, offset 183), names the drive and number and asks the class: `[serials] class=that number` (s9.py: drive A's GEOS disk, 58B5). **S5 done (2026-11-19):** DoDlgBox's SaveState (module 11) hands the box to serials.s module 127, which compares its DBTXTSTR and DBVARSTR texts (style codes skipped) with the known refusals (geoWrite 2.1's "Please reboot your system", its showError through DBVARSTR r5, read in mist64/geowrite for behaviour only) and notes the running application's class in the REU (bank 17 $F1F0); the scan stops at a stale description (a desk accessory's SaveState). The desktop asks FE_SERIALS (r1 = 0) at its first tick (pickup.s Refused, before the PostScript pickup) and offers "Set it in Settings?"; Yes starts GU Settings (open.s RunE) with the class as its document: the Serials page, the number asked (tests/engine/serials.py, tests/desktop/d35.py). The user's geoWrite on the applications disk did not refuse in VICE (its key state unknown), so the tests show the box themselves. **S6 deferred (the user, 2026-11-19):** re-key needs each application's own layout (only geoWrite 2.1's is known, from mist64: the number XOR $DE in a block of its first record, a copy in the install disk's BAM); `[serials]` and the refusal notice already let keyed applications run without changing a file, so re-key moves to the list after Beta 1, an application at a time once its layout is known |
| Clock | Ultimate real-time clock through UCI (`DOS_CMD_GET_TIME`) at every boot; optional NTP sync through the Ultimate's network |

## Cartridges

**C64, Megabyter (type 86).** `$DE00` selects one of 128 8 KB banks at
`$8000-$9FFF` (VICE: 1 MiB, 7 bits; the Ultimate allows 256 banks, but we
stay at or under 1 MiB). `$DE02` bit 1 = EXROM, bit 0 = GAME (set = active);
`$02` switches the cartridge off. The I/O must be visible in `$01` before
writing either register. VICE 3.10 has no TwoMegabyter (type 87); VICE
trunk r46306 (2026-10-27) still only has `megabyter.c`.

**C128, Ultimate type 1 subtype 2** (firmware `c64_crt.cc`,
`all_carts_v5.vhd`): external function ROM in 32 KB banks at `$8000-$FFFF`,
bank select at `$DF7F` (7 bits), a register at `$DF7E` (`ram_bank`, 3 bits,
purpose to be checked), REU and UCI allowed, Ultimate Audio blocked. It does
not pull EXROM/GAME, so the C128 stays in 128 mode and autostarts through the
function ROM's `CBM` signature; the MMU only maps it on request, so it never
overlaps GEOS 128's RAM. U2/U2+ only. Not in VICE (VICE has generic
16/32 KB function ROMs): VICE tests use a generic 32 KB ROM plus an REU image.

**Boot.** The cartridge is a boot ROM, not a runtime ROM: at cold boot it
copies its whole content into the REU (REU DMA straight from the ROM
window, verified on the U64 and in VICE 3.10), switches itself off and starts the kernal from
the REU. After a reset it restarts, finds a valid signature in REU bank 1
and restores the running system and the not yet written back drives from
the REU (warm boot in under a second); only a power cut loses unsaved data.

## Ultimate settings (`.cfg`)

Each cartridge ships with a `.cfg` of the same name next to it
(`geoultra64.crt` + `geoultra64.cfg`, `geoultra128.crt` +
`geoultra128.cfg`). Firmware 3.15 loads it automatically when the `.crt`
is started from the Ultimate's file browser (in memory only; the user's
saved settings stay untouched). Format and item names as the Ultimate's
own "Save settings"; values checked against the U64-II (firmware 3.15a,
REST `/v1/configs`, 2026-10-28):

```
[C64 and Cartridge Settings]
Command Interface=Enabled
RAM Expansion Unit=Enabled
REU Size=16 MB
[U64 Specific Settings]
Turbo Control=U64 Turbo Registers
Turbo Control=C64U Turbo Registers
CPU Speed=64
```

- The firmware silently skips lines it cannot apply, so one file serves
  every device: the second `Turbo Control` line is for the C64 Ultimate,
  the U64 section is ignored on a U2+. `CPU Speed=64` does not exist on the
  U64 and Elite I (maximum 48): the kernal sets the speed itself through
  the turbo registers (`$D030`/`$D031`, index 15 = the device's maximum),
  so the `.cfg` value is only the start value. Check the file against real
  devices with a `checkcfg` target (the u64-bbcbasic `tools/checkcfg.py`
  pattern).
- The C128 `.cfg` has only the C64 and Cartridge section (no turbo on a
  U2+).
- **Start-up check** (as in u64-bbcbasic): the `.cfg` is not loaded when
  the cartridge starts another way (REST `run_crt`, the Ultimate's
  start-up cartridge setting, VICE). The boot ROM checks for the UCI
  (unlock sequence `$D038`/`$D036` if needed), an REU of 16 MB and the turbo
  registers; if something is missing it writes the same settings to
  `/Temp/uci_config.cfg` and applies them with UCI control command `0x50`.
  It only does so when needed: changing REU settings may clear the REU,
  which would destroy what reset recovery relies on. If the UCI cannot be
  reached, a text screen tells the user to enable the Command Interface.
- Turbo runs at maximum by default: GeoUltra has no IEC transfers in its own
  drives, and the CIA timers keep real time under turbo (measured in
  u64-bbcbasic), so jiffy and process timing are unaffected.
- **Built (2026-10-30)**: `src/cfg/geoultra64.cfg` (copied to
  `build/geoultra64.cfg`; `make checkcfg` checks it against the Ultimate
  in `.env`: repeated items are per-device alternatives). The start-up
  check is `TurboInit` in the cold start (after the mounts, before a
  resume): when `$D031` reads `$FF` it writes only the two Turbo Control
  lines to `/Temp/uci_config.cfg` and sends control `$50` without payload
  (a payload is taken as the file name); REU and Command Interface are not
  touched (they are on already when the boot got this far, and applying
  REU settings might clear the REU). On the U64-II with Turbo Control
  saved "Off" and the cartridge started from the flash setting: status
  "89" (the C64U line skipped), Turbo Control "U64 Turbo Registers" in
  memory, the saved settings unchanged. Then `$D031` = `$8F` (maximum,
  badline stalls off); `InitForIO`/`DoneWithIO` switch to 1 MHz and back
  around serial-bus work. Per application (overlay module 16,
  `speed.s`, from the gate at the start of `LdApplic`): 1 MHz for the
  permanent names listed in SETTINGS.INI `[system] slow=NAME` (one per
  line, up to 6, matched as the start of the permanent name, case as in
  the file header), full speed for all others, so the desktop gets full
  speed back; `turbo=off` switches turbo off, `turbo=N` (0-15, user
  2026-11-05: gush's `turbo -s N` writes it) starts at that speed step. `[time]` (user 2026-11-05): `ntp=server`
  syncs the clocks at every cold start and is the default of gush's
  `ntp`; `offset=` seconds from UTC (signed). The list lives in REU bank
  3 at `$FF00` (padding of the cartridge image, filled anew at each boot,
  not hibernated), so a resumed session follows the current SETTINGS.INI;
  the speed in use comes back with it (`turboNow`). Measured on the U64-II with `slow=geoWrite`
  (a test only; geoWrite needs no 1 MHz): deskTop 64 MHz, geoWrite 1 MHz
  (`$D031` = `$00`), after quitting geoWrite 64 MHz again. No
  application is known yet that needs the list.

## REU map (16 MB, 256 banks of 64 KB)

| Banks | Use |
| --- | --- |
| 0 | GEOS 2.0-compatible kernal bank (reboot copy, `MoveData` scratch) |
| 1 | System: bank allocation table, mount table, dirty bitmaps, config, boot signature |
| 2-17 | ROM mirror (1 MB): kernal, all disk drivers resident, desktop, and a read-only system drive with tools, fonts and drivers as GEOS files |
| 18 | Desk accessory swap |
| 19-26 | Task slots, one bank each: the whole 64 KB RAM of a suspended task (its chip registers in bank 1); count configurable |
| 27-28 | Print spooler (and with `spool=` up to 30 more at the top of the drives' area, spool.s) |
| 29-30 | Clipboard (text scrap, photo scrap) |
| 31-179 | Drives, handed out in 64 KB units through the allocation table (until 2026-11-18: 31-187) |
| 180-187 | System fonts: GEOULTRA/FONTS.DNP, 8 tracks, read as tracks 238-245 of every drive (docs/design/DESIGN.md "System font folder") |
| 188-191 | File engine: one Ultimate listing per handle (docs/design/FILE_ENGINE.md; until the allocation table hands out scratch banks at run time) |
| 192-255 | Applications' legacy REU, one area of 8 banks per task slot (task n: banks 192 + 8n to 199 + 8n; their banks 0-7 as `ramExpSize` = 8 shows them; bank 0 is also MoveData's DMA scratch). `DoRAMOp` translates bank n to the current task's area, so applications never reach system banks, drives, task slots or each other's data |

**New defaults (the user, 2026-11-27; in the fix batch before Beta 1):**
tasks=4, legacy=512 (KB per task, as a 1750); spool=1024 was the plan,
but the U64 tests showed that the kernal gives the drives a fixed range
(banks 31-179) and the queue's extra banks come from its top, while the
unused task slots' legacy banks (192-255) do not go to the drives (an
earlier sum of 171 banks for the disks was wrong). So Beta 1 keeps
spool=128 (the user, 2026-11-27). **Done for 0.9.1 (the same day):** the
queue's extra banks come from bank 255 down, in the legacy area the task
slots leave free (spool.s Init: 64 - taskSlots x ramExpSize banks, at
most what spool= asks; the drives keep 31-179, driveLimit fixed);
Settings' REU page draws them there (s6); the default is 1 MB again.
The new-task check needs no change: task slots are fixed at the start
and the queue takes only what they leave. The drives have 149 banks: two D81s, a D64
and a DNP of about 104 tracks, with room left for an image gone into. **Planned with GUlliver and GUru
(after 1.0):** the legacy area (4 x 512 KB) is shared with GeoUltra's
network programs (the user's idea): they get their own task's 512 KB
plus the areas of free task slots (2 MB when alone), lent and given back
through a file-engine call; "new task" refuses a lent slot (asks to
close the program first); bank 0 of every task's area stays its own
(MoveData's scratch). No separate network pool.
Fixed system part: 31 banks at the bottom and 76 at the top; 149 banks
(about 9.3 MB) remain for drives. Fewer task slots or a smaller legacy size
per task (settings) give the rest back to the drives.

## Drives A-D

- One REU block driver for all drive types; geometry tables map track/sector
  to a linear offset (1541 speed zones, 1571, 1581, native). A block
  transfer is one 256-byte REU DMA.
- `driveType` = `$80 | type` (the GEOS RAM-drive convention; native = 4).
- Mount: one UCI `LOAD_REU` of the image file to the drive's bank range;
  the mount table holds path, type, REU base, size and dirty state.
- Dirty map: one bit per block in bank 1 (a 16 MB native drive needs 8 KB).
- Write-back of changed runs only: open the image with attribute `$03`,
  seek, then `SAVE_REU` that range (verified on the U64, see below).

## Native RAM drive and DNP

CMD native format: up to 255 tracks of 256 blocks; one track is exactly
64 KB, so track n = REU bank `base + n - 1` and the drive in the REU is
byte for byte a `.dnp` file. Import = one `LOAD_REU` (track count = file
size / 65536), export = one `SAVE_REU`, new = format N tracks in the REU.
Largest drive: 161 tracks (about 10 MB) with nothing else mounted and the
default task settings; a full
255-track DNP needs the later track-cache mode. BAM, allocation and
directory handling are disk driver routines in GEOS 2.0, so native support
lives in the driver; subdirectories and 1581 partitions follow the
current-directory model in the decisions table, with an extended API for
the new desktop and new applications.

**DNP of another size than the drive (investigated 2026-10-30, user's
question; built 2026-11-04: MOUNTS.INI `A=path,tracks=N`, see "Verified
on hardware").** Today a DNP always loads whole, the
track count taken from the file size (`ImageSize`), and the driver uses
only that count (`drvTracks`: locating, free count, allocation), never the
BAM header's last track (1/2 `$08`). The user's GDOS64 `ramapps.DNP` is
such a mismatch (header 191 tracks, file 69: GDOS64 saved the used front
of a larger RAM drive); it mounts and writes safely already. A drive size
of its own (MOUNTS.INI `A=path,tracks=N`, the mount dialogue, a new RAM
drive) would work like this:
- **DNP smaller than the drive:** load the file into the first banks, then
  grow it: BAM header `$08` = N, the BAM bits of the new tracks set free.
  Write-back then extends the file (to check on the hardware: a UCI write
  past the end of a file), or the drive is saved as a new image.
- **DNP larger than the drive:** load only the first N tracks. Safe only
  when the image's BAM shows no used block after track N; GeoUltra checks
  that first and refuses otherwise (the files there would be lost), BAM
  header `$08` = N. Write-back must not leave the original file with a
  header that disagrees with its length: save the N tracks as a new image,
  or write the whole file anew, after a confirmation.
- **Full or fragmented large DNPs:** a file-level import instead (files
  and folders copied one by one, packed at the front), as
  `tools/mkappsdnp.py` does on the PC; later the desktop's file manager.

## Berkeley assets to replace

System font (own 9-point font with BSW metrics: height and baseline, so
dialog layouts stay right), standard icons (OK, Cancel, ...), deskTop.
User-owned input and printer drivers keep loading as files.

## Phases

| Phase | Content |
| --- | --- |
Phases 1-3 target the Ultimate 64 family (and VICE 3.10 for what needs no
UCI).

| Phase | Content |
| --- | --- |
| 1 | Boot ROM with `.cfg` start-up check, REU manager, REU drive driver, core kernal (memory, math, graphics, processes/IRQ, input driver), turbo control, conformance harness against GEOS 2.0 in VICE |
| 2 | Text and fonts, menus, icons, dialogs, file system up to VLIR: geoWrite and geoPaint run |
| 3 | File-manager engine with gush, the shell, as its first user; desktop and tools (settings, mount dialogue, themes, mouse pointer designs), hibernation, swapping (tasks, spooler, clipboard), printing (virtual printer, PDF, PostScript, network push and the PC receiver), clock, palette |
| 4 | C64 with an Ultimate II+: same `.crt`, without turbo and palette; test UCI unlock and REU on the U2+ |
| 5 | GEOS 128 cartridge on a C128 with an Ultimate II+, 40/80 columns |
| 6 | Real IEC drives: slow universal driver, then turbo drivers (1541, 1581, 1571, CMD FD/HD) |

**Version 1.0 (the user, 2026-11-14):** Beta 1, then the rest of
phase 3 (task switching, printing, spooler, clipboard), the documents
(user manuals, technical reference, developer guide) and the serial
numbers per application (`[serials]` and the Settings card); after that
the 1.0 release. Phases 4 (Ultimate II+), 5 (GEOS 128) and 6 (real IEC
drives) and the network roadmap are 1.x and later. Order of work
(agreed 2026-11-14): a code sweep that takes "step" and "phase" out of
the code and the UI; the rest of phase 3 (task switching first, then
spooler and clipboard, then GeoUltra's own fonts (moved ahead of printing by the user, 2026-11-15), then printing); the serial numbers per
application; Beta 1; then the beta's feedback alongside the Ultimate II+
version (phase 4, mostly the same cartridge), and later the C128
(phase 5) as its own track; then 1.0. (Superseded for phase 4 by the
scope below.)

**Scope of 1.0 (the user, 2026-11-26):** the Ultimate 64 family only;
the Ultimate II+ (phase 4) becomes 1.1. Between Beta 1 and 1.0:
(1) the beta's feedback, released as 0.9.x; (2) the technical reference
and (3) the developer guide (below, "Releases and documentation"; first
versions 2026-11-26: docs/reference/TECHNICAL_REFERENCE.md and
DEVELOPER_GUIDE.md, to grow with the beta);
(4) BASIC programs on GeoUltra drives started by ToBasic itself, and
GEOS 2.0's, Wheels', MegaPatch3's and GDOS64's boot files refused there
("Still open"; done 2026-11-26); (5) the Command Interface unlock retested on the U64
after a GDOS64 session; (6) native folders without a name in their
header take the parent entry's name (done 2026-11-26); (7) the conformance menu case
where GEOS 2.0 shows "System error": a GEOS 2.0 bug or a test fault
(done 2026-11-26: a test artefact).
For a 0.9.x update (the user, 2026-11-26): `gufetch`, a fastfetch-like
gush command (an external command in /e/bin): a small logo beside the
version and build, the machine and firmware (FE_UCI; to check on the
U64 that the model is reported), speed (FE_TURBO), REU use, drives A-E
and their images (FE_MOUNTINFO, FE_DF), tasks (FE_TASK), IP address and
date; about a day with a VICE test. Decided (the user, 2026-11-26): the
name `gufetch`; a logo of gush's own characters (text, so `gufetch >
file` works); all four groups of lines (system: version, build, machine,
firmware, speed; memory and drives: REU size and use, drives A-E with
their images and free space; session: tasks, print queue, uptime since
the cold start, theme; network and time: IP address, date and time, NTP
server); always the same screen, `-s` a short text-only form for scripts.
**Own colour geoPaint samples** (the user, 2026-12-02: both, the poster
first): third-party pictures (Bruce's juggler) may be shown, not
shipped, so GeoUltra gets its own, made in Python on the PC as 640 x 720
PNGs designed for two C64 colours per 8 x 8 card and imported with
`gptool.py import --colour`, for the samples disk and colour-print
tests: (1) a GeoUltra poster (the name in a GU font, the idi8b logo in
the C64's colours, a stylised C64 with an Ultimate, feature captions;
flat colours); (2) a rendered scene from our own small ray tracer
(shiny spheres and a GeoUltra logo object on a checkerboard under a sky
gradient, dithered to the palette; original, no figure).
**Epson page height as GEOS 2.0** (the user, 2026-12-02, from Bruce
Thomas's prints): GeoUltra's Epson driver prints at exactly 80 dpi in
both directions (fine feeds, ESC J n/216", in a five-band cycle);
Berkeley's prints each 8-row band at the pins' 1/72", so its pages are
80/72 = 1.11 times taller (measured on Bruce's calendar: 295 against 265
pixels, 1.113). Plan: a Settings > Printer choice "true proportions (80
dpi) / as GEOS 2.0 (72 dpi down)", the latter feeding 24/216" per band;
proposed default as GEOS 2.0 (what users compare with, layouts made for
it); whether GU PDF follows it is to be decided. With it: Bruce's colour
print comparison and colour in GU PDF (the user, 2026-12-02: no reason
not to; GU PDF writes each page as a 1-bit /ImageMask and ignores
PrintBuffer's r2 colour bytes, which the Epson driver uses; plan: per
colour present on the page one mask of the pixels in its cards, drawn
in that colour, so black-only pages stay as they are; alternative a
4-bit indexed image with RunLength) (private/incoming/bruce/ColorPaintFile.d81, GU PDF's
geoPaint-20261129-125259.pdf: one print vivid, one pale) and a clearer
name for the colour-capable Epson driver (FX/JX-80).
**Sticks coming and going** (Bruce Thomas's question, 2026-11-29; two
sticks, the one with images pulled to add more): (1) "remove stick
safely": write back all drives, save the session, pause write-back
until the stick is back; (2) a write-back that fails because the stick
is gone keeps the changes in the REU, warns, and retries when it is back
(first check what happens now: writeback.s clears the dirty map only
after success?); (3) no silent new home folder: when none is found, ask
before creating one (now FindHome makes an empty one on the next device,
and the settings seem lost); (4) a setting for the home folder's device.
The manual's "Sticks, the SD card and removing a stick" describes the
current behaviour.
**Year 2000 for Berkeley's programs** (issue #10; the user, 2026-11-29:
auto-fix in memory; built 2026-12-02): GEOS's year is two digits;
Berkeley's programs add a fixed 1900 (`lda year / clc / adc #$6C / sta zp
/ lda #$07 / adc #0`), so geoPublish printed "1926". Werner Weicht's Y2K
patches (1999) change $6C to $D0 on disk; GeoUltra does it in memory:
LdApplic checks the class name (geoWrite, GEOMERGE, geoPublish, and
geoLaser and geoPubLaser with the same code: first 8 characters) and sets y2kOn, and while such a program runs every ReadFile
scans what it loaded (its record 0 and the overlays it reads itself with
PointRecord and ReadFile) for the sequence (y2k.s: Y2kScan resident, the
class check module 134). Desk accessories: LdDeskAcc changes the century
digits of the known Calendar versions (1.2: $0406/$0407, as Werner's
Calendar-Patch; 1.0: $067A/$067F, found here), only when every original
byte matches. `[system] y2k=off` switches it off (mount.s). Credit:
Werner Weicht's notes, Bruce Thomas. Limit: an old file's 1988 shows as
2088 in a corrected program (as with Werner's patches). Tests:
tests/apps/y2k.py; the user's geoPublish print on the U64 (December 2,
2026). Point 1 of #10 (weekdays one column off) was a half-finished save
of the calendar's text, confirmed with Bruce's corrected file.
**Programs patched for MegaPatch 3** (issue #13, the user, 2026-12-02,
low priority): such copies can use MegaPatch's kernal extensions; the
MegaPatch geoPublish prints Bruce's calendar with a small font for the
48-point title and wrong characters for the date's digits (the original
prints it right). To find out which extensions they call and whether
GeoUltra offers them or says so clearly.
**Settings: room for more pages** (the user, 2026-12-02): the page list
holds exactly 10 names (16-pixel rows from y 16 to the button line), all
in use; the planned switches (the year-2000 correction, the Epson page
height, colour in GU PDF and its backgrounds, the home device for sticks,
later MegaPatch) need room: a page list that scrolls (or two columns),
then a Compatibility page (year 2000, the protection bypass). Until then
the year-2000 switch is an INI key only.
**Colour in GU PDF, before 1.0** (the user, 2026-12-02; built and
hand-tested on the U64 the same day): per page, besides the 640 x 752
image mask, two 80 x 94 images over the Ultimate 64's default palette
(/Indexed): the cards' background colours (paper, drawn first, whole) and
their ink colours, which the mask stencils (PDF 1.3 explicit masking,
/Mask): the page looks like the screen. The user's first choice was ink
only; the juggler showed that geoPaint pictures keep their colour in the
backgrounds (black ink on 7199 of 7200 cards), so backgrounds too (the
user, the same evening); a switch to leave them out can come with the
Settings pages. Kernal: FE_PDFCOL (enginepdf.s, modules 136-137): each
band's 80 colour bytes (PrintBuffer's r2, a pointer, as geoPaint passes
it; HG2G's text describes an older convention) into
GEOULTRA/print/gupdf.tmp at band x 80; at the page's end the driver
closes its PDF and the kernal writes the low nibbles, then the high
nibbles at its end (the Ultimate's "open always" starts at 0: SEEK to the
length the driver gives; the new length back in r0/r2L), gupdf.tmp
deleted. Driver: five objects a page (mask, paper, ink, content, page);
its PDF texts moved into the script files on drive E (a table of words,
W_*), write buffer 760 bytes. geoPaint passes colours only in its colour
mode, which a document's header byte $86 (1) switches on at load (a
"color on/off" item in its options menu). Tests: tests/print/pdfsim.py,
the U64 variant of prnu64.py with the 16 colours as bars; the user's
juggler print.
**Speed sweep at 1 MHz, first round** (2026-12-02): tools/dev/profile.py
(PC sampling in VICE at real speed, by routine and overlay); text by
glyph (FastGlyph: the screen address stepped, not looked up per row),
LineOp's whole cards in a tight loop (FullCards), a menu drawn in module
133: a click in the list 25 -> 15 frames (U64 with turbo off: 0.55 ->
0.33 s); the user: "spectacularly faster at 1 MHz". BitmapClip and
BitOtherClip moved to module 135 for the room (72 bytes free in CODE).
**Test to fix (2026-12-04):** tests/apps/y2k.py is unreliable in VICE:
geoPublish's ReadFile of record 5 in its hook sometimes takes minutes
(b26, b27, b29 in test-desktop's parallel runs; once alone too, 3 of 6),
other times seconds. The correction itself works (the user's hand test,
2026-12-04). **Found (2026-12-05):** the test's own hook set the PC
wherever VICE had stopped geoPublish (an interrupt, a ROM routine), so
the call could hang, by the build's stamp; now through appMain from
MainLoop (23ca832), stable.
**The Ultimate's devices** (issue #14, a tester on Discord, 2026-12-03):
the Ultimate names a USB stick after its port, so a stick in the U64's
internal port is /USB2, which GeoUltra did not know (tables of usb0,
usb1, sd). Beta 2: usb2 added to the tables (mount.s FindHome with
DEV_N, enginepath.s and engineult.s Tops, the desktop's sidebar code
'2', gush's drive slots 9). Planned (the user, 2026-12-03, before 1.0):
the devices from the root listing, as the UCI library's uii_scan_media
reads it: the file engine takes any first part that is not a GEOS
drive letter as a device; the sidebar and gush keep a name per line
instead of a one-character code; the home searched USB*, SD, then
others (never Temp; Flash and network links to decide); the cold
start's search moved out of INIT (full) into a module.
**Speed sweep, step 2** (2026-12-03): tools/dev/profile.py measures any
action (frameCount until MainLoop idles): the file menu 40-56 -> 37
frames (VerticalLine's address once per card); a drive's list 89-180
frames, of which overlay loads 10-14%: drive A's list cost 453 module
loads (module 22 the file engine 165, 81 85, 28 50, 55 49). Tried and
dropped: leaving the called module in the slot after OvlCall when the
stub and its caller are resident ("System error near $9EDB"): a module
that calls a resident routine with a plain jsr, which then calls another
module, returns into the wrong module; safe only with the whole stack
checked. Better candidates: fewer engine calls per list (a batch
call), or the busiest pairs of modules merged.
**A sample GeoUltra leaflet in geoPublish** (the user, 2026-11-28: only
after all other work for 1.0 is done): generated on the PC, not laid out
by hand. The geoPublish document format is not described publicly; plan:
map it from small documents made in geoPublish on the U64 (record 0 page
and fonts, page records with regions, record 53 bitmaps; the text is a
separate geoWrite 2.1 file, `mdgw.py`), write it up in
docs/reference/GEOPUBLISH_FORMAT.md, then a tools/dev generator from a
TOML recipe, in GeoUltra's own fonts so the sample can ship; test by
printing through GU PDF. Reference documents: Bruce Thomas's calendar
(private/geopublish, not to share).
**PostScript from geoPublish documents** (the user, 2026-11-28; with the
leaflet, as it needs the same format knowledge): "make PostScript" is
offered for geoWrite documents only (ctxmenu.s, class "Write Image V2");
a geoPublish document (class "geoPublish Doc V1.0") gets no such item,
and its text file is a geoWrite file, so the item there converts the loose
text without the page layout. First to investigate (the user: Berkeley's
geoPubLaser, in the apps DNP's Publishing folder, prints geoPublish
pages as PostScript for a LaserWriter): how geoPubLaser sends its
PostScript (RS-232 on the user port, the serial bus) and whether GeoUltra
can catch that stream into a .ps file on the stick, as GU PDF does for
pages; that would give PostScript from geoPublish without our own
converter. Otherwise, once the format is mapped, gwps-style
PostScript of the page (regions, text in the document's fonts, graphics,
lines), from the desktop and gwtool. Until then printing through GU PDF
is the way to a PDF of a geoPublish page.
**The web browser, GUlliver** (after 1.0, first on the roadmap; the
user, 2026-11-26): a GEOS application, pages through FrogFind
(frogfind.com: a search engine for old computers whose proxy turns pages
into simple HTML over plain HTTP); a window with the page in GU fonts,
links clicked, a scrollbar, an address line, back and forward. Pages and
history in REU banks lent at run time from the drives' free area (the
dynamic REU room, built first). Besides showing a page: save it as a
geoWrite document (gwgen's layout), print it through the queue,
bookmarks, downloads of linked files to the stick. The name GUlliver
(the user's choice) is to be checked against existing software first.
Decided as well (the user, 2026-11-26): Gopher is a mode of GUlliver
(the same rendering and history), not a program of its own; the BBS
terminal stays its own program, later, named **GUru** (the user's
choice; to be checked against existing software too). Both are built on
one shared
core (src/inc includes and overlays): the TCP layer through FE_UCI,
downloads through the file engine with CVT conversion, and one address
book (http://, gopher://, telnet:// entries in one file); a telnet://
link in GUlliver starts the terminal with that address, as the desktop
starts a program with a document.
After 1.0: the PC tools GUI, re-keying serials (S6), the web browser
(FrogFind), dynamic REU room for applications, `geosdisk shrink`,
ejecting the cartridge, the network roadmap, phases 5 and 6.

**Releases and documentation (the user, 2026-11-12):**

**Documentation round before Beta 1 (the user, 2026-11-19):** user
documents first: one user manual (docs/manuals/GEOULTRA_MANUAL.md: install,
boot, desktop, Settings, gush, printing, fonts, serials, known limits;
gathered from the per-topic manuals), docs/manuals/TOOLS_MANUAL.md (the PC
tools users benefit from: gwtool, gptool, mkappsdnp), the README up to
date, PDFs through pandoc; the technical reference and developer guide
after Beta 1. The sample brochure and the quick start guide are geoWrite
2.1 documents generated directly by a script from a description (text,
GU fonts, pictures such as the splash logo and screenshots), not through
Word.
**Done 2026-11-19:** docs/manuals/GEOULTRA_MANUAL.md (the desktop and gush
manuals folded in), docs/manuals/TOOLS_MANUAL.md (the gwtool and gptool manuals
folded in), the README, `make docs`. The samples (`samples/`, `make
samples`): tools/gwgen.py makes geoWrite 2.1 documents from a TOML
description, laid out with gwps and the GU fonts so pages break where
geoWrite breaks them; the brochure (5 pages, 7 pictures), the quick
start guide (2 pages) and a letter, with the logo as a geoPaint picture
(gptool), on build/samples/geoultra-samples.d81, and the brochure and
guide as PDFs. The screenshots (samples/shots, by samples/shots.py in
VICE) show only GeoUltra's own content: no Berkeley icons, and not the
user's serial number.

**The geos menu (the user, 2026-11-20):** one fixed line, "GeoUltra ▸",
a submenu with GeoUltra info, settings, gush, print queue, reboot (the
session kept, FE_REBOOT Y = 1), reboot fresh (as C= at the start) and
BASIC (ToBASIC, the drives written back); reboot fresh and BASIC ask
first. Three more lines for desk accessories; settings and gush stay on
the toolbar, the print queue on its indicator. No kernal room needed
(desktop overlay code). To build after the clean-room rewrites.

**Version of the beta (the user, 2026-11-20):** 0.9.0-beta1 ("close to 1.0, not there yet"; the sneak peek said 0.1); fixes before 1.0 are 0.9.x, then 1.0.0.

- **Beta 1, at the end of the desktop work in phase 3** (confirmed by the
  user 2026-11-12; Ultimate 64
  family only): after two panes with drag and drop, the settings tool's
  first version (theme editor, desktop, system with REU and drives,
  pointer designs), a stabilisation step (tenth sweep, full regression in
  VICE and on the U64, a hand-test checklist for the user) and first
  user manuals. Before printing and task switching (large on their own)
  and before phase 4 (the Ultimate II+). With release notes, the
  Facebook post and blog text, and a first-look video made the
  established way (VIC-stream capture driven by a scene script, Piper
  "Alba" voice-over, title and closing cards). The video's driver
  (agreed with the user 2026-11-13): an autopilot loaded into the C64
  before the take, which moves the pointer smoothly along the scene
  list (eased paths, not jumps), presses and releases the button
  (clicks, double clicks, drags) and types, from inside GEOS (an
  interrupt-level routine through GEOS's own mouse and key variables),
  so that the recording needs one start command and no memory reads
  that disturb the picture (at most a done flag once a second).
  Done 2026-11-14: a sneak peek at version 0.1 (the repository stays
  private until the release), live at https://youtu.be/KjweEX6IJIk;
  made with tools/dev/video (autopilot.s, pilot.py, scenes.py, edit.py),
  announced on Facebook and a forum.
  Scenes: the boot and splash, the desktop (list and icon view, themes,
  two panes, drag and drop), the mount dialogue, geoWrite and geoPaint
  from folders, gush, GeoUltra Settings (themes, palette, pointer,
  time). Filmed when the hand tests, the file box drive letters and
  the Settings Drives and REU pages are done.
- **Auto-exec files at the cold start** (the user, 2026-11-14, put on
  the roadmap after a question online): as GEOS 2.0's boot runs the
  boot disk's AUTO_EXEC files (input and printer drivers, configuration
  tools) before the deskTop, GeoUltra's cold start should run those of
  drive A (or a configured drive and folder) before its desktop; today
  they can only be started by hand (GetFile handles them). Decided by
  the user (2026-11-14): a list in SETTINGS.INI, `[system]
  autoexec=/a/CONFIGURE` lines (a path with its drive and folder), run
  in that order at a fresh cold start only (not after a resumed
  session), skipped while SHIFT is held (the user, the same day: C=
  stays the resume's key alone, so a fresh start after a broken session
  still runs them; both held: a fully clean start); only GEOS AUTO_EXEC
  files; edited on a new **Start** page in
  GeoUltra Settings (a list with add (a file dialog of AUTO_EXEC files
  on A-E), remove, up and down; room there for later start-up
  choices). Kernal part built 2026-11-14 (src/kernal/autoexec.s, modules
  92-93: the list read into REU bank 1 $1C00 at the cold start's end,
  EnterDeskTop's module 0 starting the next one; U64 test autou64.py:
  two files in the list's order, a missing one skipped, firstBoot FALSE
  meanwhile and TRUE after). Settings' Start page built the same day
  (pstart.s, overlay 8: the list, add through a browser of the GEOS
  drives' folders and AUTO_EXEC files, remove, up, down; VICE test
  s7.py).
- **User manuals** (when design and functions are stable): system (boot,
  drives and images, MOUNTS.INI, hibernation, turbo, the REU), desktop
  (docs/manuals/GEOULTRA_MANUAL.md), gush (docs/manuals/GEOULTRA_MANUAL.md), settings,
  GU Folder.
- **Technical reference** (before 1.0): GeoUltra's additions to and
  changes from the Hitchhiker's Guide to GEOS, as a delta document: the
  information block and signature, the extension jump table, the file
  engine API, folders and long names, native drives, the REU map and the
  applications' REU, hibernation, turbo, the input driver's right
  button, CVT, the file formats (MOUNTS.INI, SETTINGS.INI, themes),
  compatibility notes.
- **Developer guide** (separate, before 1.0): detecting GeoUltra and
  using its additions from a program, gush's external commands
  (docs/reference/GUSH_COMMANDS.md), the geos-oscar64 C library, building and
  testing.

## Roadmap: network and Ultimate applications (the user, 2026-11-12)

The public summary of what is planned and known is docs/ROADMAP.md
(since 2026-12-02); this record keeps the details.

On the roadmap (the user, 2026-11-12: all of them), after the first
release; the order below is the suggested one (smallest first, each
building on the one before), to be fixed when phase 3 ends. The Ultimate
gives TCP and UDP sockets (UCI
network target: connect, read up to a packet of 896 bytes, write; no
listening sockets in firmware 3.15) and an HTTP target (firmware 3.15;
the library's functions are untested on hardware, and a raw exchange
does not show the server's status code).

- **Telnet BBS client with PETSCII and colour: feasible, medium scope.**
  The cleanest way is for the terminal to switch the VIC to text mode
  with the machine's own character ROM while it runs (exact PETSCII, 16
  colours per character, hardware scrolling help; no glyphs copied) and
  back to the GEOS bitmap for its menus and dialogs, GEOS's interrupt
  and processes running on. A bitmap renderer (40 x 25 in 8 x 8 cells,
  one colour pair per cell, as PETSCII has) would also work, with REU
  DMA for scrolling. Needed: PETSCII control codes (colours, reverse,
  cursor, clear), a minimal telnet negotiation (IAC answered with
  refusals), its own keyboard reading for the C= and SHIFT graphics keys
  (GEOS's driver turns C= + key into shortcuts), a phone book, and
  downloads (XMODEM, Punter) through the file engine onto any drive.
  Speed is not the problem: the socket delivers far faster than a modem.
- **A light web browser for HTTP sites: feasible, larger scope.** The
  target (the user, 2026-11-12) is exactly the sites made for old
  machines: FrogFind (search and modern pages simplified, served over
  HTTP) and the like (68k.news, text-only sites). HTTPS: research on
  supporting it in the Ultimate's firmware is going on (the user); if it
  comes, the browser takes it through the firmware, not on the 6502. GEOS suits the
  rendering: proportional fonts, bold and italic, headings in larger
  sizes, word wrap, links as underlined text. Pages kept in the REU (16
  MB) and parsed as a stream; HTTP/1.0 over a raw TCP socket (status
  codes and redirects); UTF-8 folded to the GEOS character set; forms
  only as simple search fields; images left out (alt text), at most
  small ones later. A Gopher client is the cheap first step: plain text
  and menus, the same rendering and history, a fraction of the work.
- **The terminal in GEOS's look (the user's question, 2026-11-12):**
  keeping the menu bar and the task bar, in hi-res, is possible: the
  GEOS bitmap's colours go per 8 x 8 cell, as PETSCII's per character
  (one background), so a 40-column grid on the cells keeps every
  character's colour exactly; the glyphs drawn into the bitmap from the
  machine's own character ROM at run time; scrolling by REU DMA. The
  cost is rows: the menu bar (2 cell rows) and a status or task bar (1)
  leave 22 of a BBS's 25. Suggested: a 40 x 22 window on the bottom
  rows as the normal view, plus a key for a full 40 x 25 screen (the
  menu back by key or the pointer at the top); to settle in the
  terminal's design round.
- **Decided (the user, 2026-11-13): ANSI with 80 columns in a 4 x 6
  font**, the 4x6 font of the u64-bbcbasic project (`src/fonts/4x6.bdf`:
  X11's misc-fixed 4x6 by Janne V. Kujala, public domain; credited in
  the source and the README): 80 columns fill the 320 pixels, 6-pixel
  rows give 33 rows in 200 lines (25 of a BBS beside the menu and the
  task bar); the colour clash of two characters per cell as described
  below.
- **ANSI as well (the user's question, 2026-11-12):** the colours fit:
  ANSI gives each character a foreground and a background, a hi-res
  cell has exactly one of each (also the 16 backgrounds of "iCE
  colours"); with an Ultimate 64 palette the 16 VIC colours become the
  PC's 16 (exact, as the theme palettes), on an Ultimate II+ the
  nearest VIC colours. The character set (code page 437's box drawing
  and blocks) must be own drawings, 8 pixels high (clean-room: not the
  PC's font). The limit is width: ANSI is 80 columns, 320 pixels give
  4-pixel characters, two per colour cell, so two neighbours of
  different colours clash (plain text and menus mostly fine, detailed
  art not). Suggested: both views by key: 80 columns (4 x 8 glyphs,
  the whole width, the cell's colours from one of its two characters)
  and 40 columns (8 x 8 glyphs, exact colours, the view panning with
  the cursor or the mouse); 22 rows beside the menu and the task bar,
  the full-screen switch for 25. The C128's VDC has 80 columns but in
  text mode one background for all characters; its bitmap mode has
  cells as on the C64. Speed (the user, 2026-11-12): the C128 runs at 2
  MHz at most and reaches the VDC through two registers, a byte at a
  time, while the U64's turbo makes software drawing and scrolling
  cheap; the U64 is the better target. To decide later (the user).
- **The order** (in rising order of scope; the browser last, after the
  Gopher client and the terminal):
  1. *Fetch* (a gush command first, a dialog later): a file from an
     HTTP URL onto a drive or the Ultimate, CVT files converted as with
     copy. Small; gives access to GEOS software archives.
  2. *A plain text editor* for files on the Ultimate and SEQ files
     (MOUNTS.INI, SETTINGS.INI, themes, read-me files): those cannot be
     opened from the desktop now. Small to medium, reuses the desktop's
     fonts and dialogs.
  3. *A calendar desk accessory* on the NTP clock (month view, the
     date's day of the week). Small.
  4. *A music desk accessory on the Ultimate 64's Ultimate Audio* (MOD
     files played by the hardware, so GEOS keeps running; the library
     has the MOD player). Small to medium; U64 only.
  5. *A Gopher client* (above), as the network's showcase before any
     browser. (Since 2026-11-26: a mode of GUlliver, which comes first
     after 1.0; see "Scope of 1.0".)
  6. *The BBS terminal* (above).
  7. *The web browser* (above), on the Gopher client's rendering and
     history.

## Verified in VICE

- 2026-10-28: GEOS 2.0's own deskTop, loaded and started by GeoUltra's
  `EnterDeskTop` from an REU image drive (VICE 3.10, harness REU image),
  runs on the GeoUltra kernal: menus, disk, printer and trash icons, the
  notepad with all files, icons and names as on GEOS 2.0 (no clock yet;
  one title bar pattern differs, see the open points).
- 2026-10-29: geoWrite 1.1 and geoPaint 1.1 (GEOS 1.2 applications disk)
  start from REU drive B (`tools/dev/harness/apprun.py`): geoWrite creates a
  document and takes typed text, geoPaint creates a picture and draws
  pencil strokes; geoWrite's "Open" lists its documents with DBGETFILES
  and opens the selected one. The file list scrolls with GeoUltra's own
  arrow icon (six desk accessories on drive B).
- 2026-10-29: `ToBASIC` gives the same BASIC screen as GEOS 2.0 (`PRINT
  7*6`), `SYS49152` (`BootGEOS`) reboots GeoUltra with drive A mounted.
- 2026-10-29: writing to a native drive (DNP): `make test-native` saves,
  reads back and deletes sequential and VLIR files, grows the directory
  and checks that BAM changes without `PutDirHead` are dropped; geoWrite
  2.0 from the user's ramapps.DNP creates a document ("GU native doc",
  VLIR, type 7) and takes typed text.
- 2026-10-29: writing to a 1571 drive (D71): `make test-d71` on an empty
  D71 formatted by the test: save, read back, delete, BAM changes dropped
  without `PutDirHead`, directory growth, and `SetNextFree` sequences
  across both sides matching a model of GEOS 2.0's 1571 driver.

## Verified on hardware

**Reported by users after Beta 1 (2026-11-27, Facebook):** a stock C64
(breadbin) with an Ultimate II+L runs GeoUltra at 1 MHz: the user's
original GEOS applications work once the serial is set, desk accessories
start quickly, printing the brochure to PDF takes its time (as at
1 MHz). Phase 4 (the Ultimate II+) may therefore be mostly testing and
documentation (1 MHz timings, the .cfg's U64 lines ignored, no turbo or
palette). Not tested by us; documentation says "reported working" only.

Firmware baseline: 3.15a (GideonZ/1541ultimate tag v3.15a, 2026-09-12).
The C64 Ultimate numbers its firmware itself (2026-11-18, from its
changelog-1.2.1.txt and the 1541ultimate repository): 1.0.0 is 3.14,
1.2.0 (2026-09-10) matches 3.15a (the same 37 time zones), 1.2.1
(2026-11-07) a later master build (SoftIEC rework, "UCI Only", 66 time
zones; master still says "3.15a"). Gideon's printer queue work (merged
2026-11-12/13) is newer than 1.2.1. A user's report after Beta 1
(2026-11-27, Facebook): on a C64 Ultimate with firmware 1.1.0 starting
geoultra64.crt gives "This command is not supported on this
architecture": the firmware's cartridge loader (c64_crt.cc) returns
SSRET_NOT_IMPLEMENTED for a type it does not know, and the Megabyter
(86) came with 3.15 (C64U 1.2.0). The requirement now names both
numberings; the .cfg's Ultimate 64 turbo line is ignored silently on
1.2.1 (the user). Not tested on a C64 Ultimate yet;
worth a check there: the UCI drive list (1.2.1 adds the SoftIEC drive
and the printer to it).

Smoke tests in `tests/smoke/` (`make smoke-vice`, `make smoke-u64`), run
2026-10-28 on the Ultimate 64-II (firmware 3.15a) and in VICE 3.10:

| Check | Result |
| --- | --- |
| Right mouse button (2026-11-11, the user's hand test, tests/desktop/mouse2u64.py): the U64's USB mouse as a 1351 in port 1 | Passes: four right presses each seen in `guMouse2` ($80 -> $40 held -> $C0 released, the press kept), the left button only in `mouseData`; the context menu can use it |
| REU DMA reads the Megabyter ROM window (banks 1-7 stashed from `$8000`, compared with the CPU's view) | Pass on the U64 at 1 MHz and at 64 MHz (manual turbo), and in VICE 3.10 |
| The REU keeps its content across a reset | Pass: signature and boot counter survive `machine:reset`, and also starting another cartridge with `run_crt` |
| The Megabyter cartridge autostarts again after a reset | Pass (the basis of reset recovery) |
| `SAVE_REU` after a seek writes at the file position | Pass: 256 bytes written in place at `$1000` in a 64 KB file opened with attribute `$03` (read/write, existing), size unchanged |
| `LOAD_REU` after a seek reads from the file position | Pass (the basis of the later track-cache mode) |
| Disk images open and load into the REU whole (`tests/smoke/gud64.c`, 2026-10-29): `OPEN_FILE` with `$01` (and `$03`) then `LOAD_REU` | Pass for a D64 in `/Temp`, and read-only from the USB stick for a D64 (174 848 bytes), a D81 (819 200) and a DNP (4 521 984); headers (18/0, 40/0, 1/1) correct in the REU. The UCI manual's note that a read-open of a disk image returns `89,NOT A DISK IMAGE` does not hold on the U64-II with firmware 3.15a (corrected in library 1.4.3). The firmware's GEOS RAM disk trial load (`$41`) returns `91` |
| Write-back (2026-10-29, test copies in `/USB0/GEOULTRA/test`) | Pass: a block written on drive B (D64) reached the image a few seconds later, only that block changed, size unchanged; two separate blocks on drive A (D81, first and last block) likewise; the backup in `GEOULTRA/BACKUP/` equals the image as mounted; after a reset with an unsaved change the session was kept and written back. The firmware's copy command (`$0B`) copies into a folder, keeping the name |
| GeoLudo (2026-11-15) | Pass on the U64-II, firmware 3.15a: the user's own GeoLudo (build 20230302-1343) from drive C (the apps DNP, Games folder), started in a new task through FE_TASK as the desktop's "open in new task" does; a game with four AI players, File > Save, six throws, File > Load restores the board pixel for pixel (tests/apps/geoludou64.py; VICE: tests/apps/geoludo.py, from a D81 root and from a DNP folder). Found: drive C had GeoLudo's older build (geoludo.cvt of 2023-02-28, ~/git/ludo), which does not reopen its VLIR file after a save ("VLIR file error / Reading record 1" in a folder, the same on a pre-task-switching build): replaced on C by the D81's build (private/apps.toml now takes it from the D81). GeoLudo's own D81 gives its directory entry a size of 1 block (shown so by GeoUltra too); its saves are type $01 (SEQ without the closed bit), GeoLudo's header. A 16-character save name overflows GeoLudo's name field: GetString drops the last character, as GEOS 2.0 does |
| Themes with original programs (2026-11-15) | Pass on the U64-II, firmware 3.15a, theme Night (tests/apps/themeu64.py, screens repainted with the theme's palette for viewing): the desktop dark; geoWrite 2.1 (drive C) and GeoLudo start in GEOS's colours (dark grey on light grey, `programs=` not set), which Night's palette turns into near black on a cool light grey: readable, GeoLudo's pawns and board in Night's shades, the border the theme's. Not tried yet: a theme with dark `programs=` colours |
| geoWrite documents (2026-11-15, VICE) | tests/apps/geowrite.py: geoWrite 1.1 creates a document, takes typed text, file > close saves it, Open shows the same text pixel for pixel, an edit at its start is saved and shown again, quit leaves the document on the disk (FindFile) |
| Palette control (2026-11-11) | Pass on the U64-II, firmware 3.15a: `GET_PALETTE`, `SET_PALETTE` and `RESET_PALETTE` through `FE_UCI` (control target 4); the desktop's theme palettes (tests/desktop/d7u64.py). Not yet released for the C64 Ultimate |
| Boot mounts from `MOUNTS.INI` (2026-10-29) | Pass: the first boot created `/USB0/GEOULTRA` with an empty list (`[drives]`); with `A=/USB0/Geos/GEOS64.D81` and `B=/USB0/Geos/neos-mouse-driver-for-geos.d64` both images loaded into the REU (banks 31 and 44), the kernal opened drive A ("GEOS 64"), and GEOS 2.0's deskTop, started through `EnterDeskTop`, showed both drives and the D81's 45 files |
| Serial number and applications (2026-10-29, test copies: A = GEOS64.D81, B = ramapps.DNP) | Pass: the cold start read the user's serial (`$58B5`) from GEOBOOT on drive A; geoWrite 2.1 from drive A starts without the "same GEOS disk" refusal, geoWrite 2.0 from the native drive B starts (both to their start dialog, launched with `GetFile` through `appMain`) |
| Clock from the Ultimate's real-time clock (2026-10-29) | Pass: after the cold start GEOS showed the Ultimate's date and time (`DOS_CMD_GET_TIME`, "2026/10/29 18:44:..."); a first try showed the next day: `ClockInit`'s read of the TOD hours left the TOD latched on 12 AM, so the first `TimeUpdate` saw an afternoon hour on a morning clock (fixed: `TodSet` reads the tenths first) |
| Hibernation core (2026-10-29) | Pass: `HibSuspend` (called through `appMain`) wrote `GEOULTRA/HIBERNAT.BIN` (720 896 bytes); after a change in RAM and on the screen and a reset, the cold start resumed the session (the change gone, the code after the call running on, the clock continuing from 00:00:53 to 00:01:10), the file deleted. Quiet moment: after a marked change and about 10 s without input the file was written by itself, and resumed after a reset. The power cycle itself not tested yet |
| Hibernation, real power cycle (2026-10-30) | Pass after three fixes. Boot from the U64's flash (Cartridge = geoultra64.crt, REU and Command Interface saved), drives A/B on test copies, the deskTop with an icon selected, 30 s quiet: `HIBERNAT.BIN` written; power off about 5 s and on: the deskTop came back with the icon still selected, the file deleted, the clock right. With C= held: a fresh start (banner, drives mounted, file kept). Found on the way: (1) at power-on `/USB0` appears seconds after the C64 starts: `FindHome` made a second, empty home on SD; it now searches up to 10 s first. (2) The U64 keeps the REU on the board: after the power-off the old mount table still had its signature, with noise elsewhere and a noise bit as "unsaved changes", and was kept on every boot (no drives); `KeepDirty` now checks every entry. (3) `ClearTable` never cleared the table (`ldx #$9F` / `bpl`), and the paths of unused drives kept old REU contents, so the session's mounts never matched after a power cycle; both cleared now. (4) Right after power-on the Ultimate's clock reads 2025/01/11 until its network time: a year before 2026 is taken as not set, the session's time goes on, asked again each minute (`RtcCheck`). U64 firmware 3.15a has US daylight-saving dates for "Western Europe" (CEST until 1 November); fixed upstream (1541ultimate `cea55764`, issues #659/#660), not in 3.15a |
| Drive E with the deskTop (2026-10-30) | The deskTop showed drive A as "GEOULTRA SYSTEM" and asked for that disk: searching E's directory replaced `curDirHead`; now kept in REU bank 1 `$1800` meanwhile. GU Folder does not appear in the GEOS 2.0 deskTop's geos menu: traced in VICE, the deskTop never calls `FindFTypes` for desk accessories (at its start only once, for type SYSTEM; opening the geos menu calls no kernal routine); it lists the desk accessories of the open disk from its own directory reading. Left so (getting them in would mean adding drive E's files to every disk's directory, which the deskTop would then offer to copy, rename and delete): GeoUltra's own desktop will list drive E's desk accessories; meanwhile GU Folder can be copied to a disk (`build/tools/gufolder.cvt`). Applications that use `FindFTypes` (geoWrite) show it |
| DirMaster and native folders (2026-10-30) | DirMaster's DNP (folders TEST/INNER, a file) read by GeoUltra: entering, the file found, up and to the root. GeoUltra's folder with a file opened by DirMaster, Validate clean. Header byte `$26` (entry offset) is the same in both (offset of the type byte). DirMaster leaves `$04-$13` (name), `$24/$25` and "1H" empty; GeoUltra fills them (CMD layout); DirMaster shows our name bytes where the ID should be (cosmetic). Inside a DirMaster folder GeoUltra's disk name is empty (to take the entry's name then) |
| Turbo (2026-10-30) | Pass on the U64-II: after `TurboInit` the CPU reads `$D031` = `$8F`, and a 64 200-cycle loop (the method of the Ultimate library's `uii_turbo_probe_max`) took 16 raster lines three times: 64 MHz (48 MHz would be about 22, 1 MHz about 1000). Code injected through `appMain` runs with `$01` = `$30`: a measurement must switch I/O on itself (a first try waited on RAM at `$D012` and hung) |
| Write-back retry (2026-10-30) | Pass on the U64: drive B's image (a test copy) renamed over FTP, the drive changed (`GetDirHead`/`PutDirHead`): the write-back failed, the drive stayed marked changed and the write-back was scheduled again every 5 s; after renaming the image back it was written within the next retry (the flag cleared, the file's time updated) |
| DNP resizing (2026-11-04) | Pass on the U64 with copies of the applications DNP (36 tracks, data on tracks 1-29): `tracks=48` mounted with 5 116 of 12 288 blocks free, `tracks=30` with 508 of 7 680 (`CalcBlksFree`, as computed from the BAM), both flagged `F_RESIZED`; after a change each write-back wrote its image anew at its size (3 145 728 and 1 966 080 bytes; the originals in BACKUP), BAM header and free blocks agreeing and all 183 files byte-identical to the source; `tracks=20` on the 30-track image was refused (drive not mounted, file untouched) |
| GeoUltra Settings writing SETTINGS.INI (2026-11-12, step S1) | Pass on the U64 (tests/settings/s1u64.py, 6 checks): started from the desktop, two Desktop-page options clicked, Save wrote the file through SETTINGS.TMP with the two keys changed and every other line (a comment, [favourites]) byte for byte as before; OK went back to the desktop, which started with the chosen view. The user's SETTINGS.INI set aside and restored (compared) |
| Desktop regression after two panes and drag and drop (2026-11-12, build 47739f0) | Pass on the U64: d6u64 9 (mount and unmount through the desktop), d8u64 7 (copy, move, delete on the Ultimate, CVT paste), d10u64 14 (copy, move, delete on native drive C), d12u64 3 (Info on Ultimate files); the user's SETTINGS.INI kept and restored byte for byte, MOUNTS.INI unchanged. Two panes and drag and drop themselves: VICE (d13) and the user's hand tests |
| Refusing CONFIGURE (2026-10-30) | Pass on the U64 and in VICE: GEOS 2.0's CONFIGURE (it loads its own disk drivers over `$9000` and crashed GeoUltra) is stopped at the start of `LdApplic` (the GEOS 2.0 deskTop calls it directly, not through `GetFile`); the desktop is started anew and shows "Configure is not for GeoUltra" first. Returning to the deskTop instead gave "System error near $4D77", and showing the dialog before the restart also broke it: by the time it calls `LdApplic` the deskTop has dismantled part of itself |
| GEOS 2.0 system disk survey (2026-10-30, U64, the GEOS 2.0 deskTop) | PAINT DRIVERS and CONVERT V2.5 start and quit cleanly. RBOOT (BASIC type) leaves through `ToBasic`: the deskTop passes `LOAD"RBOOT",8`, which goes to the U64's real IEC drive 8 (not GeoUltra's REU drive A) and finds nothing; the session saved on the way out was resumed by a reboot. GEOS and GEOBOOT (also BASIC) take the same path. CONFIGURE: refused (above) |
| Writing to a native drive (2026-10-29, test copy of ramapps.DNP as drive B) | Pass: `SaveFile` of a 1000-byte file through GeoUltra's driver; after the write-back the image file on the stick has exactly the directory block, header, 4 data blocks and BAM block 1/5 changed, the entry and data read back from the file are right, the free count went down by 5; the backup was made in `GEOULTRA/BACKUP` first |
| SETTINGS.INI and the serial number per application (2026-10-29, a temporary SETTINGS.INI, removed again) | Pass: `serial=1234` sets the serial (geoWrite 2.1 then refuses: "Please reboot your system using the same GEOS disk"); with `protection=bypass` added, the same geoWrite 2.1 starts |
| GeoUltra cartridge boots its own kernal to the GEOS screen (phase 1 milestone) | Pass on the U64 and in VICE 3.10 |
| 1351 input driver with the U64's USB mouse emulation (Mouse Mode "Mouse", port 1) | Pass: smooth movement, clamped exactly to 0-319 / 0-199, button presses in `mouseData`, `MOUSE_BIT`/`INPUT_BIT` set |
| 1351 input driver with a real Commodore 1351 in port 1 | Pass: smooth movement, clamped to 0-319 / 0-199, button presses, no drift while the mouse lies still (15 s of identical samples) |
| Keyboard driver (matrix scan, repeat, queue, GEOS key codes) | Pass on the U64: letters, Shift, `C=` shortcuts (`$80` + key), F1/F7/F2, cursor keys, RETURN, DEL; repeat after holding; space with the 1351 in port 1 arrives as a key, not as a click |
| Processes and MainLoop dispatch | Pass in VICE (blinking process, injected mouse press reaches `otherPressVec`) |
| Printing the sample brochure from geoWrite 2.1 (the user's U64, 2026-11-25, after the fixes of that day: text past x 319 kept out of the printer driver, pictures at most 144 lines) | Pass: GU PDF A4 (5 pages right), GU Epson FX-80 (PNGs), make PostScript (ps2pdf: 5 pages right); before, the print hung on page 3 and the text after the first picture was garbled |
| The geos > GeoUltra submenu (the user's U64 and tests/desktop/d36u64.py, d37u64.py, 2026-11-25) | Pass: hibernate now, reboot (also with the .crt run from the file browser: GeoUltra restarts through its own ROM), reboot fresh, BASIC; two tasks back after hibernate now and a restart |
| Themes chosen in Settings, the blank rectangle when geoWrite scrolls up (the user's U64, 2026-11-21) | Pass |

Still to check: on the C128, REU DMA from the external function ROM
(DMA reaches bank 0 RAM only, UCILIB manual) and the maximum C128
cartridge size on a U2+, plus the purpose of `$DF7E`.

## Applications tried (2026-10-29, VICE)

Every C64 application and desk accessory of the user's "GEOS64Unkeyed"
collection (unkeyed or de-protected versions, from the USB stick),
started with `GetFile` from drive B on GeoUltra (`apprun.py`), screen
after 10 s; failures compared with GEOS 2.0 in VICE (application disk in
drive 9). Only starting is tested here, not working with the program.

| Program (permanent name) | Kind | Disk | Result |
| --- | --- | --- | --- |
| grabber basic | APP | GeoBasic (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| basic       V1.0 | APP | GeoBasic (Unkeyed).D64 | stopped at once: calls `ClearRam` with I/O on, which GeoUltra had under I/O (fixed: routines placed as on GEOS 2.0); still no start dialog, not pursued (GeoBasic was never finished and is known to be buggy) |
| geoClock-40 V1.1 | DA | GeoBasic (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GEOMERGE    V1.0 | APP | GeoCalc (Unkeyed).D64 | GetFile error `$02`, the same on GEOS 2.0 |
| geoText     V1.0 | APP | GeoCalc (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Grabber     V2.0 | APP | GeoCalc (Unkeyed).D64 | refuses: "System unter Verwendung der ... GEOS-Diskette rebooten" (German version, keyed, not unkeyed) |
| TEXT GRABBER 2.0 | APP | GeoCalc (Unkeyed).D64 | crashed in code under I/O (fixed); now the same screen as on GEOS 2.0 |
| GEOLASER    V2.0 | APP | GeoCalc (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| geoWrite    V2.0 | APP | GeoCalc (Unkeyed).D64 | refuses: keyed to another serial (runs with `protection=bypass`) |
| WRITE 2 KEY V1.0 | DA | GeoCalc (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GEOCHART    V1.0 | APP | GeoChart (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Text Mgr    V2.1 | DA | GeoChart (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Photo Mgr   V2.1 | DA | GeoChart (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| geoDex      V1.0 | DA | GeoDex (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GEOMERGE    V2.0 | APP | GeoFile (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GEOFONT     V2.0 | APP | GeoFont (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GEOLABEL    V1.2 | APP | GeoLabel (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| geoPaint    V2.0 | APP | GeoPaint (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Geo_PxlPzzlrV1.0 | APP | GeoPaint (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GeoReplicatrV2.0 | APP | GeoPaint (Unkeyed).D64 | "Cannot find printer driver": none on the disk (as expected) |
| GP_Viewer   V1.0 | DA | GeoPaint (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GEOPRINT    V1.2 | APP | GeoPrint (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| geoSidPlayer  V1 | APP | GeoPrint (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| FontViewer  V1.0 | APP | GeoPrint (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GEOS>PM/PS  V1.0 | DA | GeoPrint (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| geoProgPatchV2.0 | APP | GeoProgrammer Patch 2.1.D64 | dialog box with GEOS 128 position flags (`DOUBLE_W`) was drawn into the kernal; fixed to draw as GEOS 2.0 does (the box partly off to the side, as there) |
| geoPublish  V1.0 | APP | GeoPublish (Unkeyed).D64 | garbled screen (mosaic) - **the same on genuine GEOS 2.0** on the U64 (2026-10-29, this image as drive B, started with `GetFile` from the deskTop's MainLoop), so a defect of this unkeyed image, not of GeoUltra. Details: geoPublish patches the `OpenRecordFile` vector (+14, past `FindFile`) and fills `dirEntryBuf` from its own table at `$750F`, which nothing initialises; with zeros there it happens to start |
| GEOSPELL    V1.1 | APP | GeoSpell (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| geoWrite    V2.1 | APP | GeoWrite (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Linker .obj V1.0 | APP | GeoWrite (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Converter   V7.0 | APP | GeoWrite (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Calculator  V1.0 | DA | GEOS Applications (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| note pad    V2.0 | DA | GEOS Applications (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Word P W P  V1.0 | APP | GEOS Better Working Publisher Side 1 (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Photo Mgr   V1.3 | DA | GEOS Better Working Publisher Side 1 (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Calendar I  V1.2 | DA | GEOS Desk Pack Plus (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Blackjack   V1.2 | DA | GEOS Desk Pack Plus (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Icon Editor V2.0 | APP | GEOS Desk Pack Plus (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| geoDex      V2.0 | DA | GEOS Desk Pack Plus (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Photo Mgr   V2.0 | DA | GEOS Desk Pack Plus (Unkeyed).D64 | "This program can only run on a C128" (correct) |
| TEXT GRABBER 2.3 | APP | Write Utilities (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GEOLASER    V2.1 | APP | Write Utilities (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| GEOMERGE    V2.1 | APP | Write Utilities (Unkeyed).D64 | starts (dialog, menu or window as expected) |
| Prfrnce Mgr V1.0 | DA | GEOS 64 v2.0 (UnKeyed).D64 | starts (dialog, menu or window as expected) |
| Pad Color Mgr  V | DA | GEOS 64 v2.0 (UnKeyed).D64 | starts (dialog, menu or window as expected) |
| Alarm clock V1.0 | DA | GEOS 64 v2.0 (UnKeyed).D64 | starts (dialog, menu or window as expected) |
| Paint Drvr  V1.0 | APP | GEOS 64 v2.0 (UnKeyed).D64 | starts (dialog, menu or window as expected) |
| CONVERT     V2.5 | APP | GEOS 64 v2.0 (UnKeyed).D64 | starts (dialog, menu or window as expected) |
| GEOSBUSTERS V4.0 | APP | GEOS Busters 4.0.D64 | asks for its own disk (correct) |
| geoMusic    V1.0 | APP | GeoMusic (Unkeyed).D64 | starts (dialog, menu or window as expected) |

## Resident ROM

Keeping part of the cartridge mapped as resident ROM does not fit the
GEOS memory map, so the cartridge stays a boot and overlay store:

- `$8000-$9FFF` (the Megabyter window) holds the GEOS variables
  (`$8000-$88FF`) and the disk driver (`$9000`); while the ROM is mapped
  the CPU reads ROM there. `$A000-$BFFF` (a 16 KB window) is the screen
  bitmap, which GEOS reads back (XOR drawing, `RecoverRectangle`); the
  VIC-II would still show RAM, but the CPU would read ROM. Ultimax mode
  removes most of the RAM.
- Banking the ROM in briefly (interrupts off) for self-contained routines
  that never touch `$8000-$9FFF` is possible, but gains nothing: cartridge
  ROM runs at bus speed under turbo (1.5x against 55x for RAM, measured in
  u64-bbcbasic), and the whole ROM is in the REU already, at DMA speed.
- C128: the MMU maps the external function ROM only on request, so
  occasional ROM calls are possible there; decided in phase 5.

## Code sweeps

Full code-quality reviews at fixed moments (CLAUDE.md "Code-quality
sweeps": end of each phase step, before each release, at the latest
after about ten feature commits). Criteria: overflows, leaks, error
handling, the GEOS contract, clarity, and since 2026-11-04 (user)
maintainability: short single-purpose routines with header comments,
named constants, no undocumented coupling across modules, overlay
modules split by function, shared code in includes, tests per routine.
Done 2026-11-14 (the user's request): every "step" and "phase" of the
plan taken out of the code, the UI and the tests (gush's welcome line
said "step 3"; Settings' unused "This page comes in a later step." and
its Later routine removed; comments and test titles point to the docs
without a stage). The plan's stages stay in the docs only; the turbo's
speed steps (0-15) are a setting, not a stage, and keep their name.

Planned (the user, 2026-12-02): a speed sweep at 1 MHz (the Ultimate
II+ target; issues #7 and #12 showed that a click took 0.6 s there),
separate from the quality sweeps and logged below:
1. Measure first: a profile harness in VICE at real speed (`+warp`, as
   tests/desktop/d42.py) with PC sampling and counters on the drawing
   routines, over a fixed set of actions: the desktop (open a folder,
   scroll, select, open and close a window, a menu, a dialog, the file
   box), geoWrite typing and scrolling, geoPaint scrolling (#5); time and
   draw calls per action.
2. Redraw audit: per action, the calls of ListDraw, DrawRow, Rectangle,
   the status line and whole-screen redraws; whatever redraws what did
   not change goes. Each fix gets a test with a redraw budget (as d42).
3. Hot kernal routines: the text fast path (plain text, glyphs up to 8
   pixels wide; prepared 2026-12-02), byte-wise fills in Rectangle,
   HorizontalLine and InvertRectangle, BitmapUp, GetCharWidth, and the
   screen kept under dialogs and menus by REU DMA instead of CPU copies
   (only where applications cannot tell the difference).
4. The desktop: cache what is fetched again and again from the REU
   (entries, widths); the status line drawn only when its text changes.
5. Timing: double-click and other timeouts stay counted in frames, so
   they mean the same at every speed; speed-dependent only if the
   measurements still call for it.

Log:

| Date | Scope | Findings | Fixed | Open |
| --- | --- | --- | --- | --- |
| 2026-12-03 | Eighteenth sweep, scoped to the new code of 2026-12-02/03 (f6b2e8f..f6545c7): the text fast path and FullCards (text.s, graphics.s), the menu in module 133, the 1351 driver's release, direction and edges, the file box's empty list (dialog.s), y2k.s (modules 134), mount.s's Match, rootmerge.s's parent search, BitmapClip in module 135, FE_PDFCOL (enginepdf.s, modules 136-137), GU PDF's driver and scripts | (1) FE_PDFCOL's OpenPdf returned an error with the PDF still open when the OPEN worked and the SEEK failed (the Ultimate's one open file blocked); (2) the parent folder search followed parent links without a limit: a damaged image with links in a loop would hang every font and desk accessory search; (3) Y2K: y2kOn is cleared only in LdApplic, checked: the desktop starts through FE_RUNSYS/GetFile/LdApplic, so no scan stays on | (1) the caller closes (f6545c7); (2) UP_MAX 16 levels (upLeft, KCODE) | U64 suites: e3u64's names with : and * (error 13) and gu64's mkimg mounted on /d fail on the build before 2026-12-02 too; gu64's cp failures were drive A not being test/GEOS64.D81 (the guard now checks the image) |
| 2026-11-14 (2) | Thirteenth sweep, about a dozen feature commits after the twelfth (0f7c5e6..d0ad3c0): disk images as folders (engineimg.s, modules 88-90; sysenter.s HideE, HDrive, HMark, Usable), the DNP size at mount (enginesize.s, module 91), long names off per drive (enginelong.s OvShort, enginemount.s OvInfo now module 69, Line; mount.s SizeOption), [system] legacy= (mount.s), the desktop's open.s and errors, menu shortcuts (desktop.s Shortcuts), the hidden inactive selection (list.s IsSelected), icon colours by type (iconview.s Tint, gridTop; themefile.s, theme.s, themedef.inc), Settings' Theme page part (ptheme.s), the REU page (preu.s), the Drives page (pdrives.s), the splash's version (mksplash.py). Scans: unused imports over src/kernal, src/desktop, src/settings, now with the included files read too (the old scan missed symbols used only in .inc files and so could not check the kernal), the assembler's warnings, budgets, buffers against their longest input, the U64 tests' defaults | (1) FE_MOUNT accepted an image another drive already had (older; the Drives page's browser made it easy): two REU copies of one file would write over each other. (2) 22 unused imports in ten kernal files (most older; enginesize.s and sysenter.s from this round). (3) The older U64 tests (e3u64, e4u64, mntu64) booted whatever cartridge the U64's flash held unless given one: a test of today's build ran an older one (as gu64.py did before). Checked without findings: the Drives page's paths (bpath 128 for FE_HOME's 32 and Join's bound, tpath 146 for 63 + ',tracks=255', names cut at 47 or left out), ReadDir closes its handle on every path, the image's REU copy (the path at $01:1A00, feInfo kept at $1A40 around every nested call, dropped by a writing call, a mount and a resume), Shortcuts run again at every start (the x found anew), Tint's colour for a type not set | (1) module 65 Twice: refused with FE_MOUNTED (the drive being mounted again, a resize, not counted); mntu64.py checks it (A's image onto /d), the Drives page says 'Another drive has that image.'; (2) removed (the kernal builds the same); (3) the cartridge defaults to build/geoultra64.crt | Budgets: kernal modules 22 (2 free), 69 (4), 90 (4), 24 (14), 81 (15), 70 (29), 65 (38), INIT 38, KEXT 26; the desktop core 363, overlay 4 199; Settings' overlays 5 348, 6 2.6 KB, 7 771. The nested overlay depth of an image path is about four calls deeper (24, 88, 90, 68 and the Ultimate's folder change): not measured on the U64 yet. d9 still occasionally slow in the full suite. Not re-read: the kernal outside the files named, gush, tools/dev/video |
| 2026-11-14 | Twelfth sweep, scoped to what changed since the eleventh (01503ac..04da09d): kernal module 77/79's reading of SETTINGS.INI in parts (enginentp.s), Settings in the theme (src/settings/chrome.s, settings.s, settings.inc; the Dialog calls in psys.s and ptime.s), the theme delete (ptheme.s DeleteIt, chrome.s InUse, DeleteTheme), the desktop's reversed sort and column headings (sort.s Keys and Lead, inifile.s DeskRead and SortSave, theme.s ClockTick's sortDue, list.s Header, HeadBold, SortArrow, listin.s SortUnder, SortCol, SortFlip, NewSort, the arrow among the letters), the places' list for two panes (listin.s PlaceMenu, MenuGo, MenuRun, NewItem, PutItem). Scans: unused imports and exports over all of src/desktop and src/settings (a script), buffers against their longest input, the assembler's warnings on a full rebuild, budgets | (1) Deleting a copied theme that was never saved did nothing: it has no file yet, FE_DELETE gives FILE_NOT_FOUND, and DeleteIt kept the name in the list. (2) Unused imports and exports: 14 in ptheme.s and 14 in chrome.s left by the move to chrome.s; in the desktop, 11 imports and 15 exports (some older than the eleventh sweep, whose scan missed them), and inifile.s's header still named side.s's Store. (3) listin.s's warning "Didn't use zeropage addressing for ROOT_LEN" (used before its definition; older). Checked without findings: module 77's Part and Whole (the tail kept, a later read's error taken as the end, a line longer than TEXT_MAX ends the reading), module 79's Keep; chrome.s's buffers (buf 48 for the 32-byte home path plus THEMES, name 64 for FE_READDIR's 61, the delete question at most 36 of buf's 48), Colours' interrupt state and CPU port; DeskRead's "-" (the flag kept on the stack around Pick); SortSave's sortVal (6: "-" and four letters and the zero); PlaceMenu's items (ITEMS_MAX 12: up to 5 drives, 4 roots, favourites cut off), rpath (ROOT_LEN + 2 for "/", 7 characters and the zero) | (1) DeleteIt takes FILE_NOT_FOUND as deleted: the name goes from the list; U64 test s46u64.py gained the case (an unsaved name put into the list, delete, Yes), all 9 checks pass. (2) removed; the desktop and Settings binaries are byte for byte as before. (3) ROOTS_MAX and ROOT_LEN defined before ReadRoots | Budgets: the desktop core 806 bytes free (BSS to $4CD9), overlays 4 (inifile) 238, 8 (listin) 546; Settings' core CODE to $1AA3, overlay 5 827 bytes free, 4 842; kernal modules 77 438 and 79 477 of 496. d9 still timing-flaky in the full desktop suite (passes alone). Not re-read: the kernal and gush outside enginentp.s, tools/dev/video (tools for the video only) |
| 2026-11-13 | Eleventh sweep, scoped to what changed since the tenth (the user agreed to keep the budget for the video): GeoUltra Settings (all of src/settings), the desktop's INI code on ini.inc (inifile.s), the pane letters and roots list (listin.s), the error texts (errors.s), the image refusal (tree.s), kernal module 87 (drvlist.s) and the dialog (dialog.s), the root merge and E's desk accessories first (rootmerge.s, sysdrive.s), the clock (enginesys.s, hibernate.s, info.s, src/inc/clock.inc), ini.inc's segment and iniSkip. Scans: imports and exports no longer used (a script over all modules), files and handles closed on every path, interrupt state, flags shared across modules commented at both ends, budgets | (1) The desktop core had 0 bytes left. (2) The kernal's NTP module reads only SETTINGS.INI's first 511 bytes (enginentp.s TEXT_MAX): a longer file can hide [time] from it (the server at boot silently not asked). (3) Unused imports and exports left from the changes (drvlist.s, dialog.s, listin.s, inifile.s, ptheme.s, psys.s). Checked without findings: ReadRoots closes its directory on every path; clock.inc restores the interrupt state; iniSkip set before the first lookup in both programs; lettersDue and gfDrvPick commented at both ends; module 87's reading of the dialog table (command at dbIndex - 3) | (1) the INI limit 2048 instead of 3072 in the desktop, Settings and gush (the files are about 130 bytes): the core has 1024 bytes free; (3) removed | (2) fixed 2026-11-14: modules 77/79 read the file in parts of 511 bytes, whole lines parsed, the unfinished last line carried into the next part; module 79's line skip also passes lines over 255 characters (it looped on them); U64 test gu64.py ntp_long (1125 bytes with ntp= across byte 511, exactly 511 bytes); modules 77 438 and 79 477 of 496 bytes. Budgets: kernal CODE 0 bytes free, IOCODE 0, KCODE 2, KEXT 31; module 15 ~100, 17 ~100, 87 ~260; the desktop core 1024, overlays 4 (inifile) 353 and 8 (listin) ~1.2 KB; Settings' overlay 5 28 bytes. Not re-read this time: the kernal and gush outside the files named, tools/ |
| 2026-11-12 (2) | Tenth sweep, at the end of the two-pane step (12 feature commits after the ninth): the context menu and Info (ctxmenu.s, overlay 7), the menus and keys, overlay 8 (listin.s: list input, drag and drop, the drop marker, ListEnd and SelAll), two panes (panes.s, list.s's pane state and split status line, desktop.s DropDo), panes= in SETTINGS.INI (inifile.s), the tests d13 and d14u64. Only src/desktop changed since the ninth; kernal, drivers and tools carried over. Scans: the overlay rule over every overlay's code and the core routines it reaches (a script over the sources: no overlay reaches another overlay's stub), interrupt and CPU-port state, buffer bounds (Info's lines, EntryPath into dropPath, the favourite's copy), header comments, budgets | (1) The drag sprite had no colour set (the kernal sets sprites 0 and 1 only). (2) A click in one pane and a quick click on the same row number in the other counted as a double click. (3) A drop into the folder it came from (its own drive's sidebar line, the other pane on the same folder) pasted onto itself. (4) Clarity: SelAll's comments on the old 256-byte selection, dropAt in the core though only overlay 8 used it, panes.s's header, the sidebar search duplicated in desktop.s Press and listin.s SideLine. Checked without findings: ctxmenu.s's sei sections all end in plp, Info's lines bounded (name 26, class 20, lines 40); SwapPane's parts within their pages; EntryPath bounded at 255; the paste path uses only text's first 256 bytes (dropPath at text + 1024) | (1) blue as the pointer; (2) PaneSwitch ends a pending double click; (3) SamePath, the other pane's whole path fetched; (4) comments and the assert on SEL_LEN, dropAt into overlay 8, a cross-reference at both ends of the sidebar search (one routine would need an overlay call from Press or room in the core) | C=T and C=M with both panes on the same folder still paste onto themselves (a FILE_EXISTS question; the guard would need core room). The icon view has no drop marker. Budgets: the desktop's core ends at `$4FCF` (48 bytes free); overlays 1-8: 3.0, 2.8, 0.9, 1.4, 1.4, 1.7, 2.0, 1.7 KB of 4 KB; REU bank 6 as in P1 (overlays `$0000-$7FFF`, history `$8000`, icon cache `$9000-$FDFF`, generic icons `$FE00`); kernal modules as in the eighth sweep |
| 2026-11-12 | Ninth sweep, about ten feature commits after the eighth: the right button (mouse1351.s, info.s), the toolbar (toolbar.s, tooldraw.s, overlay 5), the history (history.s), the toolbar's theme colour, the icon view (iconview.s, tools/dev/mkbigicons.py), menus and dialogs in the theme and the frame (theme.s, list.s Frame), Ultimate files (tree.s OneCopy, mount.s's dialog, list.s SizeKB), the sort (sort.s, overlay 6), the moves of the built-in themes and scratch into overlays 1 and 4, the boot ROM's trigger write; the new tests (d9, d10u64, d11, the d-tests' sorted positions). Scans: the overlay rule (no overlay calls another overlay's stub or a core routine that loads one: Draw, Redraw, Back, View, FavAdd, Theme, Toolbar, SideLoad, SortNow are only reached from MainLoop code), the sort run from appMain (safe: DoDlgBox clears appMain while a dialog runs, dialog.s), header comments, budgets | (1) Found and fixed during the period, in their own commits: the boot ROM's REU trigger wrote $30 into the input driver at $FF00 (7475801); d8u64 refused to run with a user's SETTINGS.INI and now keeps and restores it. (2) Clarity: the toolbar's action routines had no header comments. (3) A considered guard (sort only at the top-level MainLoop's stack) turned out not needed (dialogs clear appMain) and was not kept; the reason is a comment in ClockTick | (2) headers added | Budgets: the desktop's core ends at `$4FDC` of `$4FFF` (35 bytes): the context menu needs room made first (candidates: open.s's program and document starting, the sidebar's list drawing, desktop.s's menu building, as overlays where no overlay calls them); overlays 3.0, 2.8, 0.9, 1.3, 1.0 and 1.7 KB of 4 KB; REU bank 6: overlays `$0000-$5FFF`, generic icons `$7000`, history `$8000`, icon cache `$9000-$FFBF`. Kernal modules as in the eighth sweep (61: 3 bytes, 22: 4, 27: 6, 49: 8); the input driver `$109` of `$17A` |
| 2026-11-11 (3) | Eighth sweep, part 2: the D7a code read again line by line against the checklist: theme.s, themefile.s, icons.s, list.s's progress line and RUN/STOP check, the desktop's ovl.s, errors.s, src/inc/ovlcore.inc, tools/dev/mkicons.py; buffers measured against their longest text from the link map (build/desktop/desktop.lbl) | (1) Overflow: clockText 24 bytes, the 12-hour text at 10-12 o'clock 26 with its zero: the theme's name (curName, right after it) became "m". (2) The clock's clear started at x 200, the right-aligned text further left: pixels of a wider text stayed. (3) Overflow: stBuf 48 bytes, the progress line with a 5-digit block count 49. (4) A theme file the desktop writes can reach ~900 bytes, ThemeLoad read 600 (a palette at the end cut off). (5) Clarity: a magic 1 for the solid title bar, ovl.s's header (records 1 to 3), a dead `ldy`; mkicons.py drew broken or clipped icons for a bad width or a long label without a word | (1) CLOCK_TEXT_LEN 26, d5.py checks curName after the 12-hour clock at 12:42 (fails with the old buffer); (2) cleared from the last text's left edge; (3) ST_BUF_LEN from its parts; (4) FILE_MAX 1024, asserted to fit the INI text it reads into; (5) ST_SOLID, header, removed; mkicons.py refuses both | Tests: test-desktop 57 (VICE), d7u64.py 12 (U64). The eighth sweep is complete |
| 2026-11-11 (2) | Eighth sweep, part 1, after D7a (themes, theme files and palettes, busy pointer and progress line, the desktop's VLIR overlays, recursive copy/move/delete, Ultimate-to-Ultimate copy and move, library 1.4.5/1.4.6). The user's four extras (DESKTOP.md): (1) one folder walk for gush and the desktop, (2) FE_NTP tried twice, (3) Ultimate copies within one folder, (4) room in the desktop's core. Scans over src/desktop, src/gush and the engine modules: FE_OPEN/FE_OPENDIR handles stored before `txa`; `sei` only after `php` with its `plp` (or a deliberate `cli`), the CPU port saved and restored; budgets from build/*.map | (1) Maintainability: gush's tree.s and the desktop's tree.s held two copies of the same walk, grown apart (the desktop's own error and progress handling, gush's path checks). (2) FE_NTP gave up after one lost UDP answer. (3) A copy within one Ultimate folder, or under another name into a folder holding the source's name, was refused (FE_NOT_SUPPORTED). (4) The desktop's core had about 110 bytes left, too few for the toolbar, the right button and the history. Scans: no findings | (1) src/inc/treewalk.inc with hooks (WalkFile, WalkFail, WalkFailDst, WalkSkip); a folder that cannot be made is now reported about the target (cec1c4a). (2) two tries (27ae7ae). (3) module 85 through GU.TMP at the volume's top (4faa66f). (4) the INI files into desktop overlay 4 (650d930): the core ends at $4B3A, 1221 bytes free | Budgets: kernal modules 61 (3), 22 (4), 27 (6), 49 (8), 10 (13), 2 (14); 84 at 421 and 85 at 437 of 496; desktop overlays 2.2, 2.7, 0.8, 1.2 KB of 4 KB; gush's core to $4A38, HIGHBSS to $7E72. Tests on one build: VICE engine 128, desktop 55, gush 188, conformance 301 and 28 (1581); U64 engine 113, gush 48, du64 12, d6u64 9, d7u64 12, d8u64 5. Part 2: the row above |
| 2026-11-11 | Seventh sweep, after desktop D6 (ten feature commits since the sixth: D5a, D5b, the themes design, gush's handle fix, the desktop's fixes of 2026-11-06, D6, the default switch and the cold start without the banner, the REU driver's empty drive). Read again: all of src/desktop (desktop.s, list.s, open.s, actions.s, side.s, mount.s), the changed kernal parts (init.s, mount.s's settings, sysdrive.s, reudrv.s's Locate), gush's hist.s, redir.s, sysset.s. Scans: every FE_OPEN/FE_OPENDIR handle stored before `txa` (all of src); every opened file or folder closed on each path (desktop); buffers against their longest input (path 256, entryName 63, the favourites' 64-byte slots, iniPath 48, the INI text 3073, the mount dialog's lines 12, ejectName 64; FE_MOUNT itself refuses a path over 63); the CPU port and interrupts (list.s Modifiers: saved, restored); the desktop's zero page ($80-$87, 8 bytes); coupling commented at both ends (REU banks 1-4 entries and 5 clipboard; mount.s on actions.s's full and Append); budgets | (1) Maintainability: the six desktop modules defined their own copies of 68 constants (entry points, engine functions and kinds, layout), two names with different values (INFO_LEN 16/64, NAME_LEN 61/17). (2) list.s: an unused label; ListRead ignored FE_PWD's error without a comment. (3) The kernal: a stale "instead of the banner" comment, MainLoop imported by init.s and no longer used. Found and fixed before, in their own commits: the mount dialog's lines (Y lost in NamePart), the REU driver's empty drive (the desktop could not start without an image) | (1) src/desktop/desktop.inc, the clashing names renamed; the desktop byte for byte the same; (2), (3) fixed | Budgets: vectors 0, BFCODE 1, the driver area 1 (DRIVER and DRVEXT 5 below KEXT), KLO 3, IOCODE 8, CODE 18; modules 61 (3), 22 (4), 27 (6), 49 (8), 43 (12), 10 (13), 2 (14); the desktop to $360F of $5FFF. Open: the desktop's progress line and recursive delete (D4); the dispatcher's room for new engine functions (2 more); the writer that damaged GU Folder on the test D81 (DESKTOP.md "Open bugs"); the mount dialog has no VICE test (no Ultimate files there) |
| 2026-11-06 (2) | Sixth sweep, after 13 feature commits since the fifth: drive E as a native image and `/e` (module 81, the engine's path, handles, root listing), the driver's ROM window guard and module 82, gush's keys, history recall and drive switch, the desktop D1-D4, `tools/dev/sysreloc.py`'s DNP mode, `mkappsdnp.py`'s strict option. Scans: CPU port and interrupts in the new code, FE_OPEN/FE_OPENDIR with their FE_CLOSE, buffers against their longest input (the desktop's paths, names, clipboard; drives.s's slots), coupling commented at both ends (H_DRIVE's bit 7 for E; the desktop's REU banks 1-4 entries, 5 clipboard; ownDesk between mount.s, sysdrive.s and load.s), budgets | (1) The desktop's path join (srcPath, "/", a name) had no bound on a 256-byte buffer. (2) desktop.s kept constants of code that moved to list.s, and its header described D1 only. Found and fixed before, in their own commits: the driver's ROM window (the deskTop hang), the overlay slot as a string's home (EnterDeskTop's name), the matrix read without I/O (the desktop's clicks), `dir2Head` across E's header load | (1) bounded at 255 characters (an over-long path fails in the engine with an error shown); (2) removed, header rewritten | Budgets: the dispatcher (module 22) 4 bytes, KCODE 3, CODE 19, the driver area 11, INIT 43, module 81 97; gush's core to `$4A0C`, high area to `$7E72` (205 bytes); the desktop to `$18C9`. Open: the desktop's progress line and recursive delete (D4); the dispatcher's room for new engine functions (2 more) |
| 2026-11-06 | Fifth sweep, end of gush step 3: what changed since the fourth (gush step 3: variables, redirection, scripts, control flow, pipes, the history file, the VLIR overlays, completion, external commands, wget and ifconfig; `src/cmds` and wc; engine module 80 `FE_UCI`; `tools/dev/vlircvt.py`; the gush tests). The kernal outside enginenet.s and the dispatcher's table is unchanged since the fourth and was not re-read. Scans: interrupts and the CPU port (php/sei/plp, `$01` saved and restored), every FE_OPEN/FE_OPENDIR with its FE_CLOSE on each path, buffers against their longest input (wget's host, name, request and status line; the module's 4 KB; completion's names; `.cvt` names), overlay data set before use (it survives while the overlay stays), no call from one overlay into another (`gtables.py`), budgets | (1) The `sta`/`bne` trap in the statement and stage scanners (3.5, fixed then). (2) A pipe read's limit compared the low byte only (3.5). (3) gush's test helper took the last of two labels of one name (a module's own `lineLen` over the editor's). (4) wget: the socket's close reported errors after a finished download; a status line shorter than 12 characters was read past its end. (5) Maintainability: the info-block, kind and open-mode constants and the transient area defined again in up to eight files. (6) GUSH.md's memory section described two overlays | (1)-(4) fixed (3.5, 3.7, 3.9); (5) one definition each in gush.inc; (6) rewritten | Budgets: gush's core to `$480E` (2 KB below the transient area), overlays 3.3, 2.4, 0.9 and 2.9 KB of 4 KB; zero page to `$9F` of `$DF`; HIGHBSS to `$7D72` of `$7F3F`; all eight application REU banks in use (bank 7: the overlays, 16 of 64 KB). Kernal: module 22 12 bytes (6 functions), module 80 162 of 496; the others as in the fourth sweep. Drive E is not reachable by path yet (`/e/bin` in PATH finds nothing): modules there need that engine step. `ping`/`host`: not possible with the Ultimate's network target |
| 2026-11-05 (2) | Fourth sweep, end of gush step 2: what changed since the third (engine E4: CVT, Ultimate streams, mount/umount/FE_MOUNTINFO, mkimg; FE_TURBO, FE_HOME, FE_SETTIME, FE_REBOOT, FE_NTP; the boot's turbo=N and NTP step; gush sys.s, sysset.s, the mouse; the U64 tests). Scans: carry kept in multi-byte loops (after FE_NTP's cpx find), self-modifying code in overlay modules (after FE_READ/FE_WRITE's), header comments; every Ultimate file opened in modules 56-79 checked for a close on each path; stack measured on the U64 (mount, write-back, mkimg, ntp, CVT: nothing below $0190, at least 144 bytes free); gush's buffers (imgPath, diskName, iniPath, the SETTINGS.INI text) bounded | (1) gush mkimg's type table read "6788" for "678n": dnp unknown. (2) turbo -s: the [system] match turned "[" into "{" (a second [system] added), and a file without a final line end got the new lines glued on. (3) Module 67 had its own copy of the home-folder code. (4) The dispatcher (module 22) had 8 bytes left, 2 per function, and an unused entry. (5) Five routines without a header comment | (1)-(5) fixed in their own commits, with U64 checks for (1) and (2) | A shared send-without-data helper (copied as Send/Exec in modules 45, 56-58, 67, 70, 71) does not fit feult.inc: module 61 has 3 bytes free. The dispatcher: 14 bytes, room for 7 functions; step 3 moves its table out when it needs more. Budgets: BFCODE 1, KCODE 3, DRVEXT 8, IOCODE 8, CODE 23, INIT 81; modules 61 (3), 15 (5), 27 (6), 49 (8), 43 (12), 10 (13), 22 (14), 2 (14), 37 (16), 57 (18), 66 (20), 75 (22); 80 modules. gush: 10.3 KB code, BSS to $4C1D |
| 2026-11-05 | Third sweep, end of gush step 1.6: what changed since the second (file engine E3 and L, `src/gush`, GU Folder's gush button, the U64 and gush test drivers); stack depth measured in VICE (`cp -r` five folders deep with a long name: 164 bytes of stack left below MainLoop's); segment budgets from `build/*.map` | (1) Rename on the Ultimate (module 43) built the RENAME command in `uCmd` first and checked its length after: two long names ran into `dirEntryBuf`. (2) gush's program start copied a word longer than a name into its path without a bound. (3) Dead symbols `FE_UNAME_MAX`, `KEY_BS`, `firstPath`. (4) `gu64.py` never removed the old gush from drive A's test image (c1541's `-delete` does not match GEOS's lower-case names) and fetched the image while a write-back was pending, so the U64 ran an old gush | (1) both names measured before the command is built (`Fits`); (2) a word longer than a name is not looked for on the drives' roots, the copy bounded by the check; (3) removed; (4) old copies deleted through GeoUltra, the test waits for `wbPending` 0 before it touches the image | Budgets tight: BFCODE 1 byte free, KCODE 3, DRVEXT 8, IOCODE 8, CODE 23; overlay modules 15 (5 free), 27 (6), 49 (8), 43 (12): new kernal work needs new modules, not growth of these |
| 2026-11-04 | Second sweep, the first with the maintainability criterion: everything changed since the first (folders and 1581 partitions, root merge, DNP resizing, write-back retry, overlay addressing, `tools/dev/sysreloc.py`, `tools/mkappsdnp.py`) read in full; the rest of `src/` checked for duplicated constants and drive-type logic and for segment budgets | (1) RemoveDir on a 1581 freed any CBM partition at sector 0, also one that is no sub-directory or not formatted as one. (2) GetCurDir on a drive without folders returned X = the device number instead of 0. (3) SetGEOSDisk inside a 1581 partition searched for the border block from track 40, not from the partition. (4) `tracks=` in MOUNTS.INI wrapped above 255 and accepted 0-1. (5) Maintainability: the drive-type check written out in five places, the 1581 helpers (sizes, validity, BAM entry) in three copies, the drive flags in four files and `SLOW_BANK` in two; a comment naming the wrong module; two deliberately ignored errors without a comment; the folder file's header described native folders only. (6) Budgets: `CODE` 6 bytes free, `KCODE` 3, `IOCODE` 8, `KEXT` 1, `DRVEXT` 2, module 15 5, module 2 14. (7) `sysreloc.py` looped forever on a directory chain that loops | (1) RemoveDir checks as SetCurDir (whole tracks, track 40 outside, header "D" linked to t/3), new test case. (2) X = 0 with r1 = 0/0. (3) from the directory track. (4) bounded (2-255, else no resize). (5) `IsType`/`Is1581`/`Native` in `foldershared.inc`, `part81.inc` and `bam81.inc`, `drvflags.inc`; comments fixed. (6) The dialog box drawing and recovery moved into module 11: `CODE` 105 bytes free. (7) refused with a message | (6) the other resident segments stay nearly full: the file engine (phase 3) must cost almost no resident bytes (one dispatcher entry, not a stub per call), and moving more rarely used routines out of `KCODE`/`IOCODE` stays open. The rest of `src/` (unchanged since the first sweep) was not re-read line by line |
| 2026-10-30 | All of `src/kernal`, `src/drivers` (buffers, UCI open/close and error paths, interrupt state, overlay rules, stack use, segment budgets); `tools/` read for the same | (1) The write-back ignored SEEK/SAVE_REU errors and cleared the change map and flag anyway: a failed write (stick removed, file write-protected, stick full) lost the changes silently. (2) `UciData` copied any reply in full: into `SCRATCH` (one page before the mount table being built) a long reply (control `$50`'s log) could overwrite the table. (3) Menus with more than 15 items or 4 levels, more than 20 processes or sleepers overrun their tables, as in GEOS 2.0 (the application's responsibility there too). (4) Segment room: `CODE` 1 byte, `KCODE` 3, `IOCODE` 12, overlay module 15: 5. (5) Stack: an application start uses about 104 bytes (the gate's saved r0-r15 and the speed list) plus overlay frames. (6) `irq.s` imported `WbCheck` unused. Checked without findings: every UCI file opened in mount, write-back and hibernation is closed on every path; `sei` always with `plp` or a deliberate `cli`; nested overlay calls keep their values resident | (1) a failed write keeps map and flag and is tried again after 5 s (`RETRY_DELAY`); (2) `UciData` stops at `dataLimit`; (6) removed | (1) verified on the U64 the same day (see "Verified on hardware"). (3) clamps once there is room. (4) partly done the same day: module addresses computed instead of tables, 55 bytes of `CODE` freed and new modules free of resident cost; moving rarely used `CODE` routines into modules stays open. (5) watch with new stack users |
| 2026-11-19 | Fifteenth sweep, 67 commits after the fourteenth (092d615..136e47d, about 12,800 lines in src/ and tools/): printing (src/printer: epson.s, mps.s, pdf.s, prnserial.inc; the desktop's prnult.s), the spooler since part 4 (spool.s modules 105-120), the drive swap (drvswap.s), document and image handling in the desktop (appfind.s, imgpath.s, open.s), system fonts (sysdrive.s modules 116, 123-125, mount.s modules 121-122, fontblk.inc, enginepath.s `/f`, hibernate.s cold keys, enginesys.s FE_REBOOT Y = 1; the desktop's fontact.s, ctxmenu.s, list.s; Settings' pprint.s), and the PC tools (geosdisk.py, gwtool.py, gwdocx.py, docxgw.py, gwmd.py, mdgw.py, gptool.py, mkgeosfont.py). Scans: budgets from the maps against the configs (areas under 64 bytes free), engine calls whose X is not looked at, added sei/cli/php/plp and CPU port writes, every FE_OPEN/FE_OPENDIR/FE_MOUNT with its close or unmount on each path, buffers against their longest input in the new code, routine headers, unused Python imports (pyflakes could not be installed: a short ast check instead), the tools' tests | (1) fontact.s ignored FE_UMOUNT's error: an install or uninstall whose FONTS.DNP could not be written back still said "Done", and the import asked to restart. (2) fontact.s's fPath (48 bytes) was shorter than its longest use (home up to 31, "fonts/", a 16-character name, ".cvt": 58). (3) The PDF driver dropped FE_CLOSE's error (a file not completed on the Ultimate went unnoticed). (4) Desktop overlay 3 was full (2 bytes) with the font code. (5) Unused imports: e5noslot.py harness, docxgw.py re, gwtool.py read_cvt. Found during the font work and fixed then: prnult.s made a "print" folder in the current folder without a home folder (d2, d11 failing since db83bab); a cold start kept an earlier session's print queue (spool.s module 105) | (1) Fin and the import take the unmount's error (no question when FONTS.DNP was not written); (2) 64 bytes; (3) End keeps the first error, a failed close included; (4) fontact.s moved to overlay 7 (with ctxmenu.s, where install and uninstall start): overlay 3 1.3 KB free, overlay 7 34 bytes; the room for (1) from dropping Join's and Cvt's 16-character limits (a GEOS directory's names are never longer); (5) removed | Budgets: kernal modules 24, 102 (0 free), 114 (1), 109 (2), 61, 90, 113 (3), 22, 69 (4), KDRV 1, KINIT 9, KBF 1 (the kernal's areas are packed by design; KIO, KLO, KVEC fixed); the desktop core 59, overlay 7 34; gush's zero page 60. Many labels in the menu tables and the desktop's menu handlers share one comment (older code, not changed). Not re-read line by line: epson.s's Build chain beyond its tests (epsonspeed, epsondirect, ep1 compare dot for dot), the spooler modules 107-114 (tests sp1-sp6, hibspoolu64, hibprintu64), tools/fonts, the TeX Gyre font sources (third-party, their own licence) |
| 2026-11-20 | Sixteenth sweep, before Beta 1, scoped to the 25 commits after the fifteenth (99156d6..a205c0d): the serial numbers (serials.s modules 126-127, the Settings Serials page pser.s, the desktop's refusal question and geoLaser pickup in pickup.s), GU PostScript (src/psw: out.s error paths and buffers in full; layout, emit, font, picture and realtext by their tests), the samples and gwgen, the moves of docs/ and tools/ (paths). Scans: registers against HG2G for the new jump table work, buffers against their longest input (pickup.s, pser.s, psw out.s), every FE_OPEN/FE_OPENDIR with its close, errors not looked at, budgets from the maps; and a full regression in VICE (16 suites) after the moves | (1) GetSerialNumber destroyed r1-r3L (serials.s Lookup's REU fetches; HG2G: A only). (2) pser.s NextLine ended a class at CR but not LF, and read past the text's end on a last line without a newline: a SETTINGS.INI saved on a PC with LF endings showed garbled rows and "remove" missed its line. (3) pickup.s: a failed delete after the copy was ignored without a comment; MoveAll changed `found` to reuse NameAt. (4) Test suites broken by the portability commit (localcfg used before its import in 19 scripts) and stale since drive E grew (d3: gush below the visible rows; g20: ls /e no longer fits the screen; sysfont: the font no longer fits E's stored tracks) | (1) kept in the module scratch and put back (module 127: 6 bytes free), serials.py checks it; (2) LF ends a class too, both loops bounded by the bytes left (Rest), s9.py has an LF text case; (3) a comment, NameAt takes X; (4) imports at module level, d3 by cursor keys, g20 by test -f and ls | wc, sysfont's test drive leaves out GU PostScript and the PDF data files | Open then, done the same day: GU PostScript's partial .ps after a failed run (deleted now, OutDelete); the geoLaser pickup on the U64 (pickupu64.py all passed, after the cold start's fix of the refusal note); a conformance case for GetSerialNumber's registers (302 cases). Budgets: kernal module 127 6 bytes; desktop overlays OV6 87, OV4 92; Settings OV5 348 |
| 2026-11-25 | Seventeenth sweep, scoped to the 31 commits after the sixteenth (928db47..d6a9dde): the hand-test fixes (reboot through the cartridge, hibernate now, the GeoUltra submenu, the print band clamp, pictures at 144 lines, SetNextFree's owner, close task, the delete-button drop, two panes, GU PostScript's progress), the clean-room rewrites (twelve routines, NextDay, the 1571 BAM), the PC tools fixed after trying the tools manual, the test and deploy safeguards. Scans: budgets from the maps, hidden couplings across modules, registers left behind against GEOS 2.0 (conformance), comments and documents against the moved code, which tests the suites run | (1) Budgets: the resident kernal is full (KLO 2 bytes, KIO 1, KHI 4, KDRV 1, KBF 1, KINIT 9); modules 0, 22, 102 have none, 97 3, 15 6, 95 10; desktop core 82, psw 16. (2) Hidden couplings: FindFTypes left r6 three bytes low and three places added it back (sysdrive.s twice, rootmerge.s); new couplings since: InitTextPrompt's code in module 100 after dialog.s (link order), bamDrive between DirHead and SnfOwner, the desktop's task name kept empty by its class prefix "GU D". (3) The rewrites changed registers GEOS 2.0 leaves (OpenRecordFile, InsertRecord, SetRecordTS). (4) ARCHITECTURE.md's module table ended at 80 (modules 81-127 undocumented). (5) Six VICE desktop tests existed but were not in test-desktop; d30 compared through dithering. (6) U64 tests that write onto drive A trusted MOUNTS.INI (they wrote into the samples D81 on the SD). (7) The deploy could replace mounted images under a running session | (1) room made where needed (InitTextPrompt into module 100, NextRecord into CODE, Dsdiv's end a branch); (2) FindFTypes leaves r6 at the next free name, the three compensations gone, documented at both ends; the new couplings commented at both ends; (3) the registers as GEOS 2.0 (conformance 304/304); (4) rows 81-127 added; (5) d28, d30, d31, d33, d35 in the suite, d30 compares RGB; (6) feu64 require_test_drives; (7) make deploy stops while GEOS runs (tools/dev/geosup.py) | Open then, done the same day: room in the resident kernal (InitGEOEnv, InitMachine into module 100, GetFreeDirBlk and AddDirBlock into module 82, UpdateRecordFile into CODE: KCODE 156 bytes free, IOCODE 77, CODE 32, the driver 160); e3u64's pattern cases (now on files of their own; and engineimg.s Probe no longer goes into a pattern such as *.d64, a real bug they had found). The short code pieces still the same as GEOS 2.0's byte for byte: looked at one by one on 2026-11-26, each the plain form of a documented variable or format (docs/reference/CLEAN_ROOM.md, for the user to review). Open: DrawRow's clamp also stops a wrap past x 319 in screen lines 152-159 drawn into both screens (GEOS 2.0 wraps there; no program known to rely on it) |
| 2026-11-15 | Fourteenth sweep, about 25 feature commits after the thirteenth (97c6382..a073389, about 6000 lines in src/ and tools/): auto-exec (autoexec.s), Settings' Start and REU pages (pstart.s, preu.s), task switching (task.s, modules 95-99), the clipboard store (scrap.s, modules 100-104; clip.s), the print spooler (spool.s, modules 105-114, spoolring.inc, spoolput.inc, spooljob.inc; the desktop's spool.s), apprun.py. Scans: the assembler's warnings (none), unused imports over all of src/ (gush now too), budgets, buffers against their longest input, the overlay stub rule (every inline `jsr OvlCall` a tail call), plan stages in code and tests, the full desktop suite | (1) The desktop's indicator text buffer was one byte short for "printing 255/255" (totals grow while the queue never empties). (2) Unused imports: load.s SysFindFile (left from the clipboard's FindFile change), 19 in gush. (3) spool.s's header still described the spooler by plan part and the old T_ASCII record (no length byte); "part n" also in the spooler's and task tests' titles. (4) TaskCheck's comment did not name the spooler's request bit. (5) d12 had failed since "open in new task" joined the context menu (89f7376): it clicked paste for info. (6) d16 failed about every other run: it waited a fixed 5 s for the desktop, and its call stub could be overwritten by the desktop's own start | (1) 17 bytes; (2) removed (the binaries the same); (3) the header rewritten by function, the titles without parts (hibshared.inc's "part 1" is the file's part: kept); (4) fixed; (5) the items' places; (6) it waits for the desktop's appMain and calls again until a marker shows the routine ran (14 of 15 runs pass, was about half). New asserts: the playback's state areas in bank 27 apart and below the ring | Budgets: kernal modules 22 (1 free), 102 (2), 61, 90 (3), 69, 9 (4); KEXT 3; the desktop core 175, overlay 5 450. spool= is read as its first and fourth characters without looking for the line's end (a short value takes the next line's character: harmless: module 105 takes digits only and clamps the size; SETTINGS.INI lines start with letters). Stack depth of a print call waiting on a full queue: SpoolEnt, modules 107, 112, 109, 113, 110, 111 and the driver: not measured on the U64. d16 still fails rarely. Not re-read: the kernal outside the files named, gush beyond its imports, tools/dev/video |

## For the user, at the computer

**Beta 2 (0.9.1) hand tests, Friday 2026-12-04** (the user is at the
office on Thursday; cartridge from `/SD/idi8b/geoultra/`, turbo off for
the 1 MHz items; build v0.9.0-20261203-1848, still labelled Beta 1 until
the release; VICE regression b25 and the U64 colour PDF and /usb2 checks
passed):

1. Speed at 1 MHz (#12): clicks in the file list, opening folders, menus,
   dialogs, the file box; anything still slow, noted for the speed sweep.
2. Double click at 1 MHz (#7), geoPaint's scroll tool (#5), the pointer at
   the screen's edges on fast moves (#4), at 1 and 64 MHz: still fine.
3. File box drive letters with an empty list (#3): MegaPatch geoWrite or
   geoPublish on the apps DNP, a drive without its documents.
4. Menus everywhere (drawn from module 133 now): desktop, geoWrite,
   geoPaint, geoPublish; separators, frames, sub-menus.
5. Year 2000: geoPublish's "Created on" date, Calendar 1.0 and 1.2,
   geoLaser's and geoPubLaser's dates; `y2k=off` in [system] gives 19xx
   back; the files on disk unchanged.
6. Fonts and desk accessories from a parent folder: a program in a
   subfolder (Publishing/MegaPatch versio/) finds fonts one level up.
7. Colour in GU PDF: the juggler (`Graphics/Samples/BSW JUG COL`) with its
   backgrounds and no black band at the bottom (Bruce's report); a black
   and white geoPaint picture as before; a geoWrite page; GU PDF Letter;
   no `gupdf.tmp` left in GEOULTRA/print.
8. Printing on the Ultimate's printer (GU Epson FX-80, GU Commodore MPS)
   still as before (the drivers unchanged, the kernal's file engine not).
9. The Ultimate's devices (#14 changed their tables): the sidebar's
   Ultimate lines (usb0, sd) open their roots; drag a file onto one;
   gush's `usb0:` and `sd:`; the home folder found at the start as
   before. (A stick on USB2 itself: the reporter tests, the user's
   USB2 port powers a Blingboard64.)

To do (updated 2026-11-13 evening), on the U64 with the cartridge from
`/SD/idi8b/geoultra/` (drive C is the apps DNP, 8 MB). The whole list
was gone through by hand on 2026-11-13 (see "Hand tests 2026-11-13"
below); left to redo after the fixes:

- Settings' lines kept in SETTINGS.INI (the INI bug, "Requests" below):
  then again: delete "at once" (7.4), copy "newer" with dated documents
  (7.3), the pointer kept after a reboot (10.4), the turbo step and
  hibernation kept, two panes kept after a program (7.5).
- The Time page after its fixes: the zone and summer time changing the
  clock at once, "now" with feedback and the date line redrawn, the
  hour lost after a reboot with a time set by hand (8.4).
- After the next build: the frame round the swatch rows, the readable
  error texts (a drop on a full drive), up to 10 themes, delete on the
  Theme page.
- New on 2026-11-14 (cartridge deployed; automatic tests passed in
  VICE and on the U64), to try by hand:
  - Settings drawn in the theme in use (title bar, side list mark,
    colours) with a few themes; "use" on the Theme page repaints it.
  - Theme page: delete a theme (asks first; the theme in use and the
    last one refused); a copy deleted before Save.
  - Sorting: the arrow at the path line's right end, Size and Date
    headings in the detailed view (click, again, a third time), the
    arrow among the letters with two panes; sort= in SETTINGS.INI.
  - Disk images on the Ultimate: a double click goes into one like a
    folder (a D64 and a D81; a small DNP), copy files in and out
    (check the image afterwards, e.g. by mounting it), delete or
    rename inside, ".." out; a mounted image ("It is mounted: open its
    drive."); a program inside ("Mount the disk image to open it.");
    with drive D in use too (no empty letter: "It needs an empty drive
    A-D."); a large DNP beside the 8 MB drive C ("Not enough free REU
    for it."). Mounting from the context menu and toolbar still works.
  - The menus' keys right-aligned (geos, file, view menus).
  - Two panes: a selection in one pane hidden when the other is
    active, back when it is active again.
  - The boot splash's full version line (matches GeoUltra info).
  - Icon colours by type: on the Theme page's "icons by type" part give
    a few types a colour (none, off), Save, use the theme: the icon view
    coloured by type; Settings' Desktop page "Icon colours: off" turns
    them off for every theme.
  - The print spooler: print a geoWrite page to the Ultimate's virtual
    printer (or a real printer on the serial bus): geoWrite is done at
    once, the page comes out while you go on. The menu bar shows
    "printing 1/1"; a click on it (or geos > print queue) opens the
    queue: pause, resume, cancel a job (the page ends at once).
  - The shared clipboard: copy text in geoWrite on drive C, quit; geoWrite
    on drive A (or in another task): paste gives the text. The same with
    geoPaint's photo scrap.
  - Task switching: C= + RUN/STOP in the desktop and in an application
    (geoWrite): the popup; new task, switch back and forth, close task;
    RUN/STOP closes the popup without a change. With Settings' REU page
    at 4 MB legacy, "new task" does nothing (no room).
  - Settings' Drives page: choose an image for an empty drive in the
    browser, long names off and on, none (unmount), a new image, a
    DNP's resize; the REU page's grid with your drives.

Done 2026-11-11: the right mouse button on the U64 ("Verified on
hardware").

Done 2026-10-30: the DirMaster reference DNP, the hibernation power cycle
(with and without C=), and the GEOULTRA/test and BACKUP folders (both kept).

To try by hand after gush step 3 (2026-11-06; the automatic tests ran in
VICE and on the U64, docs/design/GUSH.md "Step 3"): completion with `<-` while
typing; `wget http://...` and `ifconfig`; an external command: copy
`build/cmds/wc.cvt` into `GEOULTRA/bin` on the stick, then `wc FILE` or
`ls | wc` from any folder; the history across a `reboot` (cursor up); RUN/STOP held during
`while true; do echo x; done` (it should stop the loop).
Ideas welcome for which commands should become external ones, and
whether `/e` (drive E) should be reachable by path next (then modules
could live on the system drive).

Hand tests 2026-11-13 (the user at the U64, one at a time): the right
button, the menus and keys, the toolbar's buttons, sorting, the icon
view, the look and two panes pass. Found and fixed the same day: geos >
gush and settings did nothing (RunSys's name lost in r0), the delete
question named another file (now the entry or "N entries"), a drag never
started at turbo speed (the wait counted in rounds, now by the clock;
an unselected entry can be dragged at once), the desktop ignored the
folder chosen in GU Folder with two panes, the Settings boxes not in
columns, the theme dialogs over coloured cells, geoWrite 2.1 and geoPaint
patched for MegaPatch 3 hung at Open (DBGETFILES with MegaPatch's flag
bits, now taken as the plain list), the root merge searching again
inside itself, GU Folder falling off full geos menus (drive E's desk
accessories now first, with a place kept for them). New in Open
dialogs: a double click opens (a folder entered, a file opened).

Later the same day (the user, tests 2-12 of the list): drag and drop
(all six steps), its extras (a drop on drive B said "error $03": the
1541 image had 27 blocks free, correct but to be worded), Settings'
start, Desktop page, Cancel, the palette, the theme editor ("Mine"),
sorting, copy "skip", the System page (turbo, slow list, hibernation),
the pointer designs, two panes kept after a reboot, CVT to usb0 and
back pass. Fixed the same day: GU Folder, programs and documents not
starting with two panes (PanesKeep changed r6, r2, r3), Settings'
dialogs over coloured cells, the palette after Cancel (the desktop puts
the Ultimate's own back when its theme has none). Dropped by the user:
the choice of GEOS 2.0's deskTop and the Classic style. Failed: see the
list above (the INI bug, the Time page).

Hand tests 2026-11-14 (the user, build 060f600): a disk image dropped
on drive C refused ("Disk images stay on the Ultimate"), the places'
list under a pane's path text, the U button's roots, the frame round the
Theme page's swatch rows and Copy with a full list: all pass. The
earlier retests of 2026-11-13 evening (Settings' lines kept, the Time
page, MegaPatch's drive letters, the pane letters) pass as well.

Requests from the same session, to do:
- Done 2026-11-13: the GeoUltra info box: the version as
  vMAJOR.MINOR.PATCH-YYYYMMDD-HHMM (as UBoot64-v2; the numbers in the
  Makefile, the kernal's info block holds them, $C0E2 and $C0F5-$C0FA),
  no credits (the user: they belong in the README), "splash" shows
  drive E's splash file; tests/desktop/d16.py.
- Done 2026-11-13: gush's close button, an "x" at the right end of its
  status line (tests/gush/g22.py).
- Changed 2026-11-13 after the user's test (kernal module 87,
  drvlist.s; tests/drives/filedialog.py, mpdialog.py): the letters only
  in boxes that ask for MegaPatch 3's drive button (DBSETDRVICON, bit 6),
  and a click ends the dialog with MegaPatch's answer $88-$8B (the
  drive's number with bit 7; its -_G3_NewDlgBox read as behaviour
  reference): the application switches its own document drive. GEOS
  2.0's applications keep a document drive of their own and set it
  again after the box (geoWrite 2.1's openDocument), so a switch made
  inside the box was lost (error 1:05 opening a file from A). Originally
  (superseded): File boxes (DBGETFILES), decided by the user 2026-11-13: drive letters
  A B C D in every file box (not only for MegaPatch's DBSETDRVICON flag),
  four small buttons in the bottom strip left of the scroll arrows, only
  drives with an image, the current one inverted; a click switches the
  drive and builds the list anew (as entering a folder); the
  application gets the chosen name back on the current drive, as under
  MegaPatch. A new kernal overlay module (the resident areas are full).
  Built after the info box and gush's close button.
- Done 2026-11-14 (desktop.s Shortcuts: a GOTOX in each item, its x
  set at Start from the key's measured width; the desktop's own menus
  only, the user's choice): The menus: keyboard shortcuts right-aligned
  (by measured width).
- Done 2026-11-14 (docs/design/DESKTOP.md; the user chose the headings on the
  path line, a third click back to names; tests/desktop/d18.py):
  Sorting (the user, 2026-11-13): a reverse order (folders still first;
  sort= gets a "-" form, e.g. sort=-date), a small icon at the right of
  the path line that turns it round, and in the detailed view a click
  on a column's heading (name, size, date) sorts by it (a second click
  reverses).
- Done 2026-11-13: Settings' [desktop] lines lost (delete=, copy=,
  panes= ...; "delete at once" still asked). Cause: the desktop kept
  [desktop] as a list of four lines of its own (LIST_MAX), read no more
  and wrote only those four back at its next save. Now it reads and
  writes its keys with the shared ini.inc (inifile.s DeskText, KeyVal,
  SetLine: the file read anew, one key changed, written back); ini.inc's
  variables can live in the includer's overlay (INI_OV4). Measured on
  the U64 before and after (tests/desktop/d16u64.py). The empty
  [system] in the user's file: most likely the defaults chosen again in
  Settings (a default takes its key out); the pointer after a reboot
  (10.4) to retest (a plain reboot resumes the hibernated session,
  which may predate the change).
- Done 2026-11-14 (tests/desktop/d21.py, VICE): copy=newer with dated
  GEOS documents: tested only with plain files (no date) so far; a test
  with two dated documents (an older one left out, a newer one
  replacing).
- Disk images on the Ultimate's file system (decided by the user
  2026-11-13): (1) going into an image (D64, D71, D81, DNP) like a
  folder: the file engine loads it into free REU and serves it through
  a borrowed drive slot, as drive E (path /usb0/x/disk.d81/...), changes
  written back to the image when it is left; not for a mounted image;
  a large DNP only when the REU has room. (2) A double click on an image
  goes into it; mounting stays in the context menu, the toolbar and the
  mount dialog (until (1) exists a double click keeps mounting). (3)
  Disk image files (.d64 .d71 .d81 .dnp .g64) are not copied or moved
  onto GEOS drives A-D ("Disk images stay on the Ultimate's file
  system"); between Ultimate folders they may (not while mounted).
  Order: (3) now; (1) and (2) after the video's items. (1) and (2)
  done 2026-11-14 (engineimg.s, modules 88-90; open.s; FILE_ENGINE.md
  "Paths"; U64 tests tests/engine/imgu64.py, tests/desktop/d19u64.py). (3) done
  2026-11-13: tree.s ImageToGeos, before every single-file copy or move
  (paste, drag and drop, copy and move to the other pane), the message
  "Disk images stay on the Ultimate" (errors.s, ERR_IMAGE $60). The
  desktop core is full after it (0 bytes): room first for the next.
- Done 2026-11-14 (src/settings/chrome.s; VICE test-settings, the
  U64 with GeoUltra, Night, Flat and Mono: stripes, line and solid
  title bars, invert, bar and frame selections; the Theme page's
  overlay 1.1 KB free after the parser moved to the core):
  GeoUltra Settings in the desktop's theme (the user, 2026-11-13): its
  colours from the theme in use (desk, menu bar, frame lines, the side
  list's selection), and more chrome: frame lines round the whole
  window and between its parts, and a title bar with a stripe pattern
  (as GEOS windows have) carrying "GeoUltra Settings". The Theme page's
  "use" then repaints Settings itself in the theme at once (the user's
  test 2026-11-13: "use" changing nothing on the screen felt wrong).
- Done 2026-11-13 (the letters, U and the places' list under the path
  text; listin.s MenuRun, tests/desktop/d17.py): Two panes, a drive per pane (decided by the user 2026-11-13; the
  Ultimate's roots by a "U" button after E, the user the same day: a
  list under it of the roots that are there, sd, usb0, usb1, usb2): drive
  letters A B C D E at the right end of each pane's path line (only
  drives with an image; the pane's own drive inverted), a click
  switches that pane's drive; a click on the path text opens a list
  under it with what the sidebar holds (drives, the Ultimate's roots,
  favourites). The path text loses that room (cut from the left
  sooner). The desktop core has little room: list and letters in an
  overlay.
- Two panes: the inactive pane's selection hidden (kept, shown again
  when it is active; done 2026-11-14: list.s IsSelected answers none
  while panes.s draws the inactive pane, tests/desktop/d20.py); the new-folder report (left pane read, both path
  lines inverted) not reproduced in VICE yet: which way it was made.
- Done 2026-11-13: the Time page's NTP server from a list
  (time.google.com, time.windows.com, pool.ntp.org, as UBoot-v2) or
  custom (tests/settings/s3b.py).
- Done 2026-11-13 (the Time page, the user's test): a zone step shifts
  GEOS's clock by 15 minutes at once, summer time switched on or off by
  an hour when the date is in the EU's summer time (over midnight into
  the next day or the one before; the user chose the shift over asking
  the server); "now" stays inverted while it asks, the date line drawn
  again after, a failure said. The hour lost after a reboot
  (measured on the U64, 2026-11-13): the Ultimate's SET_TIME stores an
  hour less than given (firmware 3.15a, zones Western Europe and UK),
  while its GET_TIME gives the clock as the firmware's SNTP keeps it, in
  local time. Decided by the user: GeoUltra no longer writes the
  Ultimate's clock (FE_SETTIME, NTP, gush's date set only GEOS's and the
  CIA's) and takes its time as local time at a cold start. A time
  changed in GeoUltra (set..., zone, summer time) persists as `[time]
  adjust=` (minutes from the Ultimate's clock), added by the desktop
  after every cold start; "now" (a server) takes it out (the user's
  choice; tests s3b.py, s3cu64.py).
- Done 2026-11-13: up to 10 themes (the desktop's menu and Settings;
  the user), Copy with a full list says "Room for 10 themes. Delete one
  first." Done 2026-11-14: delete on the Theme page (a "delete" button
  left of the preview: asked first, "Delete the theme <name>? Its file
  goes at once."; the theme in use stays, "This theme is in use. Use
  another one first."; the last one stays; the one before shown after);
  room from the parser's move to the core, no second overlay needed
  (overlay 5: 831 bytes free). Test tests/settings/s46u64.py (its own
  Ztest theme; the user's files only read).
- Done 2026-11-13: the desktop's error dialog in words for the common
  errors (not enough room, directory full, cannot be written to, a file
  of that name, folder not empty, not found), the number for the rest.
- Done 2026-11-13: `make deploy` uploads only the cartridge; the apps
  DNP (drive C in the test folder) goes up with `make deploy-apps`.
- Closing an application on a large image (the 8 MB apps DNP) takes
  seconds: the whole image is written back. A message while it runs
  ("Writing drive C back"), and only the changed tracks: the Command
  Interface seeks in an open file (`DOS_CMD_FILE_SEEK`) and saves an REU
  range into it (`DOS_CMD_SAVE_REU` with address and length); to test
  on the U64: an open for writing that does not truncate the image.
- Done 2026-11-14: tests/gush/gu64.py edited a mounted image outside
  GeoUltra (FTP and c1541), which damaged GU Folder on the test D81 (the
  REU copy written back over it): gush and GU Folder now go onto drive A
  through FE_COPY (their CVTs in a scratch folder); the test also sets
  aside the user's HIBERNAT.BIN and gush_history (its reboot resumed
  or used them) and puts them back, boots build/geoultra64.crt by
  default, and takes the expected mount list and MOUNTS.INI line from
  the file itself (it had A and B only); 52 of 52 pass on the U64.

**Flaky conformance cases (2026-12-05):** GetString's cases fail now and
then in the full conformance run (b35: "ignores shortcuts", the GEOS 2.0
side's result never written; b36: "prompt after typing", one character
more on our side) and pass alone each time. Suspected: the harness's
key timing in warp (a key repeat). To look into before the next release.

## Upgrades (the user's decisions, 2026-12-05)

Issue #23 (a tester replaced Beta 1's crt and cfg: no pointer, no keys;
a fresh home folder worked) and Bruce Thomas's note on keeping serials.
Aim: people move to a newer version effortlessly; the user, 2026-12-05:
"prioritise proper version upgrade instructions and safeguards".
- **Detection:** `[system] version=` in SETTINGS.INI, written by each
  build. A start that finds another version (or none: before this
  scheme) runs an upgrade pass: what changed format checked or rebuilt,
  an old hibernation handled (below), then one line on the screen:
  "Updated from 0.9.1 to 0.9.2".
- **Format numbers (the user, 2026-12-05):** every file GeoUltra writes
  and reads back carries its own format number, not the release
  version: SETTINGS.INI, MOUNTS.INI and RECENT.INI a `[geoultra]
  format=` line, theme files a `format=` line (read leniently), FONTS.DNP
  a marker in the image, HIBERNAT.BIN the release version in its header
  (besides the build ID). No number: format 0 (before 0.9.2). A file is
  converted only when its own format changed; the release version stays
  in SETTINGS.INI only. User data (disk images, BACKUP, prints, font
  CVTs, gush's scripts and history) is not stamped.
- **Old hibernation:** a HIBERNAT.BIN of another build (never resumed:
  the build ID) is renamed HIBERNAT.OLD, with a note that the session
  could not be resumed (the images were written back before it was
  saved).
- **Ways out:** CTRL held at the start: a safe start for this session
  (built-in theme, no auto-execs, no hibernation, nothing on the stick
  changed), so Settings can repair things; the start screen names the
  key. Settings' System page: "back to defaults" (SETTINGS.INI kept as
  SETTINGS.OLD). No automatic safe start after a failed one (decided
  against).
- **What the user does:** replace geoultra64.crt and .cfg, start.
  The manual adds a checklist for careful users (a backup of GEOULTRA,
  no hibernated session, the version in the info box afterwards). An
  upgrade tool on the PC: after 1.0.
- **Test before each release:** an upgrade from the previous release's
  home folder (on a test copy) to the new build, on the U64.
- First: reproduce #23 (Beta 1, then Beta 2 on the same home folder).

## Localisation (the user's decisions, 2026-12-09)

From an outside proposal (multi-language support, EN/DE/FR/SV) and
Werner Weicht's test with German programs: German GEOS programs use the
system font's ASCII slots for national characters (ISO 646-DE / DIN
66003: `@`=§ `[`=Ä `\`=Ö `]`=Ü `{`=ä `|`=ö `}`=ü `~`=ß) and expect the
German keyboard (QWERTZ, `:` ö, `;` ä, `@` ü, `+` ß), so on GeoUltra
their menus showed `{|}` and the umlaut keys gave `:;@`.

- **Two settings:** the character set for programs (English or German:
  the system font's eight slots, the keyboard tables, `nationality`
  `$C010` = 1, GU PostScript's Real mode mapping those codes), and later
  GeoUltra's own interface language. Both take effect at the next fresh
  start, not live: open programs, tasks and a hibernated session hold the
  old state.
- **1.0:** the German character set for programs. The German glyphs are
  our own (their widths to be measured on German GEOS); the key tables
  are our own, from the behaviour of German GEOS (mist64's reassembly
  with `german_keyboard`, GDOS64's source by Markus Kanet: read only, a
  credit comment where it was used). The English and German tables and
  fonts are in the cartridge and copied over the resident ones at the
  start: no resident room.
- **1.1:** GeoUltra's interface in German: the English text stays in the
  source, a build step makes the German images from a translation file;
  English and German both in the cartridge (with GUlliver and GUru, an
  estimated 750 KB of the 1 MiB); further languages as packs on the stick
  (`GEOULTRA/lang/<language>`, checked against the version, loaded at the
  start instead of the English images). README and manual in German
  perhaps in 1.1; the other documents stay English. French and Swedish
  only with their GEOS disks to test against.
- **gush** always uses the English character set (GUSH.md, "Keys and the
  line editor").
- **Done first (2026-12-09):** GEOS 2.0's own keyboard behaviour, which
  the German tables build on: the up arrow `^`, the pound key KEY_BPS,
  CTRL + a letter $01-$1A, the nine C= replacements (`{ } | _ \ ~ ``)
  (src/kernal/keyboard.s, ARCHITECTURE.md "Keyboard"); and the system
  font's character 128, the C= sign of Berkeley's menu shortcuts (#29).

## Still open

- A default icon (the user, 2026-11-27): done the same day for 0.9.1. A
  GEOS file whose header icon is in GEOS's format but all zero (63 zero
  bytes) gets the generic icon in the icon view, not an empty place
  (iconview.s; tests/desktop/d41.py).
- ToBASIC's typed command (RUN) does not arrive on the user's U64 with
  JiffyDOS as the kernal ROM (VICE with the stock ROMs: it does), also
  at 1 MHz (2026-11-27). Suspected: JiffyDOS's start sets its own NMI
  vector or clears the keyboard queue after the NMIs. For 0.9.1, with a
  U64 test; Beta 1 documents it (type RUN).
- U64 tests failing before 2026-11-27's changes too (checked against
  ddb6369): s5u64 "gunew.d71 made and mounted on D" (made, but the mount
  reports DEV_NOT_FOUND) and spu64 "spool=2048: banks above 27-28 taken"
  (no extra banks shown). geoludou64 and themeu64 need drive C (the apps
  DNP) mounted, s5u64 and spu64 the room without it: their setups differ
  (to note in each test). After Beta 1.
- The GEOS 2.0 deskTop's geos menu does not list drive E's desk
  accessories (GU Folder): the deskTop collects them while reading drive
  A's directory itself, not through `FindFTypes`, where the kernal adds
  E's (applications such as geoWrite list them). GeoUltra's own desktop
  will; until then GU Folder is reached from an application's geos menu
  (user's hand test 2026-11-06).

- The Command Interface unlock at boot (`$AB` to `$D038`, `$CD` to `$D036`,
  mount.s) did not bring the UCI up on the U64 on 2026-11-04 after a
  GDOS64 session had left it disabled in the running settings (nothing
  mounted). Retested the same day with the interface disabled after a
  plain reboot: the unlock worked. `MountAll` now waits up to about 2 s
  for the interface after the unlock (as the Ultimate library does); the
  state after a GDOS64 session is still to retest.
- geoPublish: both unkeyed copies the user has fail on GeoUltra, genuine
  GEOS 2.0 (VICE) and GDOS64 (U64, user's test 2026-11-04): defective
  copies; a working one later, e.g. from the original disks through the
  serial bypass.
- Native folders without a name in their header (DirMaster leaves it
  empty): done 2026-11-26, OpenDisk takes the entry's name in the parent
  folder (reudrv.s EntryName, module 82; tests/drives/folders.py).
- BASIC programs on GeoUltra drives: done 2026-11-26. GEOS 2.0's
  deskTop loads a BASIC file itself only when it loads at $0801 and has
  fewer than 121 blocks (r5 = its entry); any other it starts with r5 = 0
  and `LOAD "name",8[,1]` (its code read for behaviour only), which BASIC
  would send to the IEC bus. ToBASIC now reads such a file from the
  GeoUltra drive into REU bank 188 and fetches it into place after the
  switch to BASIC ($0801-$9FFF; others go to the bus as before), typing
  what followed ":" or RUN. The boot files of GEOS 2.0, Wheels,
  MegaPatch3 and GDOS64 (the names on their disks) are refused with a
  dialog in both ways (tobasic.s, modules 128-130; tests/drives/tobasic.py,
  `make test-tobasic`). Since the same day (the user's decision) GeoUltra's desktop
  (open on a PRG, desktop.s Ov_RunPrg; d40.py) and gush (the PRG's name,
  prog.s RunPrg; g23.py) run a PRG of a GEOS drive this way, asked
  first, through the shared src/inc/prgrun.inc (LOAD "name",dev,1; the
  kernal types RUN for a program at $0801 with ",1" too).

- Conformance, the menu case where GEOS 2.0 showed "System error" after a
  click on the third item of the test's sub-menu: settled 2026-11-26, a
  test artefact. GEOS 2.0 lays the items out 14 dots apart as the
  sub-menu expects and, in a vertical menu of its own, calls the third
  item wherever it is clicked (two new cases, GeoUltra passes them); in
  the open constrained sub-menu the harness's injected press misses
  (GEOS 2.0 calls nothing at y 44-46 and a fourth, non-existent item
  from y 48: the bytes after the structure, a jump into its disk driver
  area, the BRK found at $F236 through its menu dispatch), as its own
  input driver moves the pointer between the events
  (tests/conformance/menu.py, `action`).

- Extended jump table: settled, `guExtTable` (`$C0E4`) points to it
  (ARCHITECTURE, "Folders").
