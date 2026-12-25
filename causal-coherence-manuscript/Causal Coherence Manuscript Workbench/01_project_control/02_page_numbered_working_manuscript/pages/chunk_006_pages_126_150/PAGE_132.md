# Page 132

Chunk: `chunk_006_pages_126_150`

If the neglected \(\partial_t^2\Psi\) term is retained, the exact envelope equation reads
\[
\frac{\hbar^2}{2m c^2}\,\partial_t^2\Psi \;-\; i\hbar\,\partial_t\Psi \;-\; \frac{\hbar^2}{2m}\nabla^2\Psi \;=\; 0 \quad\text{(free)}.
\]
With scalar potential \(V\) (inserted as phase-rate shift), the **causal-corrected Schrödinger** law is
\[
\boxed{\;
i\hbar\,\partial_t\Psi \;=\; -\,\frac{\hbar^2}{2m}\nabla^2\Psi \;+\; V\,\Psi
\;+\; \frac{\hbar^2}{2m c^2}\,\partial_t^2\Psi
\;}
\]
and with full EM minimal coupling,
\[
\boxed{\;
i\hbar D_t \Psi
= \frac{1}{2m}(-i\hbar\nabla - q\mathbf{A})^2 \Psi + q\phi\,\Psi
+ \frac{\hbar^2}{2m c^2} D_t^2 \Psi,\quad D_t \equiv \partial_t + \frac{i q}{\hbar}\phi.
\;}
\]
**Scaling:** For stationary states \(\Psi\!\propto\! e^{-iEt/\hbar}\), \(\partial_t^2\Psi = -E^2\Psi/\hbar^2\). The correction contributes \(-E^2/(2 m c^2)\), which reproduces the leading relativistic kinetic correction after eliminating the carrier energy (next section). Magnitude at atomic scales \((E\!\sim\!10\,\mathrm{eV},\,mc^2\!=\!511\,\mathrm{keV})\) is \(\sim 10^{-10}\)–\(10^{-9}\) of the main terms—tiny but, in principle, **measurable** in ultra-precise spectroscopy or matter-wave dispersion.

---

### 5) CONNECTION TO RELATIVISTIC DISPERSION (NONRELATIVISTIC LIMIT)

Start with the causal dispersion enforced by Minkowski propagation:
\[
E^2 = m^2 c^4 + p^2 c^2 \quad (\text{free}).
\]
Write \(E = m c^2 + \varepsilon\) with \(|\varepsilon|\ll m c^2\), expand:
\[
E^2 = m^2 c^4 + 2 m c^2 \varepsilon + \varepsilon^2 \;\approx\; m^2 c^4 + p^2 c^2.
\]
Hence
\[
\varepsilon \approx \frac{p^2}{2m} - \frac{p^4}{8 m^3 c^2} + \cdots.
\]
Promote \(E\to i\hbar\partial_t,\; \mathbf{p}\to -i\hbar\nabla\), remove the rest-carrier by \(\Psi=e^{+i mc^2 t/\hbar}\Phi\), and obtain
\[
\boxed{\;i\hbar\,\partial_t\Psi = -\,\frac{\hbar^2}{2m}\nabla^2\Psi \;-\; \frac{\hbar^4}{8 m^3 c^2}\,\nabla^4\Psi \;+\; V\,\Psi \;+\cdots\;}
\]
which is the standard **relativistic correction** (kinetic \(p^4\) term). This matches, order-by-order, the correction implicit in the retained \(\partial_t^2\Psi\) term above, confirming that the finite-bandwidth envelope derivation is consistent with the causal dispersion expansion.

---

### 6) SUMMARY OF THE CAUSAL INTERPRETATION (INSIDE MINKOWSKI)

- The **Schrödinger equation** is the **slow-envelope law** of a **retarded, causal** field with carrier \(\omega_c\).  
  - Causality (light-cone support) enters at the parent level via the Klein–Gordon causal operator;  
  - The first-order-in-time Schrödinger form is the small-bandwidth limit around \(\omega_c\).
- \(|\Psi|^2\) is the **causal coherence density**, obeying continuity \(\partial_t\rho+\nabla\!\cdot\!\mathbf{j}=0\).
- External fields act as **phase-rate modulators** of the causal channel (minimal coupling), yielding the usual \(V\) and \((\mathbf{A},\phi)\) terms without leaving Minkowski space.
- A **finite-bandwidth correction** survives as \(+\frac{\hbar^2}{2 m c^2}\partial_t^2\Psi\) (and its gauge-covariant form), predicting tiny departures from the textbook Schrödinger dynamics that are consistent with the known relativistic \(p^4\) correction.

---

### 7) FINAL EQUATION SET (READY-TO-USE; MINKOWSKI, GAUGE-COVARIANT)

**Free (leading + correction):**
\[
\boxed{\;i\hbar\,\partial_t\Psi = -\,\frac{\hbar^2}{2m}\nabla^2\Psi \;+\; \frac{\hbar^2}{2m c^2}\,\partial_t^2\Psi\;}
\]

**With scalar potential \(V(x,t)\):**
\[
\boxed{\;i\hbar\,\partial_t\Psi = \Big[-\,\frac{\hbar^2}{2m}\nabla^2 + V(x,t)\Big]\Psi \;+\; \frac{\hbar^2}{2m c^2}\,\partial_t^2\Psi\;}
\]

**Electromagnetic, gauge-covariant (preferred causal form):**
\[
\boxed{\;i\hbar\,D_t \Psi
= \frac{1}{2m}\,(-i\hbar\nabla - q\mathbf{A})^2 \Psi + q\phi\,\Psi
+ \frac{\hbar^2}{2m c^2}\,D_t^2 \Psi,\qquad D_t\equiv \partial_t + \frac{i q}{\hbar}\phi.\;}
\]

**Low-velocity limit (\(c\!\to\!\infty\) or slow envelope):** drop the \(D_t^2\) term and recover exactly
\[
\boxed{\;i\hbar\,\frac{\partial\Psi}{\partial t} = -\,\frac{\hbar^2}{2m}\,\nabla^2\Psi + V\,\Psi\;}
\]
the standard Schrödinger equation, now explicitly derived as the **natural evolution of a system’s causal connectivity density** under the Law of Causal Coherence in **Minkowski space**.
