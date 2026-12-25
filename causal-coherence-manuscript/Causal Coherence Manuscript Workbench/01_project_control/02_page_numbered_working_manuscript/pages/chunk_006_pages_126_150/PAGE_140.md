# Page 140

Chunk: `chunk_006_pages_126_150`

======================================================
2) COLD-ATOM INTERFEROMETRY (BLOCH/LMT): k⁴·T PHASE LAW
======================================================
From (0.5), phase accumulated over interrogation time T:
  φ(k,T) = ω(k) T = [ (ħ k^2)/(2m) − (ħ^3 k^4)/(8 m^3 c^2) (1+δ_λ) + … ] T.     (2.1)
Subtract the known SR (δ_λ=0) piece; the residual bandwidth phase shift is
  Δφ_band(k,T) = − [ (ħ^3 k^4)/(8 m^3 c^2) ] δ_λ · T.                           (2.2)
Differential interferometry between momentum states k₁,k₂ gives
  Δφ_diff = − [ (ħ^3)/(8 m^3 c^2) ] δ_λ · (k_1^4 − k_2^4) · T.                  (2.3)
Hence the bound extraction
  |δ_λ| ≤ (8 m^3 c^2 / ħ^3) · |Δφ_res| / (|k_1^4 − k_2^4| T).                   (2.4)

===========================================
3) PAULI / FOLDY–WOUTHUYSEN (SPECTROSCOPY)
===========================================
The real-time (no Euclidization) low-energy Dirac reduction gives, schematically,
  H_FW = mc^2 + p^2/(2m) − p^4/(8 m^3 c^2) + V
         − (1/8m^2 c^2)[p^2, V]_+ + (ħ/(4m^2 c^2)) σ·(∇V×p) + (ħ^2/(8m^2 c^2)) ∇^2V + … .  (3.1)

The causal kernel renormalizes only the kinematics (through the same origin as in (0.5)):
  p^4 → (1 + δ_λ) p^4,  while minimal coupling and gauge structure remain intact. Thus
  H_FW^(band) = mc^2 + p^2/(2m) − (1+δ_λ) p^4/(8 m^3 c^2) + V + [unchanged SO/Darwin/…].   (3.2)

Hydrogenic fine structure depends on ⟨p^4⟩_{nℓj}. For Zα≪1,
  ⟨p^2⟩_n = m^2 c^2 (Zα)^2 / n^2, 
  ⟨p^4⟩_{nℓ} = m^4 c^4 (Zα)^4 / n^4 · 𝒞_{nℓ} ,                                    (3.3)
with an ℓ-dependent coefficient 𝒞_{nℓ} (exact forms are standard; S-states need Darwin care). The fractional shift of a fine-structure interval ΔE_fs is, at leading order,
  (ΔE_fs)_(band) / (ΔE_fs)_(SM) ≈ 1 + δ_λ.                                       (3.4)
Therefore a global fit to precision splittings (after subtracting known QED logs, recoil, etc.) yields the direct bound |δ_λ| ≲ ε_spec.

=====================================================
4) UNIVERSAL GR SECTOR FROM THE SAME ONTOLOGICAL AXIOMS
=====================================================
Assumptions (all ontological, already used): (A) retarded support only; (B) Lorentz covariance; (C) microcausality; (D) *universal* coupling—the same vacuum latency applies to all forms of energy (clocks, rods, light).

Consistency (real-time, in-in): A causal, long-range, universal response to T^{μν} that is ghost-free at k^2≈0 forces an emergent **massless spin-2** field h_{μν} with linear gauge symmetry (Fierz–Pauli in the IR). The linearized, retarded field equation is
  □ h_{μν} = −16π G_eff ( T_{μν} − ½ η_{μν} T ),                                    (4.1)
with propagation via the retarded Green’s function only. For a static, slow source T_{00}≈ρ c^2, T_{0i}≈0, T_{ij}≪T_{00}:
  ∇^2 Φ = 4π G_eff ρ,    h_{00} = 2Φ/c^2,    h_{ij} = 2Φ/c^2 δ_{ij},               (4.2)
so the effective metric g̃_{μν} = η_{μν} + h_{μν} reads
  g̃_{00} = −c^2 (1 + 2Φ/c^2),    g̃_{ij} = (1 − 2Φ/c^2) δ_{ij}.                    (4.3)
This is exactly the 1PN metric with PPN parameter γ=1. **No tuning**: γ=1 is a consequence of massless spin-2 + universal coupling + retarded, ghost-free dynamics.

--------------------------
4.1 Light bending and delay
--------------------------
Null geodesics for (4.3) give
  Δθ = 4GM_eff/(c^2 b),    Δt_Shapiro ∝ (2GM_eff/c^3) ln( … ),                     (4.4)
i.e., full 1PN deflection and Shapiro delay with G→G_eff. This matches the “half vs. full” historical result: time-only (optical) metric would give half; here h_{ij}=2Φ/c^2 δ_{ij} supplies the other half automatically.
