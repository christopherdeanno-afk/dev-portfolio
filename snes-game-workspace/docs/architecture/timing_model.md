# Timing Model

## Authoritative clock
Gameplay simulation runs at **60 fixed ticks per second**. The authoritative gameplay time coordinate is an integer `SimulationTick`.

Simulation receives tick/fixed-delta semantics, not arbitrary wall-clock floating-point elapsed time.

## Clock domains
Keep separate:
- monotonic host clock: pacing/accumulator only;
- simulation tick: gameplay truth;
- presentation time: visual interpolation/cosmetics only;
- audio device clock: playback scheduling only;
- remote/server time: commerce/event timestamps only;
- calendar time: seasonal/event eligibility, never deterministic combat/world generation.

## Interactive loop
1. poll platform/input;
2. accumulate monotonic elapsed time;
3. buffer semantic input edges for tick consumption;
4. execute zero or more fixed ticks;
5. normal catch-up maximum: **5 ticks per rendered frame**;
6. if backlog exceeds the cap, record an overrun and drop excess wall-time debt instead of entering an unbounded spiral;
7. render completed state with presentation-only interpolation.

## Headless
Headless runs exact requested tick counts unpaced. `--ticks 600` means exactly 600 logical ticks regardless of CPU speed.

## Phase 1 implementation record
The first native runtime pass implements this rule for the bounded tick-only state
model. The headless executable's retained 600-tick schema-v1 state hash is
`aa64b1952c2d52cd3d4ed9a6719e68ea3a5f29add847f69847ffbf70ce8378ca`.
Interactive accumulation, catch-up, interpolation, and suspend handling remain
deferred until the graphical loop is implemented.

## Pause/focus/suspend
Pause stops gameplay ticks unless a state explicitly says otherwise. Suspend/resume normalizes the accumulator so hours of real time do not become simulation backlog.

## Determinism
Wall-clock timestamps, OS scheduling jitter, render rate and audio buffer timing cannot feed gameplay/generation decisions.
