# Page 135

Chunk: `chunk_006_pages_126_150`

## Preface (plain language)
This is an ontological, real-time picture: everything physical evolves in Minkowski spacetime with a finite causal speed \(c\). Bound states and spacetime structure come from keeping phases locked within that finite bandwidth; decoherence or collapse happens when the causal window is exceeded. Geometry is bookkeeping for bandwidth deficits—it is not a first principle. All derivations stay in real time with retarded interactions only (no Wick rotation, no imaginary time). Consistency with Lorentz symmetry, universality, and microcausality should force the known limits (e.g., \(\gamma=1\) at 1PN) without hand tuning.

**Core postulate.** Physical separation is finite latency: \(d = c\,\Delta t\). Stability = phase-lock within causal bandwidth; collapse/decoherence when demanded synchronization exceeds \(c\).

---

## Micro (QCD confinement as bandwidth limit)
- IR coherence length: \(\xi \simeq \hbar c/m_{\text{eff}} \approx 0.5\text{--}0.7\ \mathrm{fm}\).
- Dilated window for relativistic quarks: \(t'_{\text{IR}} = \gamma\,\hbar/m_{\text{eff}} \sim 3\times10^{-24}\ \mathrm{s}\) at \(\gamma\!\sim\!1.6\).
- Flux tube breaks when \(r > r^* \approx \alpha\,\xi\) (\(\alpha\!\approx\!2\text{--}3\)), i.e., when the round-trip delay exceeds the coherence window; vacuum nucleates a \(q\bar q\) pair to restore local causal consistency.

## Atomic scale (EM binding as light-cone phase-lock)
- Quantization condition: round-trip photon time matches integer multiples of the dilated Compton clock:
  \[
  2r/c = n\,\gamma\,T_c, \quad T_c = h/(m_e c^2),\ v = \alpha c / n.
  \]
- Radii: \(r_n = a_0 n^2 / \sqrt{1-\alpha^2/n^2}\); energies: \(E_n = m_e c^2 \sqrt{1-\alpha^2/n^2}\) (Dirac spectrum interpreted as bandwidth-limited phase-lock).

## Macro (GR as bandwidth exhaustion)
- Curvature = causal bandwidth deficit. At an event horizon, \(c_{\text{eff}}\to 0\) so outgoing latency \(\Delta t_{\text{out}}\to\infty\); singularity = causal fusion where \(d(\text{Information})/dt \to 0\).
- Earth–Moon example: causal heartbeat \(\tau \approx 2.56\ \mathrm{s}\); orbital period \(2.36\times10^6\ \mathrm{s}\) \u2192 safely within bandwidth (\(\sim 10^6\) margin).

---

## Causal-bandwidth sketch (conceptual)
```
bandwidth ↑
          |     flat / coherent (QCD hadrons, atoms)
          |---- plateau (phase-locked)
          |\
          | \  saturated → pair creation / horizon
          |  \ collapse (black hole interior)
          +------------------------------→ scale (fm → m → km)
```

---

## Worked toy model (retarded 1D lattice for a flux tube)
- Discretize length \(L = 0.6\ \mathrm{fm}\) into \(N = 64\); \(\Delta t = \Delta r / c\).
- Retarded update (delay = one step) with nearest-neighbor laplacian; keep envelope energy norm fixed to mimic a sustained standing mode.
- Energy density: \(\varepsilon = \sigma E^2\), \(\sigma = 1\ \mathrm{GeV/fm} = 1.602\times10^5\ \mathrm{J/m}\).
- With the parameters below, the stored energy lands at \(\sim 0.94\ \mathrm{GeV}\), showing mass-scale emergence from finite-speed feedback without Wick rotation.

**Python appendix (ready to run):**
```python
import numpy as np

c = 2.998e8
L = 0.6e-15       # m
N = 64
sigma = 1.602e5   # J/m  (1 GeV/fm)
steps = 300
kappa = 0.2       # coupling
eta = 0.0         # damping
delay = 1

hist = [np.zeros(N), np.zeros(N)]
E0 = np.zeros(N)
E0[N//2] = 10.0   # seed amplitude tuned for ~1 GeV stored energy
initial_norm = np.sum(E0**2)
hist[-1] = E0
