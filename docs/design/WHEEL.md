# The mouse wheel (#69)

For Beta 6 when the user's test on the U64 is good, else Beta 7 (the user,
2026-12-26): GeoUltra's own lists (the desktop, Settings, the file boxes, also
when an old program opens them). gush keeps no lines that have left the
screen, so there is nothing to scroll back to yet. It can be switched off. Other
programs come after 1.0, one by one.

## The signal

A MicroMys, a MouSTer and the Ultimate 64's "Mouse + Wheel" mode (firmware
3.15a) send the same: a click pulls a line of control port 1 low for about
50 ms, bit 2 for up, bit 3 for down. The 1351's position and buttons stay as
they are. The keyboard scan skips a pass while a line of port 1 is low, so a
click types nothing.

## The way of a click

1. The mouse driver (`src/input/mouse1351.s`, `Right`) sees the line go low
   and sets the same bit, 2 or 3, of `guMouse2` (`$C0E6`).
2. MainLoop calls `WheelCheck` (filebox.s, in IOCODE; it goes on to
   `TaskCheck`): with a bit set, module 162 `OvWheel`.
3. `OvWheel` clears the bits. With a file list on the screen (`otherPressVec`
   is `GfPress`) that has arrows, module 161 makes the arrows' move, a row up
   or down.
4. Else a screen of GeoUltra's that wants the clicks gets them as a key,
   `KEY_WHEEL_UP` or `KEY_WHEEL_DOWN` ($FE, $FF): it has the two letters
   `WHEEL_MARK` right before its `keyVector` routine. So a dialog box, a name
   being typed and an old program (each with another routine there) get
   nothing, and there is no flag to clear. Nor does it count with a menu open.
5. The desktop (`Key`, `ListKey`) moves the rows by one and leaves the cursor.

6. Settings (`Wheel`) hands it to the pages with a list that scrolls, Serials
   and Drives, as a press; they and the scroll bar tell it by `keyData`
   (`WheelKeyed`, sbar.s).

Settings > Look > Pointer > Wheel, `wheel=off` in `[system]`: bit 4 of
`guMouse2` (`WHEEL_OFF`), set at the start (module 157) and by the page at once;
module 162 then drops the clicks.

There is no queue: clicks that come while a row is drawn count as one, so a
slow machine does not go on scrolling after the wheel has stopped.

## State (branch `wheel`)

- Done: the driver, the file boxes, the desktop's list, Settings, the switch.
  Tests: `tests/drives/filebox.py`, `tests/desktop/d68.py`,
  `tests/settings/wheel.py` (the lines of port 1 set by the emulator).
- To do: the desktop's icon view, two panes and 80 columns looked at; a real
  MouSTer and the Ultimate's mode; the manual; gush, once it keeps older lines.
