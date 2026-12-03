# geoPublish document format (working notes)

What GeoUltra knows about the files geoPublish 1.x writes ("Publish Doc
V1.0" documents), for its own tools (a planned reader that draws a page's
layout, and the geoPublish sample leaflet on the roadmap). **Incomplete**:
each item says whether it is established (seen the same in every document
examined) or a guess still to check. Corrections are welcome (an issue on
GitHub, see CONTRIBUTING.md).

Sources, read for behaviour only and described in our own words:

- Todd S. Elliott's commented disassembly of parts of geoPublish (2003),
  as mirrored at
  https://lyonlabs.lillianskinner.ca/commodore/onrequest/geos/todd-elliott/index.html
  (record sizes and buffers below, the photo-scrap records).
- Four geoPublish documents from users (among them Bruce Thomas's
  calendar), examined byte by byte: 1 to 3 pages, one or two text files,
  with and without photo scraps. They are not distributed.

Offsets are in hex; records are the VLIR records of the document (127 in
the index, 0-126); "page" is a page of the publication; coordinates are
geoPublish's page pixels at 80 dpi.

## Records

| Record | Contents | Size seen | Status |
| ------ | -------- | --------- | ------ |
| 0 | General data (below) | 581 ($245; geoPublish reads at most $245) | established |
| 1-16 | Page 1-16: its text regions | 609 each, present for each page of the document | established |
| 17, 18 | The two master pages (left and right) | 364 ($16C, the most geoPublish reads for a master page) | established |
| 19-34 | Page 1-16's graphics objects (page n in record 18 + n) | 9 to 332 | established (record per page); contents open |
| 35-52 | not seen in use | - | open |
| 53-126 | Photo scraps (bitmaps) the graphics objects refer to: geoPublish takes the first free record from 53 on | 49 to 9217 | established (from the disassembly and the documents) |

A document has at most 16 pages (records 1-16). A page with no text
region still has its 609-byte record.

## Record 0: general data

| Offset | Contents | Status |
| ------ | -------- | ------ |
| $04-$05, $06-$07 | words: 639 and 751 in two documents (the page's last pixel column and row?), other values in the other two | guess |
| $0F | the number of pages | established (matches records 1-16 in all four) |
| $10-$19 | $FF or $00 per byte | open |
| $1C on | the text files placed in the document, one entry of $22 (34) bytes each: +$00 the GEOS file name (16 characters, padded with $00); +$11 the number of regions the file's text fills | name established; +$11 a guess (matches all four) |
| $22C-$22F | four bytes: the default margins of a new region (5 or 10 pixels) | guess (matches the regions' margins) |
| the rest | open | open |

In library files (master page and page layout libraries), record 0 holds
the library's entry names instead (up to $1A0 bytes).

## Records 1-16: a page's text regions

Byte 0: the number of regions (0-n). Then 18 bytes per region, in the
order geoPublish keeps them; the rest of the 609 bytes is mostly zero (one
document keeps a deleted region's bytes after the last one: only byte 0's
count counts).

| Offset | Contents | Status |
| ------ | -------- | ------ |
| +$00, +$02 | x1, y1 (words): the region's top left corner | established |
| +$04, +$06 | x2, y2 (words): its bottom right corner (y up to $2CC = 716 seen) | established |
| +$08 | $00 in regions without text; else values $21-$8C | open |
| +$09 | in regions with text: 1, 2, 3 ... the order in which the text flows from region to region | guess (matches all documents) |
| +$0A | 1: the region holds text; 0: empty | guess |
| +$0B-+$0E | four margins in pixels (left, top, right, bottom: order a guess) | margins established, order open |
| +$0F-+$11 | $00 (once $B8 at +$0F) | open |

## Records 17, 18: master pages

The parts every page shows (headers, page numbers, rules): 364 bytes
each, loaded at $739F while geoPublish edits them. Contents open.

## Records 19-34: graphics objects

The lines, boxes, circles, text in graphics fonts and photo scraps of a
page, as a list of objects (byte 6 of the structure geoPublish keeps in
memory counts them; a photo scrap object refers to its record from 53
on). Up to $1000 bytes while editing (at $5A80). Contents open.

## Records 53-126: photo scraps

A placed photo scrap's bitmap, one record each; geoPublish searches the
index from record 53 for an unused one and enters it there. Format: the
photo scrap format (compressed bitmap), to be confirmed against
geoPaint's and the clipboard's.

## Still to do

- Record 0's remaining fields (the zoom position, the page size, which
  page is shown) by changing one thing in a copy of a document and
  comparing.
- The region bytes +$08 and +$0F-+$11 (where a region's text starts in
  its file?).
- The graphics object list (records 19-34) and the master pages.
