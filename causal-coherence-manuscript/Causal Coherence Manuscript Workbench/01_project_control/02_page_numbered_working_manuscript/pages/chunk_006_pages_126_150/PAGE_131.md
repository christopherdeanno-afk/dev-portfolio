# Page 131

Chunk: `chunk_006_pages_126_150`

**P2 (Causal coherence):** A bound system persists only if its internal phase can **phase-lock** across that latency. Let \(\Psi(x,t)\) denote the complex **causal connectivity amplitude** whose modulus \(|\Psi|^2\) is the **causal coherence density** (the probability density in the low-energy limit). Its phase advances at the system’s *internal clock* rate.

**P3 (Rest-clock / carrier):** A particle of rest mass \(m\) has the internal (Compton) frequency
\[
\omega_c \equiv \frac{m c^2}{\hbar}.
\]
A fully causal scalar field respecting finite-speed propagation obeys the *retarded* relativistic wave law (Klein–Gordon with retarded Green’s function)
\[
\boxed{\;\Big(\frac{1}{c^2}\partial_t^2 - \nabla^2 + \frac{m^2 c^2}{\hbar^2}\Big)\,\Phi(x,t)=0\quad \text{(retarded)}\;}
\]
which enforces light-cone support (no superluminal update).

---

### 1) SLOWLY-VARYING ENVELOPE: FROM CAUSAL \(\Phi\) TO CONNECTIVITY \(\Psi\)

Write the physical field as a *carrier* at \(\omega_c\) times a slowly varying envelope:
\[
\Phi(x,t) = e^{-i\omega_c t}\,\Psi(x,t),\qquad \omega_c = \frac{m c^2}{\hbar}.
\]
Compute time derivatives:
\[
\partial_t \Phi = e^{-i\omega_c t}(\partial_t\Psi - i\omega_c \Psi),\quad
\partial_t^2 \Phi = e^{-i\omega_c t}(\partial_t^2\Psi - 2i\omega_c \partial_t\Psi - \omega_c^2 \Psi).
\]
Insert into the causal wave law:
\[
\frac{1}{c^2}\big(\partial_t^2\Psi - 2i\omega_c \partial_t\Psi - \omega_c^2\Psi\big) - \nabla^2 \Psi + \frac{m^2 c^2}{\hbar^2}\Psi = 0.
\]
Using \(\omega_c = mc^2/\hbar\) cancels the \(-\omega_c^2/c^2 + m^2 c^2/\hbar^2\) terms, yielding
\[
\boxed{\;\frac{1}{c^2}\partial_t^2\Psi - \frac{2i\omega_c}{c^2}\partial_t\Psi - \nabla^2\Psi = 0.\;}
\]

**Finite-bandwidth (low-velocity) regime:** If the envelope varies slowly on the Compton timescale,
\[
\big\|\partial_t^2 \Psi\big\| \ll \omega_c \big\|\partial_t \Psi\big\|,
\]
drop \(\partial_t^2\Psi/c^2\) (the classic rotating-wave / SVEA approximation in real time). The equation reduces to
\[
-\frac{2i\omega_c}{c^2}\partial_t\Psi - \nabla^2\Psi = 0.
\]
Multiply by \(-\frac{\hbar^2}{2m}\) and use \(\omega_c=mc^2/\hbar\):
\[
\boxed{\;i\hbar\,\partial_t\Psi = -\,\frac{\hbar^2}{2m}\,\nabla^2\Psi\;} \qquad\text{(free Schrödinger equation).}
\]
Thus, **Schrödinger dynamics** emerges as the **low-bandwidth envelope** of a **causal, retarded** Minkowski wave law with carrier \(\omega_c\).

---

### 2) CONTINUITY (CAUSAL CONNECTIVITY CONSERVATION)

Define density and current
\[
\rho \equiv |\Psi|^2,\qquad \mathbf{j}\equiv \frac{\hbar}{m}\,\mathrm{Im}\big(\Psi^* \nabla \Psi\big).
\]
From \(i\hbar\partial_t\Psi = -(\hbar^2/2m)\nabla^2\Psi\) and its conjugate, obtain
\[
\boxed{\;\partial_t \rho + \nabla\!\cdot\!\mathbf{j}=0\;}
\]
which states: **causal coherence density is locally conserved** under Schrödinger evolution—precisely the probability continuity law.

---

### 3) EXTERNAL FIELDS AS PHASE-LOCKED LATENCY MODULATORS

**Scalar potential \(V(x,t)\) (e.g., gravitational \(V=m\Phi_N\) or electrostatic \(q\phi\)):**  
A slowly varying latency field modifies the envelope phase advance rate by \(+\frac{1}{\hbar}V\), i.e., \(\partial_t \to \partial_t + \frac{i}{\hbar}V\). This is the causal statement that the local update *phase* is shifted by potential energy per quantum \(\hbar\).

**Electromagnetic gauge (vector) potential \(\mathbf{A}\), scalar \(\phi\):**  
Maintaining **phase-lock under path-dependent delays** requires local phase covariance, inducing the minimal-coupling replacement
\[
\partial_t \;\to\; \partial_t + \frac{i q}{\hbar}\,\phi,\qquad
\nabla \;\to\; \nabla - \frac{i q}{\hbar}\,\mathbf{A}.
\]
Hence the causal envelope law becomes
\[
\boxed{\;i\hbar\,\partial_t\Psi \;=\; \frac{1}{2m}\big(-i\hbar\nabla - q\mathbf{A}\big)^2 \Psi \;+\; q\phi\,\Psi\;}
\]
which is the **gauge-covariant Schrödinger equation**—now explicitly interpreted as **phase-coherent evolution across finite-latency channels**.

---

### 4) FINITE-BANDWIDTH CORRECTION (TESTABLE SMALL TERM)
