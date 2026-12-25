# Page 133

Chunk: `chunk_006_pages_126_150`

# SPINFUL (DIRAC → PAULI) DYNAMICS AS CAUSAL CONNECTIVITY EVOLUTION
## (Minkowski only, light-cone first; no Wick rotation. Spin terms from finite-bandwidth, phase-locked envelopes.)

---

## 0) FIRST PRINCIPLES RE-STATED

**P1 (Causality / latency):** Physical separation is finite update latency,
\[
d = c\,\Delta t,
\]
and all influences propagate on/within the light cone (retarded support only).

**P2 (Causal coherence):** A bound state persists only if its internal phase remains **phase-locked** across that latency. For spin-1/2, the causal coherence amplitude is a two-component spinor \(\Psi(x,t)\) with \(|\Psi|^2\) the **coherence density**.

**P3 (Carrier / envelope in real time):** For a massive fermion, the internal carrier frequency is the Compton clock
\[
\omega_c = \frac{m c^2}{\hbar}.
\]
We build the nonrelativistic envelope \(\Psi\) directly from the **retarded, causal Dirac equation** in Minkowski space (no imaginary time).

---

## 1) START FROM THE RETARDED, MINIMAL-COUPLED DIRAC EQUATION

With electromagnetic potentials \(\phi,\mathbf{A}\) and charge \(q\) (for the electron \(q=-e\)):

\[
\boxed{
\left[i\hbar\,\partial_t - q\phi - c\,\boldsymbol{\alpha}\!\cdot\!\boldsymbol{\pi} - \beta\,m c^2\right]\Psi_D(x,t)=0, \quad
\boldsymbol{\pi}\equiv -i\hbar\nabla - q\mathbf{A},
}
\]
where \(\boldsymbol{\alpha}=\begin{pmatrix}0&\boldsymbol{\sigma}\\ \boldsymbol{\sigma}&0\end{pmatrix},\ \beta=\begin{pmatrix}\mathbb{1}&0\\0&-\mathbb{1}\end{pmatrix}\), and \(\Psi_D=\binom{\varphi}{\chi}\) with two-spinors \(\varphi\) (large) and \(\chi\) (small).

**Causality note:** The retarded Green’s function enforces light-cone propagation; all reductions below preserve this by staying in real time.

---

## 2) TWO-COMPONENT (PAULI) REDUCTION IN REAL TIME

Split the Dirac equation into upper/lower components:

\[
\begin{aligned}
&(i\hbar \partial_t - q\phi - m c^2)\,\varphi \;=\; c\,\boldsymbol{\sigma}\!\cdot\!\boldsymbol{\pi}\ \chi,\\[4pt]
&(i\hbar \partial_t - q\phi + m c^2)\,\chi \;=\; c\,\boldsymbol{\sigma}\!\cdot\!\boldsymbol{\pi}\ \varphi.
\end{aligned}
\]

Solve \(\chi\) algebraically as a **causal envelope** of \(\varphi\). Write
\[
\chi \;=\; \frac{c\,\boldsymbol{\sigma}\!\cdot\!\boldsymbol{\pi}}{2 m c^2 + (q\phi - i\hbar\partial_t)}\,\varphi,
\]
and expand to order \(1/c^2\) (finite-bandwidth/slow-envelope assumption: envelope varies slowly vs. \(\omega_c\)):

\[
\chi \;\approx\; \frac{\boldsymbol{\sigma}\!\cdot\!\boldsymbol{\pi}}{2 m c}\,\varphi
\;-\;\frac{(\,q\phi - i\hbar\partial_t\,)}{2 m c^2}\,\frac{\boldsymbol{\sigma}\!\cdot\!\boldsymbol{\pi}}{2 m c}\,\varphi
\;+\; \mathcal{O}(c^{-3}).
\]

Insert back into the upper equation and keep all terms through \(\mathcal{O}(c^{-2})\). Use the Pauli identity
\[
(\boldsymbol{\sigma}\!\cdot\!\mathbf{a})(\boldsymbol{\sigma}\!\cdot\!\mathbf{b})=\mathbf{a}\!\cdot\!\mathbf{b}+i\,\boldsymbol{\sigma}\!\cdot(\mathbf{a}\times\mathbf{b})
\]
and \([\,\pi_i,\pi_j\,]= -i\hbar q\,\epsilon_{ijk} B_k\) with \(\mathbf{B}=\nabla\times\mathbf{A}\), \(\mathbf{E}=-\nabla\phi-\partial_t\mathbf{A}\).

After careful bookkeeping (keeping gauge-covariant operator order), the **effective two-component equation** for \(\varphi\) is:

\[
i\hbar\,\partial_t\,\varphi \;=\; \Big(mc^2 + q\phi\Big)\,\varphi
+ \frac{\boldsymbol{\pi}^2}{2m}\,\varphi
- \frac{\boldsymbol{\pi}^4}{8 m^3 c^2}\,\varphi
- \frac{q\hbar}{2m}\,\boldsymbol{\sigma}\!\cdot\!\mathbf{B}\ \varphi
- \frac{q\hbar}{4 m^2 c^2}\,\boldsymbol{\sigma}\!\cdot\!\big(\mathbf{E}\times\boldsymbol{\pi}\big)\,\varphi
+ \frac{q\hbar}{8 m^2 c^2}\,(\nabla\!\cdot\!\mathbf{E})\,\varphi.
\]

Drop the constant rest energy \(mc^2\) by moving to the carrier-stripped envelope \(\Psi \equiv e^{+i \omega_c t}\,\varphi\). The result is the **Pauli Hamiltonian with relativistic corrections** in Minkowski time:

\[
\boxed{
\begin{aligned}
i\hbar\,\partial_t \Psi \;=\;
&\; \Bigg[
\underbrace{\frac{\boldsymbol{\pi}^2}{2m} + q\phi}_{\text{Schrödinger (gauge-covariant)}}
\;-\; \underbrace{\frac{q\hbar}{2m}\,\boldsymbol{\sigma}\!\cdot\!\mathbf{B}}_{\text{Zeeman (spin–field phase lock)}}
\\
&\;-\; \underbrace{\frac{\boldsymbol{\pi}^4}{8 m^3 c^2}}_{\text{kinetic bandwidth correction}}
\;-\; \underbrace{\frac{q\hbar}{4 m^2 c^2}\,\boldsymbol{\sigma}\!\cdot\!\big(\mathbf{E}\times\boldsymbol{\pi}\big)}_{\text{spin–orbit (Thomas-corrected)}}
\;+\; \underbrace{\frac{q\hbar}{8 m^2 c^2}\,(\nabla\!\cdot\!\mathbf{E})}_{\text{Darwin}}
\Bigg]\Psi.
\end{aligned}
}
\]

**Notes on signs/conventions.** This form is **general in \(q\)**. For the electron (\(q=-e\)), the Zeeman term becomes \(+\mu_B\,\boldsymbol{\sigma}\!\cdot\!\mathbf{B}\) with \(\mu_B=e\hbar/2m\). The spin–orbit sign likewise follows from \(q\).

---

## 3) MEANING OF EACH TERM IN CAUSAL-COHERENCE LANGUAGE
