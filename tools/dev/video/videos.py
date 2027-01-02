#!/usr/bin/env python3
"""The playlist for 1.0 (docs/ROADMAP.md): what each video shows and says, from the takes of
playlist.py (U64), companionrec.py and vice128.py (c128-*), made with vice128edit.py.

  videos.py [NUMBER ...]      (all, side by side: a few minutes) -> build/video/out/N-name.mp4

A scene: (take, from, to, chapter, caption, voice[, read]); take "img": from = the files, "card":
from = the lines. Chapters are said as scenes start; "" joins the scene to the chapter before."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "..", "build", "video")
U64 = "Recorded on an Ultimate 64 at real speed, waiting times cut"
URL = "github.com/xahmol/geoultra"
PROGRAMS = "geoWrite and geoPaint: Berkeley Softworks; not part of GeoUltra"

NEED = ("card", [["What you need", 64, True],
                 ["An Ultimate 64, Ultimate 64 Elite or Commodore 64 Ultimate, firmware 3.15 (C64 Ultimate: 1.2.0) or later", 30, False],
                 ["or a C64 with an Ultimate II+ or II+L, at the C64's own speed", 30, False],
                 ["or a C128 with an Ultimate II+: GeoUltra128", 30, False],
                 ["A USB stick or SD card, a mouse, and your own GEOS programs as disk images", 30, False]], None)

VIDEOS = {
 1: ("highlights", ["GeoUltra 1.0", "The highlights"], U64,
     "GeoUltra one point oh. A graphical desktop for the Commodore 64 with an Ultimate, that runs your GEOS programs.", [
  ("start", None, "desktop", "Start", "From power-on to the desktop", "GeoUltra starts from a cartridge file on the Ultimate. A few seconds after power on, the desktop is there."),
  ("views", "start", "detailed", "The desktop", "Drives, the Ultimate's USB stick and SD card, favourites", "It shows your disk images as drives, next to the Ultimate's own USB stick and SD card. As a list, as icons, or with sizes and dates."),
  ("mounting", "start", "mounted", "Disk images", "A disk image mounted with two clicks", "Disk images are mounted with two clicks, and are there again at the next start. Native images have real folders."),
  ("panes", "start", "dropped", "Two panes", "A GEOS document dragged to the USB stick", "With two panes you drag files from one place to another. Here a GEOS picture goes from a disk image to the stick."),
  ("writing", "start", "typed", "GEOS programs", "geoWrite 2.1", "Your own GEOS programs run on it, such as geoWrite. Nobody can promise every GEOS program; the manual lists what was tested."),
  ("writing", "copied", "tasks2", "Tasks", "Several programs at once: C= + RUN/STOP", "Several programs can be open at once. geoWrite waits as it is, while geoPaint starts beside it, and one clipboard serves them all.", {"clipboard": 2, "tasks2": 2}),
  ("hibernate", "letter", "goes on", "Hibernation", "Saved, switched off, switched on: everything is back", "Hibernation saves the whole session to the stick. Switch off, switch on again, and you go on where you were.", {"saved": 2, "back": 2}),
  ("themes", "start", "night", "Themes", "Flat, Wheels, Night and more", "Themes change how the desktop looks, and you can make your own."),
  ("in-fr", None, "menu", "Languages", "English, German, and nine more as files on the stick", "GeoUltra speaks English and German, with nine more languages as files on the stick. This is French."),
  ("printing", "brochure", "printed", "Printing", "From geoWrite to a PDF file on the stick", "Printing goes through a queue, to the Ultimate's printer emulation, or straight to a PDF file."),
  ("img", ["pdf-1.png", "pdf-2.png"], None, "", "The PDF from the stick, opened on a PC", "This is that PDF, opened on a PC."),
  ("gulliver", "programs", "picture", "GUlliver", "GUlliver: web pages, with pictures, and Gopher", "GUlliver is a browser for the web and Gopher, on a disk of its own. This is a page of my own site, with its picture.", {"started": 1.5, "post": 1.5, "picture": 2.5}),
  ("guru", "started", "menu", "GUru", "GUru: a terminal for bulletin boards", "GUru calls bulletin boards, in PETSCII and in ANSI.", {"call": 2, "menu": 2}),
  ("c128-views", "list", "back", "GeoUltra128", "GeoUltra128 in 80 columns (recorded in VICE)", "For the Commodore one twenty-eight there is GeoUltra one twenty-eight, in forty and in eighty columns. This part is recorded in the VICE emulator."),
  ("companion", "release", "fetched", "The Companion", "GeoUltra Companion on a PC", "And on a PC, the Companion upgrades GeoUltra over the network and fetches your prints."),
  NEED[:1] + (NEED[1], None, "What you need", "More in the next video: installing and the first start", "This is what you need. An Ultimate 64 or Commodore 64 Ultimate. Testers also use it on a C 64 with an Ultimate two plus, at the computer's own speed. Your GEOS programs are your own: they are not part of GeoUltra."),
 ]),
 2: ("installing", ["Installing GeoUltra", "GeoUltra 1.0: the files, the first start, the first disk"], U64,
     "GeoUltra one point oh. Installing, and the first start.", [
  NEED[:1] + (NEED[1], None, "What you need", "The download is free, on GitHub", "You need an Ultimate 64 or a Commodore 64 Ultimate with recent firmware, a USB stick or SD card, and a mouse. A C 64 with an Ultimate two plus works too, and the C one twenty-eight has its own version."),
  ("card", [["Two files on the stick", 64, True], ["/USB0/GEOULTRA/geoultra64.crt", 40, False], ["/USB0/GEOULTRA/geoultra64.cfg", 40, False], ["Keep both names, in the same folder. Add your own disk images: D64, D71, D81 or DNP.", 30, False]], None, "Two files", "From geoultra-1.0.0-crt.zip", "Copy two files from the download into one folder on the stick. The cartridge, and the configuration file beside it, which sets the memory expansion to sixteen megabytes and switches on what GeoUltra needs, for this session only."),
  ("card", [["Start it", 64, True], ["Open the Ultimate's menu, go to geoultra64.crt and run it", 36, False], ["Or make it the start-up cartridge. Then set these yourself, once:", 30, False], ["REU enabled, 16 MB, and the Command Interface enabled", 30, False]], None, "Starting", "In the Ultimate's own menu", "In the Ultimate's menu, go to the cartridge file and run it. You can also make it the start-up cartridge. In that case the configuration file is not used, so set the memory expansion and the command interface yourself, once."),
  ("first", None, "desktop", "The first start", "The first start: no settings yet, no disks mounted", "This is a first start. GeoUltra makes its own folder on the stick, and opens the desktop. Everything that comes with it is on drive E: the desktop, the settings, fonts and printer drivers."),
  ("mounting", "start", "disks", "Your first disk image", "The sidebar: drives, the Ultimate, favourites", "Now your first disk image. Click the USB stick, or a favourite folder, in the sidebar, and find the image."),
  ("mounting", "disks", "mounted", "", "The icon at the end of the line, then the drive", "Click the icon at the end of its line, and choose a drive. GeoUltra remembers it, and mounts it again at every start."),
  ("writing", "start", "typed", "A GEOS program", "A document opens in its own program", "With a disk that has geoWrite on it in one drive, a document on another drive opens with a double click.", {"geowrite": 1.5}),
  ("card", [["Serial numbers", 64, True], ["Many GEOS programs belong to the serial number of one GEOS boot disk", 32, False], ["Mount your GEOS 2.0 boot disk once: GeoUltra takes its number", 32, False], ["More in the manual, under Serial numbers", 32, False]], None, "Serial numbers", "When a program asks for the same GEOS disk", "If a program says that it wants the same GEOS disk, mount your own GEOS boot disk once. GeoUltra then uses its serial number. The manual explains it."),
  ("hibernate", "letter", "back", "Switching off", "geos > GeoUltra > hibernate now", "Before you switch off, choose hibernate now. It saves your disks and the whole session. At the next start, everything is back.", {"saved": 2, "back": 2}),
  ("card", [["If something goes wrong", 64, True], ["Hold CTRL while it starts: a safe start with the standard settings", 34, False], ["Hold C=: a fresh start, without the saved session", 34, False], ["Images you write to are first copied to GEOULTRA/BACKUP (up to 2 MB)", 34, False]], None, "If something goes wrong", "Two keys to remember", "Two keys to remember. Hold control while it starts for a safe start with standard settings, and the Commodore key for a fresh start. And keep copies of the disk images that matter to you."),
  ("companion", "added", "upgraded", "Upgrading", "GeoUltra Companion, for Windows, Linux and macOS", "For later versions, the Companion on your PC puts the new files on the stick over the network. Your settings and disks stay as they are, and the old version is kept."),
 ]),
 3: ("desktop", ["The desktop and your files", "GeoUltra 1.0"], U64,
     "GeoUltra one point oh. The desktop and your files.", [
  ("views", "start", "list", "The desktop", "Drives A to E, the Ultimate's storage, favourites", "At the left are the drives, A to E, then the Ultimate's USB stick and SD card, and your favourite folders. A click opens one."),
  ("views", "list", "listed", "Views", "Names, icons, sizes and dates", "One button goes through the views. Icons, a list with sizes and dates, and the short list again."),
  ("views", "listed", "info", "Folders", "A folder on a native disk, and a file's details", "Drive A is a native disk image, with real folders. The button with the i shows what a file is, with its icon, its author and its description.", {"info": 2}),
  ("mounting", "start", "mounted", "Mounting a disk image", "From the stick to a drive", "The stick's files are in the same desktop. An image gets a drive with the icon at the end of its line. It is then kept in the memory expansion, which makes it fast, and changes are written back to the file by themselves."),
  ("panes", "start", "panes", "Two panes", "Two places beside each other", "With two panes you see two places beside each other. Here a disk image at the left, and a folder on the stick at the right.", {"panes": 1.5}),
  ("panes", "panes", "dropped", "Drag and drop", "A GEOS file on the stick becomes a CVT file", "Files are copied by dragging them. A GEOS document becomes one ordinary file on the stick, which you can take to a PC, and turns back into a GEOS document when you drag it to a drive.", {"dropped": 2}),
  ("themes", "start", "night", "Themes", "Flat, Wheels and Night", "The view menu has the themes. Flat. A look after Wheels. And night, for the evening.", {"flat": 1.5, "wheels": 1.5, "night": 1.5}),
  ("themes", "night", "pointer", "Your own theme", "Settings: every part has its own colours", "In Settings you make your own. Every part of the screen has its own colours, and the small picture shows the result. The mouse pointer can be changed as well, also for one that you drew yourself.", {"editor": 1.5, "part": 1.5, "pointer": 2}),
  ("language", None, "language", "Languages", "Settings > System > Language", "The language is in Settings too. English and German are built in."),
  ("in-nl", None, "menu", "", "Dutch, checked by a native speaker", "Nine more come as files for the stick. Dutch,", {"menu": 1.5}),
  ("in-fr", None, "menu", "", "French: made with AI, corrections are welcome", "French,", {"menu": 1.5}),
  ("in-sv", None, "menu", "", "Swedish: made with AI, corrections are welcome", "Swedish, and others. They were made with the help of A I, so corrections are welcome.", {"menu": 1.5}),
  ("shell", None, "line4", "gush", "gush, the shell: for those who like to type", "And if you would rather type, there is gush, a shell. It lists files, shows texts from the stick, and runs small scripts.", {"line2": 1.2, "line3": 1.2, "line4": 1.5}),
 ]),
 4: ("programs", ["Working with GEOS programs", "GeoUltra 1.0"], U64,
     "GeoUltra one point oh. Working with GEOS programs.", [
  ("writing", "start", "geowrite", "Opening a document", "A document opens in the program that made it", "A double click opens a document in the program that made it. Here it is on drive B, and geoWrite is in a folder on drive A. GeoUltra finds it."),
  ("writing", "geowrite", "typed", "geoWrite", "geoWrite 2.1, unchanged", "This is Berkeley's own geoWrite, unchanged. With the Ultimate 64's turbo it keeps up with your typing. Clocks and double clicks stay at their normal speed."),
  ("writing", "typed", "clipboard", "The clipboard", "Copied in one task, shown in another", "Text that you copy goes to GeoUltra's clipboard. It belongs to the whole system, so a second task sees it too, and it is the same on every drive.", {"selected": 1.2, "tasks": 1.5, "clipboard": 2.5}),
  ("writing", "closed", "again", "Tasks", "C= + RUN/STOP: the task list", "The Commodore key with run stop opens the list of tasks, in every program. geoWrite waits in one of them, exactly as it was, while geoPaint works in the other. Choose it, and you are back in your text.", {"geopaint": 1.5, "tasks2": 2, "again": 1.5}),
  ("painting", "geopaint", "ellipse", "geoPaint", "geoPaint 2.0, in colour", "geoPaint works as it always did. A tool, a colour from the bar, and a shape in the picture."),
  ("hibernate", "letter", "saved", "Hibernation", "Hibernate now: every task and every disk saved", "To stop for the day, choose hibernate now. All tasks and disks are saved on the stick, and the computer can be switched off.", {"list": 1.2, "saved": 2.5}),
  ("hibernate", "saved", "goes on", "", "Off and on again", "Switched on again, the letter is back on the screen, and you can go on writing.", {"back": 2, "goes on": 1.5}),
  ("card", [["Which programs work?", 64, True], ["Programs written by the rules of GEOS 2.0 are the aim", 34, False], ["Nobody can promise all of them: GEOS has many versions and add-ons", 34, False], ["The manual lists what was tested. Reports are welcome on GitHub.", 34, False]], None, "Which programs work?", "What was tested is in the manual", "Will your program work? GeoUltra keeps to the rules of GEOS two point oh, so programs that do the same are the aim. Nobody can promise all of them. The manual lists what was tested, and reports are welcome."),
 ]),
 5: ("printing", ["Printing and fonts", "GeoUltra 1.0"], U64,
     "GeoUltra one point oh. Printing, and fonts.", [
  ("printing", None, "desktop", "Choosing a printer", "Settings > Printing", "Four printers are built in. An Epson and a Commodore one, for the Ultimate's printer emulation or a real printer, and two that write a PDF file. I choose the PDF.", {"settings": 2, "pdf": 2}),
  ("printing", "desktop", "sent", "From geoWrite", "High quality prints the document as you see it", "Then print from the program as always. High quality prints the document as you see it, with its fonts and pictures.", {"filemenu": 1.5, "dialog": 2.5}),
  ("printing", "sent", "queue", "The print queue", "The queue prints while you go on", "The pages go into a queue in the memory expansion. The program is free again soon, and the queue works on by itself. It even survives switching off, when you hibernate."),
  ("img", ["pdf-1.png", "pdf-2.png", "pdf-3.png"], None, "The PDF", "GEOULTRA/print on the stick, opened on a PC", "The PDF is in the print folder on the stick. This is how it looks on a PC, every dot as GEOS made it."),
  ("postscript", None, "done", "PostScript", "The right button > make PostScript", "For sharper letters there is PostScript. Right click on a geoWrite document, and choose make PostScript. GeoUltra reads the document itself, and writes a file with real text.", {"menu": 1.5, "box": 2.5, "done": 1.5}),
  ("img", ["ps-1.png", "ps-2.png"], None, "", "The same document through PostScript", "The same document, as a PDF made from that file. The letters are sharp at any size, and you can search the text."),
  ("companion", "upgraded", "row", "On your PC", "GeoUltra Companion fetches the prints", "The Companion fetches the prints from the Ultimate over the network, and makes the PDF from the PostScript file by itself."),
  ("fonts", None, "fontmenu", "Fonts", "GeoUltra's own fonts, in ten families", "GeoUltra brings ten font families of its own. Programs have room for only a few fonts in their list, so a setting can leave those of your disks out, as here. Another disk has the same fonts with the letters of other languages. Fonts of your own can be installed for the whole system.", {"fonts": 2, "fontmenu": 3}),
 ]),
 6: ("online", ["GUlliver and GUru", "GeoUltra 1.0 online"], U64,
     "GeoUltra one point oh, online. GUlliver, a browser, and GUru, a terminal for bulletin boards.", [
  ("gulliver", None, "programs", "Programs", "Programs made for GeoUltra, on a disk of their own", "Both are on a disk of their own, in GeoUltra's folder for programs. Programs in the sidebar opens it, and no drive is needed."),
  ("gulliver", "programs", "favourites", "GUlliver", "GUlliver: the web and Gopher as text, with pictures", "GUlliver shows web pages and Gopher as text, without scripts. It starts with a page of its own, with ways to search and your favourites. To begin with, those are bulletin boards: it shares its address book with GUru.", {"started": 2, "favourites": 2}),
  ("companion", "saved", "web", "Secure pages", "GeoUltra Companion: Web pages for GUlliver", "Most of the web is encrypted today, which is too much for a Commodore 64. With this switch on, the Companion on your PC fetches such pages, and pictures, for GUlliver."),
  ("gulliver", "favourites", "picture", "A page and its picture", "IDreamtIn8Bits.com: the New Year card for the Ultimate 64", "Type an address, and the page is there. This is a post on my own site, about a New Year card for the Ultimate 64. Pictures are links: click one, and it is drawn in black and white.", {"post": 3, "picture": 4}),
  ("gulliver", "picture", "pictures", "Pictures with every page", "commodore.net, with page > always show pictures", "Commodore's own site, on a Commodore. One choice in the menu, and pictures come with every page.", {"commodore": 2, "always": 1.5, "pictures": 3}),
  ("gulliver", "pictures", "down3", "", "commodore.net: the Commodore 64 Ultimate", "The space bar goes a page down, and the pictures come in one after another.", {"down0": 1, "down1": 2.5, "down2": 2.5, "down3": 2.5}),
  ("gulliver", "down3", "u2", "", "ultimate64.com: the home of the Ultimate", "And this is the site of Gideon Zweijtzer, who makes the Ultimate.", {"ultimate": 3, "u0": 2.5, "u1": 2.5, "u2": 2.5}),
  ("guru", "programs", "boards", "GUru", "GUru: PETSCII and ANSI, with an address book", "GUru calls bulletin boards. Its address book has boards to begin with, in PETSCII and in ANSI, and you can add your own.", {"started": 2, "boards": 2.5}),
  ("guru", "back", "menu", "A PETSCII board", "The IDreamtIn8Bits BBS", "One key makes the call. This is my own board, with all its colours and graphics.", {"call": 3, "menu": 2.5}),
  ("guru", "menu", "news", "", "News, read on the board", "Read the news, write messages, and fetch files with X modem or Punter.", {"news": 3}),
  ("petscii-word", "boards", "call1", "", "Word BBS, in PETSCII", "Another one in PETSCII is Word BBS. All of this is drawn with the Commodore's own characters.", {"call0": 1.5, "call1": 4}),
  ("ansi-acid", "started", "call1", "ANSI boards", "ACiD Underworld, in ANSI", "Many boards were made for the PC, and draw in ANSI. GUru sees that by itself, and shows all eighty columns, in small letters, on a C 64. This is ACiD Underworld.", {"boards": 2, "call0": 3, "call1": 2}),
  ("ansi-fluph", "boards", "call1", "", "Fluph, in ANSI", "And this one is called Fluph. The pictures are made of coloured letters and blocks, and they look the way their artists drew them.", {"call0": 4, "call1": 2}),
 ]),
 7: ("geoultra128", ["GeoUltra128", "GeoUltra 1.0 for the Commodore 128"], "Recorded in VICE with an emulated Ultimate, at real speed, waiting times cut",
     "GeoUltra one twenty-eight. GeoUltra for the Commodore one twenty-eight, recorded in the VICE emulator.", [
  ("c128-views", None, "list", "The desktop", "The desktop in 80 columns: type, size, date and time in one list", "In eighty columns, the desktop shows the type, size, date and time of every file in one list."),
  ("c128-views", "list", "back", "Views", "Three views: the wide list, the list with an information panel, icons", "One button goes through the views. The list with an information panel beside it, icons, five in a row, and the wide list again."),
  ("c128-write", None, "empty", "geoWrite 128", "geoWrite 128 from a folder on a native drive", "The disk in drive A is a native image of four megabytes, with real folders. geoWrite one twenty-eight starts from one of them, and makes a new letter there."),
  ("c128-write", "type", "typed", "Writing a letter", "The whole width of the page fits on the screen", "This is where eighty columns help most. The whole width of the page fits on the screen, so nothing scrolls to the side while you type."),
  ("c128-gush", None, "help4", "gush", "gush, the shell: files, documents and small scripts", "Gush is GeoUltra's shell. It lists the files on a drive, shows a text file from the USB stick, and runs small scripts, such as this loop.", {"ls1": 1.5, "cat2": 1.5, "for3": 1.5, "help4": 1.5}),
  ("c128-gulliver", None, "over", "GUlliver", "GUlliver: the latest posts of IDreamtIn8Bits.com", "GUru and Gulliver bring the C one twenty-eight online. Gulliver shows web pages as text, here the latest posts of I Dreamt In Eight Bits.", {"feed": 3, "down": 1.5, "favs": 1.5}),
  ("c128-guru", None, "next", "GUru", "GUru: a bulletin board in 80 columns and 16 colours", "GUru calls bulletin boards. This one answers a Commodore one twenty-eight in eighty columns, with all sixteen colours.", {"call": 3.5, "next": 4}),
  ("card", [["What you need", 64, True], ["A Commodore 128 with an Ultimate II+ (USB stick)", 36, False], ["40 or 80 columns: the 40/80 key chooses at the start", 36, False], ["GEOS 64 and GEOS 128 programs, your own, as disk images", 36, False]], None, "What you need", "The files are in a download of their own", "You need a C one twenty-eight with an Ultimate two plus. It works in forty and in eighty columns, and has a download and a manual of its own."),
 ]),
 8: ("companion", ["GeoUltra Companion", "GeoUltra 1.0, from your PC"], "For Windows, Linux and macOS. Shown with a simulated Ultimate; waiting times cut",
     "The GeoUltra Companion. A program for your PC, that works with GeoUltra over the network.", [
  ("companion", None, "added", "Adding your Ultimate", "A name, its address, and Find", "First tell it where your Ultimate is. Type a name and the address, and Find looks for GeoUltra on the stick.", {"empty": 1, "found": 1.5}),
  ("companion", "added", "upgraded", "Upgrading", "The newest release from GitHub to the stick", "The upgrade tab looks for the newest release on GitHub, and puts it on the stick. The old version is kept under its own name, and your settings, disks and prints stay as they are.", {"release": 1.5}),
  ("companion", "upgraded", "row", "Prints", "PDF and PostScript files, fetched from the Ultimate", "The prints tab fetches what you printed. PostScript files become PDFs right away. It can also keep watching, and open or print each new one."),
  ("img", ["ps-1.png", "ps-2.png"], None, "", "A geoWrite document as a PDF", "This is a geoWrite document, as such a PDF."),
  ("companion", "row", "icons", "Disk images", "D64, D71, D81 and DNP: two lists beside each other", "The disk images tab opens GEOS disks on the PC, with the real icons of the files.", {"image": 1.5, "icons": 2}),
  ("companion", "icons", "next", "Looking into files", "A geoWrite document and a geoPaint picture, read on the PC", "It shows what is in a document, without GEOS. The text of a geoWrite document, or a picture made with geoPaint. Both can be saved for programs on the PC.", {"about": 2.5, "next": 2.5}),
  ("companion", "next", "copied", "", "Copying between disks and folders", "Files are copied between disk images, folders on the PC, and the Ultimate.", {"copied": 1.5}),
  ("companion", "copied", "resized", "", "A native image made larger", "A native image that is too small, or too large, gets another size here. Its files stay as they are, and a copy of the image is kept first.", {"native": 1, "size": 2, "larger": 1.5, "resized": 2}),
  ("companion", "resized", "saved", "Pointers", "Your own mouse pointer", "And you can draw a mouse pointer of your own. Save it on the Ultimate, and choose it in GeoUltra's settings."),
  ("companion", "saved", "web", "Web pages", "Web pages for GUlliver", "One switch more. With it on, GUlliver, GeoUltra's browser, gets encrypted web pages and pictures through your PC."),
 ]),
}


def script(n):
    name, title, note, say, scenes = VIDEOS[n]
    made = []
    for s in scenes:
        take, a, b, chapter, caption, voice, *read = s
        one = {"chapter": chapter, "caption": caption, "voice": voice}
        if take == "img":
            one["images"] = a
        elif take == "card":
            one["lines"] = a
        else:
            one.update(take=take, to=b, read=read[0] if read else {})
            if a:
                one["from"] = a
        made.append(one)
    credit = [["github.com/xahmol/geoultra", 48, True], ["Code: Xander Mol, written with Claude (Anthropic)", 32, False]]
    if n != 8:
        credit.append([PROGRAMS, 28, False])
    if n in (1, 7):
        credit.append(["Emulator: VICE, Port64's version", 28, False])
    credit.append(["Narration: Piper text-to-speech, voice \"Alba\" (CC BY 4.0)", 28, False])
    return name, {"title": {"lines": [[title[0], 88, True], [title[1], 44, False], [note, 32, False]], "voice": say},
                  "scenes": made, "closing": {"lines": credit, "voice": "Made with the help of Claude, an A I from Anthropic."}}


def main():
    jobs = []
    os.makedirs(os.path.join(OUT, "out"), exist_ok=True)
    for n in [int(x) for x in sys.argv[1:]] or VIDEOS:
        name, s = script(n)
        base = os.path.join(OUT, "out", "%d-%s" % (n, name))
        with open(base + ".json", "w") as f:
            json.dump(s, f, indent=1, ensure_ascii=False)
        with open(base + ".log", "w") as log:
            jobs.append((base, subprocess.Popen([sys.executable, os.path.join(HERE, "vice128edit.py"), base + ".json", base + ".mp4"],
                                                env=dict(os.environ, TAKES=os.path.join(OUT, "takes")), stdout=log, stderr=log)))
    bad = 0
    for base, p in jobs:
        bad |= p.wait()
        print(open(base + ".log").read().splitlines()[-1])
    return bad


if __name__ == "__main__":
    sys.exit(main())
