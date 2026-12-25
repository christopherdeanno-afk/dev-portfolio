# Page 134

Chunk: `chunk_006_pages_126_150`

- **\(\frac{\boldsymbol{\pi}^2}{2m}+q\phi\) (Schrödinger core):** phase evolution of the slow envelope across finite latency channels; \(\mathbf{A},\phi\) shift the **local phase-advance rate** (gauge-covariant “update rate”).
- **\(-\frac{q\hbar}{2m}\,\boldsymbol{\sigma}\!\cdot\!\mathbf{B}\) (Zeeman):** **spin** = internal SU(2) phase; a background \(\mathbf{B}\) locks that phase at the **Larmor rate**. The energy shift is the locked update-rate difference.
- **\(-\frac{\boldsymbol{\pi}^4}{8 m^3 c^2}\)** (kinetic relativistic correction): finite-bandwidth envelope effect from keeping higher-order time derivatives; matches the \(p^4\) term from causal dispersion \(E^2=m^2c^4+p^2c^2\).
- **\(-\frac{q\hbar}{4 m^2 c^2}\,\boldsymbol{\sigma}\!\cdot\!(\mathbf{E}\times\boldsymbol{\pi})\)** (spin–orbit): latency **shear** from moving through an electric-field gradient; Thomas precession factor \(1/2\) emerges from real-time phase keeping (no Wick rotation needed).
- **\(+\frac{q\hbar}{8 m^2 c^2}\,\nabla\!\cdot\!\mathbf{E}\)** (Darwin): light-cone **smearing** of the charge density at the Compton scale (zitterbewegung average) → effective contact term.

All arise as **phase-locking corrections** when a spinful carrier at \(\omega_c\) maintains coherence across finite light-cone latency with external fields.

---

## 4) CONTINUITY AND SPIN CURRENT (CAUSAL CONNECTIVITY CONSERVATION)

Define density and (gauge-covariant) current for the two-spinor \(\Psi\):
\[
\rho = \Psi^\dagger \Psi,\qquad
\mathbf{j} = \frac{1}{2m}\Big[\Psi^\dagger\,\boldsymbol{\pi}\,\Psi + (\boldsymbol{\pi}\Psi)^\dagger\Psi\Big]
+ \frac{\hbar}{2m}\,\nabla\times\big(\Psi^\dagger \boldsymbol{\sigma}\Psi\big).
\]
Then
\[
\boxed{\ \partial_t \rho + \nabla\!\cdot\!\mathbf{j} = 0\ }
\]
showing **causal coherence density** is locally conserved; the second term is the familiar **spin current** from internal SU(2) phase flow.

---

## 5) WHERE THIS FITS THE EARLIER (SCALAR) RESULT

- Starting from **Dirac** rather than Klein–Gordon embeds spin from the outset and, after causal envelope reduction, reproduces the **Pauli equation** plus the finite-bandwidth corrections that match the \(p^4\), spin–orbit (Thomas-corrected), and Darwin terms.
- In the limit of vanishing fields and \(c\!\to\!\infty\) (ultra-slow envelope), we recover the gauge-covariant Schrödinger equation derived previously from the scalar causal law.

---

## 6) FINAL, READY-TO-USE FORM (MINKOWSKI, GAUGE-COVARIANT; ORDER \(1/c^2\))

Let \(\boldsymbol{\pi}=-i\hbar\nabla - q\mathbf{A}\), \(\mathbf{E}=-\nabla\phi-\partial_t\mathbf{A}\), \(\mathbf{B}=\nabla\times\mathbf{A}\). The causal spinor envelope \(\Psi(x,t)\) obeys:

\[
\boxed{
\begin{aligned}
i\hbar\,\partial_t \Psi \;=\;
&\ \Bigg[
\frac{\boldsymbol{\pi}^2}{2m} + q\phi
- \frac{q\hbar}{2m}\,\boldsymbol{\sigma}\!\cdot\!\mathbf{B}
- \frac{\boldsymbol{\pi}^4}{8 m^3 c^2}
\\
&\qquad
- \frac{q\hbar}{4 m^2 c^2}\,\boldsymbol{\sigma}\!\cdot\!\big(\mathbf{E}\times\boldsymbol{\pi}\big)
+ \frac{q\hbar}{8 m^2 c^2}\,(\nabla\!\cdot\!\mathbf{E})
\Bigg]\Psi,
\end{aligned}
}
\]
with the conserved density/current above. This is the **Pauli equation with relativistic corrections**, obtained **in real time** as the natural evolution of a system’s **causal connectivity density** for a spin-1/2 carrier.

---

## 7) EXPERIMENTAL NUDGE (OPTIONAL, SAME FRAMEWORK)

The bandwidth terms \(\mathcal{O}(c^{-2})\) predict tiny, but standard, shifts:
- **Fine structure:** spin–orbit + \(p^4\) reproduce spectroscopic splittings.
- **Darwin term:** \(S\)-state contact shift.
- **Nonstationary tests:** ultrafast spinor wave-packets (time-domain interferometry) could, in principle, isolate the \(p^4\) dispersion correction as a **causal-bandwidth** effect—same magnitude as in conventional FW analysis, now with a clean **light-cone** interpretation.

**All steps remained Minkowskian; no Wick rotation was used or needed.**

===== CONSOLIDATED NOTE =====
# Law of Causal Coherence (Consolidated)
