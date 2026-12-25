# Known Limitations — PASS 12

- GUI operation is verified only for four retained packages under Xvfb Linux displays.
- Retained screenshots are evidence of rendered pixels, not proof of subjective quality on GNOME or other desktops.
- No formal accessibility audit or broad customer usability study has been run.
- CairoSVG still requires an authorized dependency-ready host environment; dependencies are not installed or bundled.
- Behavioral support remains exact target/version/tree restricted and disabled by default at discovery time.
- The internal long-runner proves cancellation mechanics but is not an external customer target.
- No hostile-target sandbox exists.
- Windows and macOS remain unsupported.
- Commercial release remains **BLOCKED**.
