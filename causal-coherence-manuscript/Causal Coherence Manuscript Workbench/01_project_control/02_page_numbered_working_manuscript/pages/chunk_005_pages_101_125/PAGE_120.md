# Page 120

Chunk: `chunk_005_pages_101_125`

### C. Travel distance before decay (survival to sea level)
Phase-lock implies the muon’s internal “decay phase” advances by \(d\phi=d\tau/\tau_\mu^0\); the external path length is \(dx=v\,dt=v\,\gamma\,d\tau\). The mean displacement is
\[
\langle x\rangle = v\,\tau_\mu^{\rm lab}= \beta c\,\gamma\,\tau_\mu^0.
\]
For \(\gamma\!\sim\!10\) and \(\beta\!\approx\!1\), \(\langle x\rangle\!\sim\!6.6\ \mathrm{km}\)–\(20\ \mathrm{km}\), matching survival through the atmosphere.
**Conclusion:** Time dilation emerges as a direct consequence of reading a proper-time oscillator through light-cone latency; no Euclidean tricks are needed.

---

## 2) ZEEMAN EFFECT AS A CAUSAL-BANDWIDTH PERTURBATION

### A. Causal picture of a uniform \( \mathbf{B} \) field
A static magnetic field corresponds to a stationary **electromagnetic vector potential** \(\mathbf{A}\), which modifies the electron’s phase advance per unit lab time by altering the **retarded** coupling of the electron’s current to the field. In minimal coupling, \( \mathbf{p}\to\mathbf{p}-q\mathbf{A} \). In the causal-coherence view, this is a change in the rate at which the bound state can exchange phase information with the field: an **effective update rate shift**.

### B. Larmor precession as bandwidth offset
For a bound electron with magnetic moment \(\boldsymbol{\mu} = -g\,\mu_B\,\mathbf{S}/\hbar\), the **precession frequency** arises as the phase-lock rate between the spin’s internal clock and the EM field’s causal channel:
\[
\omega_L = \frac{g\,\mu_B B}{\hbar} \approx \frac{eB}{m_e}\cdot\frac{1}{2}\times g,\quad (g\approx 2 \Rightarrow \omega_L\approx \tfrac{eB}{m_e}).
\]
This is the unique frequency at which the spin can remain coherently locked to the local EM bandwidth in the presence of \(B\).

### C. Energy shifts (normal Zeeman)
The energy of a phase-locked state is \(E = \hbar\,(\text{phase advance rate})\). A magnetic field changes that rate by \(\Delta\dot{\phi} = m_j \omega_L\) for magnetic quantum number \(m_j\), giving
\[
\boxed{\ \Delta E_{m_j} = m_j\,\hbar\,\omega_L \ =\ m_j\,g\,\mu_B B\ }.
\]
This reproduces the **normal Zeeman splitting** without invoking a Euclidean Hamiltonian; it is simply the quantized shift in the field-locked causal update rate of the electron’s bound state. (Anomalous/LS terms arise when orbital and spin phase-locks both contribute; the same bandwidth logic with total \( \mathbf{J} \) yields the standard pattern.)

---

## 3) GRAVITATIONAL REDSHIFT AS LATENCY STRETCH

### A. Proper-time slowdown as bandwidth deficit
In a static, spherically symmetric field (Schwarzschild exterior), local proper time relates to asymptotic coordinate time by
\[
d\tau = dt\,\sqrt{1-\frac{2GM}{rc^2}}.
\]
Interpretation: the **local causal bandwidth** is reduced by the factor \( \sqrt{1-2GM/(rc^2)} \). Any clock’s tick (including a photon’s phase) advances more slowly relative to far-away observers.

### B. Frequency shift of light climbing out
If a photon is emitted at radius \(r_e\) with locally measured frequency \(\nu_e\), a distant observer measures
\[
\nu_\infty = \nu_e\,\sqrt{1-\frac{2GM}{r_e c^2}}.
\]
Equivalently,
\[
\boxed{\ \frac{\nu_\infty}{\nu_e} = \sqrt{1-\frac{2GM}{r_e c^2}}\ }.
\]
In bandwidth terms: as the photon traverses regions of **increasing available bandwidth** (moving outward), its **coordinate-time period** expands to keep phase conserved along null cones, yielding the standard gravitational redshift.

### C. Weak-field limit
For \( \Phi(r)=-GM/r \) with \( |\Phi|/c^2\ll 1 \),
\[
\frac{\Delta \nu}{\nu}\approx \frac{\Phi(r_\infty)-\Phi(r_e)}{c^2}\approx -\frac{GM}{r_e c^2}.
\]
Exactly the measured Pound–Rebka/clock redshift—now phrased as **causal latency stretch**.

---
