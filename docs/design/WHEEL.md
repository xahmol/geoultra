# The mouse wheel (#69)

For Beta 7: GeoUltra's own lists (the desktop, Settings, the file boxes, also
when an old program opens them, and gush). It can be switched off. Other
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

There is no queue: clicks that come while a row is drawn count as one, so a
slow machine does not go on scrolling after the wheel has stopped.

## State (branch `wheel`)

- Done: the driver, the file boxes, the desktop's list. Tests:
  `tests/drives/filebox.py`, `tests/desktop/d68.py` (the lines of port 1 set
  by the emulator).
- To do: the desktop's icon view and two panes looked at; Settings' lists;
  gush; the switch in Settings
  (`[system]`); GeoUltra128 in 80 columns; a real MouSTer and the Ultimate's
  mode; the manual.
