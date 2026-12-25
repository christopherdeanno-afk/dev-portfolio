# Input Architecture

Physical devices -> normalized controls -> semantic actions -> tick-numbered action state.

Gameplay consumes semantic actions, never raw SDL scancodes/controller IDs.

## Tick behavior
- device events may arrive at presentation frequency;
- held state is sampled into ticks;
- press/release edges are buffered until at least one simulation tick can consume them;
- replay records tick-numbered semantic actions, not raw OS timestamps;
- gameplay attack/combo grace buffering is a separate gameplay concern.

Keyboard/controller are baseline; mouse optional; Steam Input is an adapter. Remapping, deadzones, hold/toggle alternatives, rumble disable and accessibility assists live at this semantic layer.
