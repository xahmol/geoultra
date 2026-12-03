; pdfscript.inc: what GU PDF (src/printer/pdf.s) and its scripts
; (pdfdata.s, the file "pdfdata" on drive E) share: the scripts' codes
; and the numbers they write. A script is PDF text with codes: a byte of
; 10 or from 32 on is text, a code (C_*) takes one argument byte, 0 ends
; it. Own code, 2026-11-16.

; vals: the numbers the scripts write, 4 bytes each (V_*)
V_PAGES         = 0             ; the document's pages written
V_PREV          = 4             ; the last xref's offset (/Prev)
V_XREF          = 8             ; this one's
V_CAT           = 12            ; the objects' offsets
V_TREE          = 16
V_IMG           = 20
V_CONT          = 24
V_PAGE          = 28
V_COL           = 32            ; the ink image's (since 2026-12-02)
V_PAP           = 36            ; the paper image's
VALS            = 40

C_OBJ   = 1                     ; "n 0 obj\n", n the page's object (arg)
C_REF   = 2                     ; "n 0 R ", n the page's object (arg)
C_ONUM  = 3                     ; n, the page's object (arg)
C_AT    = 4                     ; vals + arg = pos (an object's offset)
C_ENTRY = 5                     ; an xref line for vals + arg
C_NUM   = 6                     ; vals + arg in decimal
C_KIDS  = 7                     ; the pages' "n 0 R " (arg unused)
C_SUB   = 8                     ; the data file's text arg (W_*), the next for an update

; The data file's table of words: its scripts and texts (pdfdata.s)
W_FIRST = 0
W_IMAGE = 1
W_STOP  = 2                     ; the mask ended, the paper image begun
W_STOP2 = 3                     ; the paper ended, the ink image begun
W_STOP3 = 4                     ; the ink ended, the rest of the page
W_OBJ   = 5                     ; " 0 obj\n"
W_REF   = 6                     ; " 0 R "
W_INUSE = 7                     ; " 00000 n \n"
W_XREF1 = 8                     ; the xref's first part: the first page's,
W_XREFN = 9                     ; an update's
W_NONE  = 10                    ; the trailer's end: nothing, an update's
W_PREV  = 11                    ; /Prev
W_FOLDER = 12                   ; "print" (the file's folder, its name's default)
W_STAMP = 13                    ; "-20"
W_EXT   = 14                    ; ".pdf"
W_N     = 15
C_PAGE  = 9                     ; the page counted (arg unused)
