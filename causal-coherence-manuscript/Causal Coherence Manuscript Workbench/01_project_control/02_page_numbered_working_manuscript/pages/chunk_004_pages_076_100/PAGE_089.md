# Page 089

Chunk: `chunk_004_pages_076_100`

So this file is an attack and a narrowing, not a fake claim of complete closure.

---

## Part I. The Correct One-Channel Retarded Energy Functional

The theory already says what a confining relation is:

- a phase-locked retarded channel,
- with finite causal delay,
- whose energy is the cost of maintaining coherence across that delay.

The simplest real-time energy functional for one such channel is

`E_link(r) = E_chase(r) + E_delay(r)`.

### 1. Chase term
Because the constituents are localized inside a channel of extent `r`,
uncertainty gives the kinetic/chase scale

`p(r) ~ hbar / r`

so for a relativistic coherence carrier

`E_chase(r) ~ p c ~ hbar c / r`.

### 2. Delay term
The field pays a latency cost proportional to separation:

`E_delay(r) ~ sigma_eff r`

where `sigma_eff` is the effective retarded coherence tension.

### 3. Total link energy
So

`E_link(r) = hbar c / r + sigma_eff r`.

This is the correct causal functional to minimize.

It is not Euclidean confinement.

It is uncertainty-driven chase plus real-time delay cost.

---

## Part II. Retarded Virial Stationarity

Stable coherence requires a stationary link scale:

`dE_link/dr = 0`.

Differentiate:

`- hbar c / r^2 + sigma_eff = 0`.

So the stationary radius is

`r_eq = sqrt(hbar c / sigma_eff)`.

At that radius, the chase and delay terms are equal:

`E_chase = E_delay = sqrt(sigma_eff hbar c)`.

That means the natural IR coherence gap is

`m_eff := E_chase(r_eq) = hbar c / r_eq = sqrt(sigma_eff hbar c)`.

This is the first major result:

`m_eff = sqrt(sigma_eff hbar c)`.

So the problem is reduced exactly to:

derive the effective retarded coherence tension `sigma_eff`.

---

## Part III. Why `m_eff = hbar c / xi` Is Not A Separate Assumption

If the stationary coherence radius is identified with the IR coherence length,

`xi := r_eq`,

then the virial result becomes

`m_eff = hbar c / xi`.

So the familiar relation

`xi = hbar c / m_eff`

is not an extra fitted law once the retarded virial picture is admitted.

It is the stationary-point identity of the confining channel.

That is real progress.

The remaining issue is numeric, not structural.

---

## Part IV. Naive Tension Models And Why They Fail

To avoid fooling ourselves, we should test the simple candidate closures and reject the bad ones explicitly.

### 1. Under-counted one-pass tension
If one treats the link as a single one-way update over time `r/c`, then the update energy is

`epsilon_1 ~ hbar c / r`

and the corresponding line tension is

`sigma_1 ~ epsilon_1 / r ~ hbar c / r^2`.

Inserted into the virial stationarity, this just reproduces the scale identity and gives no independent closure.

### 2. Half-cycle under-count
If one instead uses only a single half-cycle update over `2r/c`, then

`epsilon_half ~ hbar c / (2r)`

and therefore

`sigma_half ~ hbar c / (2r^2)`.

That yields

`m_eff = sqrt(sigma_half hbar c) = hbar c / (sqrt(2) r)`.

This undercounts the link gap by a factor `1/sqrt(2)`.
