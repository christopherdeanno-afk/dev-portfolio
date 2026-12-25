# Page 139

Chunk: `chunk_006_pages_126_150`

Euler–Lagrange (functional) equation:
  (□ + m^2) ϕ(x) + λ ∫ d^4x′ K_R(x−x′) ϕ(x′) = 0,
with K_R retarded. Fourier transform (ϕ(x) ~ ∫ e^{−ik·x} ϕ̃(k)):
  [−k^2 + m^2 + λ K̃_R(k)] ϕ̃(k) = 0,
where K̃_R(k) is causal/retarded (analytic in upper half k^0-plane) and Lorentz-symmetric (K̃_R depends only on k^2 to leading IR order).

IR (derivative) expansion for small |k^2|≪Λ_B^2:
  K̃_R(k) = a_0 + a_1 k^2/Λ_B^2 + a_2 (k^2/Λ_B^2)^2 + … .          (0.1)
We absorb a_0 by a finite field redefinition. To O(k^4) the dispersion reads
  −k^2 + m^2 + λ a_1 k^2/Λ_B^2 + λ a_2 (k^2)^2/Λ_B^4 + … = 0.       (0.2)

Write k^μ=(ω/c, k⃗), k^2 = (ω^2/c^2) − k⃗^2. Solve perturbatively in |k⃗|≪mc/ħ.

--------------------------------------------
0.2 Slowly-varying envelope (Schrödinger limit)
--------------------------------------------
Seek positive-frequency solutions near the Compton carrier:
  ϕ(x) = Re{ ψ(x) e^{−i ω_c t} },   ω_c ≡ mc^2/ħ,  with ψ slowly varying.

Insert into the exact real-time equation and discard terms with second time derivatives of ψ that oscillate at ±2ω_c (rotating wave). The standard Klein–Gordon-to-Schrödinger reduction yields
  iħ ∂_t ψ =  [ − (ħ^2 ∇^2)/(2m)  −  (ħ^4 ∇^4)/(8 m^3 c^2) · (1 + δ_λ) + … ] ψ,   (0.3)
where the quartic (relativistic) correction gets renormalized by
  1 + δ_λ  ≡  1 + C(λ, a_1, a_2, …; Λ_B),                                 (0.4)
a small, real, dimensionless function of the retarded-kernel IR moments. (The precise C follows from matching (0.2) at fixed order; all that matters operationally is that it is constant in the IR and vanishes as λ→0.)

Hence, for plane-wave ψ ∼ e^{i(k·x − ω t)}, the matter-wave dispersion is
  ω(k) =  (ħ k^2)/(2m)  −  (ħ^3 k^4)/(8 m^3 c^2) · [1 + δ_λ]  + O(k^6).         (0.5)

This single renormalization dial δ_λ drives electrons, cold atoms, neutrons, and—via the Pauli/FW map—precision spectroscopy.

=================================================
1) ELECTRONS IN VACUUM (UED/TDI): GROUP DELAY LAW
=================================================
Group velocity and its derivatives from (0.5):
  v_g(k) = ∂ω/∂k = (ħ k)/m − (ħ^3 k^3)/(2 m^3 c^2) · [1 + δ_λ] + O(k^5).        (1.1)
  ∂^2ω/∂k^2 = ħ/m − 3 (ħ^3 k^2)/(2 m^3 c^2) · [1 + δ_λ] + O(k^4).              (1.2)

For a narrowband packet centered at k_0 and path L in vacuum, the extra (bandwidth) group delay relative to δ_λ=0 is, to leading order in δ_λ:
  Δt_band ≈  [ ∂^2ω/∂k^2 |_{k_0} ] · (δ_λ) · (k_0^2) · (L / v_g^2|_{k_0}) · C_geo, (1.3)
where C_geo is an O(1) geometry/spectral factor fixed by the pulse-shaping protocol (e.g., spectral chirp sign). Explicitly isolating the δ_λ piece using (1.2),
  Δt_band ∝  δ_λ · (ħ^3 k_0^2)/(m^3 c^2) · (L / v_g^2).                         (1.4)
Thus, longer L and larger k_0 (higher electron energy) amplify sensitivity, exactly matching the operational recipe.
