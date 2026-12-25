# Page 130

Chunk: `chunk_006_pages_126_150`

#### 1. FOUNDATIONAL AXIOM
All physical distances correspond to **finite causal latency**:
\[
d = c\,\Delta t
\]
Bound states exist only when information exchange between components fits within the causal bandwidth of the field.  
For an atom, the electron and nucleus exchange photons with a finite light-travel delay \(r/c\).

---

#### 2. CAUSAL PHASE-LOCK CONDITION
Stability requires that one full cycle of the electron’s proper-time oscillation (the Compton clock) matches an integer number \(n\) of round-trip photon exchanges:
\[
2r/c = n\,T'
\]
where \(T'\) is the dilated Compton period:
\[
T' = \gamma T_c = \frac{h}{m_e c^2}\frac{1}{\sqrt{1-v^2/c^2}}
\]
and \(\gamma\) is the Lorentz factor of the orbital electron.

---

#### 3. SOLVE FOR ALLOWED RADII
\[
r_n = \frac{n}{2}\gamma \frac{h}{m_e c}
\]
The orbital velocity \(v\) is related to the electromagnetic coupling constant by
\[
v = \frac{\alpha c}{n},
\qquad
\gamma = \frac{1}{\sqrt{1 - \alpha^2/n^2}}
\]
so the causal radius becomes
\[
\boxed{
r_n = a_0 n^2\!\left(1 - \frac{\alpha^2}{n^2}\right)^{-1/2}
}
\]
where the fundamental causal radius (Bohr radius) is
\[
a_0 = \frac{h}{2m_e \alpha c} \approx 0.529\times10^{-10}\ \text{m}.
\]

---

#### 4. ENERGY FROM THE SAME GEOMETRY
Each stable orbit satisfies the energy–delay balance
\[
2r/c = n\gamma T_c \Rightarrow E_n = \frac{m_e c^2}{\gamma}
\]
yielding
\[
\boxed{
E_n = m_e c^2 \sqrt{1 - \frac{\alpha^2}{n^2}}
}
\]
Expanding for small \(\alpha\):
\[
E_n \approx m_e c^2
           - \frac{1}{2} m_e c^2 \frac{\alpha^2}{n^2}
           - \frac{1}{8} m_e c^2 \frac{\alpha^4}{n^4}
           + \cdots
\]
which matches the **Dirac fine-structure** result for hydrogen.

---

#### 5. INTERPRETATION IN CAUSAL-COHERENCE TERMS
- The orbital radius \(r_n\) marks the point where the **light-cone round-trip delay** equals an integer multiple of the electron’s proper-time phase cycle.
- The fine-structure constant \(\alpha\) encodes the ratio between electromagnetic coupling and causal bandwidth.
- Relativistic contraction (via \(\gamma\)) tightens the causal window, producing the fine-structure splitting.
- Larger \(r\) ⇒ delay exceeds bandwidth ⇒ decoherence / ionization.
- Smaller \(r\) ⇒ over-synchronization ⇒ instability / collapse.

---

#### 6. SUMMARY
All orbital quantization and fine-structure emerge from a single principle:
\[
\boxed{
\text{Causal Coherence Condition: } 2r/c = n\,T'(\gamma)
}
\]
This expresses the balance between the electron’s **internal clock** and the **light-cone communication delay** with the nucleus.  
Quantization is the natural consequence of phase-locking across finite causal latency — not an arbitrary postulate.  
This construction remains entirely in **Minkowski space**, preserving the ontological reality of time and causality without Wick rotation.

# SCHRÖDINGER DYNAMICS AS CAUSAL CONNECTIVITY EVOLUTION
## (Derived in Minkowski space from the Law of Causal Coherence; no Wick rotation)

### 0) FIRST PRINCIPLES

**P1 (Causality / latency):** Physical separation is finite update latency,
\[
d = c\,\Delta t,
\]
and all interactions propagate within the light cone (retarded influence only).
