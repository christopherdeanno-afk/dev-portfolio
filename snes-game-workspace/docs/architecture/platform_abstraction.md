# Platform Abstraction

Expose only the OS/hardware services the game needs without leaking SDL/OS types into gameplay.

## Capabilities
Window/display lifecycle, platform event pump, monotonic clock/sleep, input devices, audio device, graphics context/surface, filesystem/user-data locations, threading/process primitives where needed, optional clipboard/open/reveal, network provider boundary, and platform capability queries.

The scaffold reserves Windows, Linux, macOS, Steam Deck, headless and mock backends. Headless/mock are first-class.

SDL3 may implement several capabilities, but project-owned interfaces remain the boundary. SDL events are translated to project semantic structures before gameplay sees them.

Device loss, controller hotplug, focus/suspend and window recreation are explicit events and must not corrupt world/save state.
