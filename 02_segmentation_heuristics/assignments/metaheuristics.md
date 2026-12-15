# Exercise 2: metaheuristics at a glance

The flow charts are Mermaid diagrams. GitLab shows them directly; in Positron or VS Code, install the extension *Markdown Preview Mermaid Support* and open the Markdown preview.

Boxes: rounded = start and end, light = step, diamond = decision, white = update of the solution or the memory.

Notation: $f$ objective (minimized), $x$ current solution, $x^{\ast}$ best solution so far, $t$ iteration, $T_{\max}$ iteration budget (`fast_iterations` or `full_iterations` in `config.json`), $r, r_1, r_2, \dots \sim U(0, 1)$ random numbers.

## Overview for exercise 2

| Method | Searches with | Leaves local optima by | Representation in exercise 2 |
| --- | --- | --- | --- |
| Particle swarm | swarm, continuous | inertia and random pulls towards personal and global best | random keys: 4 largest of 96 keys = medoids |
| Ant colony | colony + pheromone memory | random construction, evaporation | ants pick 4 medoids one after another |
| Genetic algorithm | population | crossover, mutation, diversity | set of 4 medoids |
| Tabu search | one solution + tabu list | best non-tabu move, even if worse | 4 medoids, move = medoid swap |
| Simulated annealing | one solution | accepts worse moves with probability $e^{-\Delta/T}$ | 4 medoids, move = medoid swap |
| Grey wolf | pack, continuous | $\lvert A\rvert > 1$ in early iterations | random keys as for particle swarm |
| Beluga whale | population, continuous | exploration phase, Lévy flight, whale fall | random keys as for particle swarm |

In every variant the teams follow from the medoids by the exact equal-size assignment: every medoid stays in its own team, the other customers fill 23 slots per medoid (`scipy.optimize.linear_sum_assignment`). Every decoded solution is then feasible.

## Particle swarm optimization (PSO)

```mermaid
flowchart TD
  %% Colours: cmcrameri devon steps 3 and 5-8, grayC steps 1 and 3
  classDef term fill:#b0abee,stroke:#4272bc,color:#262626
  classDef step fill:#e5e3fa,stroke:#4272bc,color:#262626
  classDef decide fill:#cbc6f4,stroke:#4272bc,color:#262626
  classDef update fill:#ffffff,stroke:#4272bc,color:#262626
  s0(["Start: random positions xᵢ and velocities vᵢ of n particles"]):::term
  s0 --> s1["Evaluate f(xᵢ); personal best pᵢ = xᵢ; global best g"]:::update
  s1 --> s2["Velocity: vᵢ = w·vᵢ + c₁·r₁·(pᵢ − xᵢ) + c₂·r₂·(g − xᵢ)"]:::step
  s2 --> s3["Position: xᵢ = xᵢ + vᵢ"]:::step
  s3 --> s4["Decode and evaluate f(xᵢ)"]:::step
  s4 --> s5["Update pᵢ and g where better"]:::update
  s5 --> s6{"Budget used up?"}:::decide
  s6 -->|no| s2
  s6 -->|yes| s7(["Return g"]):::term
  linkStyle default stroke:#5f5f5f
```

$$v_i \leftarrow w\,v_i + c_1 r_1 (p_i - x_i) + c_2 r_2 (g - x_i), \qquad x_i \leftarrow x_i + v_i$$

## Ant colony optimization (ACO)

```mermaid
flowchart TD
  %% Colours: cmcrameri devon steps 3 and 5-8, grayC steps 1 and 3
  classDef term fill:#b0abee,stroke:#4272bc,color:#262626
  classDef step fill:#e5e3fa,stroke:#4272bc,color:#262626
  classDef decide fill:#cbc6f4,stroke:#4272bc,color:#262626
  classDef update fill:#ffffff,stroke:#4272bc,color:#262626
  s0(["Start: pheromone τ = τ₀ on all components"]):::term
  s0 --> s1["Every ant builds a solution step by step, choosing component j with probability ∝ τⱼ^α · ηⱼ^β"]:::step
  s1 --> s2["Evaluate all ants; update best x*"]:::update
  s2 --> s3["Evaporate: τ = (1 − ρ)·τ"]:::step
  s3 --> s4["Deposit: τⱼ += Q / f(x) on the components of good solutions"]:::update
  s4 --> s5{"Budget used up?"}:::decide
  s5 -->|no| s1
  s5 -->|yes| s6(["Return x*"]):::term
  linkStyle default stroke:#5f5f5f
```

$$P(j) = \frac{\tau_j^{\alpha}\,\eta_j^{\beta}}{\sum_{l \in \text{allowed}} \tau_l^{\alpha}\,\eta_l^{\beta}}, \qquad \tau_j \leftarrow (1 - \rho)\,\tau_j + \sum_{\text{ants } a:\ j \in x_a} \frac{Q}{f(x_a)}$$

Component $j$: customer $j$ as medoid; heuristic information, for example $\eta_j = 1 / \sum_i d_{ij}$.

## Genetic algorithm (GA)

```mermaid
flowchart TD
  %% Colours: cmcrameri devon steps 3 and 5-8, grayC steps 1 and 3
  classDef term fill:#b0abee,stroke:#4272bc,color:#262626
  classDef step fill:#e5e3fa,stroke:#4272bc,color:#262626
  classDef decide fill:#cbc6f4,stroke:#4272bc,color:#262626
  classDef update fill:#ffffff,stroke:#4272bc,color:#262626
  s0(["Start: random population of n solutions"]):::term
  s0 --> s1["Evaluate fitness f"]:::step
  s1 --> s2["Selection of parents, e.g. tournament of k"]:::step
  s2 --> s3["Crossover with probability p_c"]:::step
  s3 --> s4["Mutation with probability p_m"]:::step
  s4 --> s5["Repair infeasible children"]:::step
  s5 --> s6["Evaluate children"]:::step
  s6 --> s7["Next generation with elitism; update best x*"]:::update
  s7 --> s8{"Budget used up?"}:::decide
  s8 -->|no| s2
  s8 -->|yes| s9(["Return x*"]):::term
  linkStyle default stroke:#5f5f5f
```

Crossover of medoid sets $M_1, M_2$: the child takes 4 medoids from $M_1 \cup M_2$. Mutation: replace one medoid by a random non-medoid.

## Tabu search

```mermaid
flowchart TD
  %% Colours: cmcrameri devon steps 3 and 5-8, grayC steps 1 and 3
  classDef term fill:#b0abee,stroke:#4272bc,color:#262626
  classDef step fill:#e5e3fa,stroke:#4272bc,color:#262626
  classDef decide fill:#cbc6f4,stroke:#4272bc,color:#262626
  classDef update fill:#ffffff,stroke:#4272bc,color:#262626
  s0(["Start: solution x, x* = x, empty tabu list"]):::term
  s0 --> s1["Evaluate the moves of the neighbourhood N(x)"]:::step
  s1 --> s2["Best move that is not tabu, or tabu but better than x* (aspiration)"]:::step
  s2 --> s3["Apply the move, even if x gets worse"]:::step
  s3 --> s4["Tabu list: add the reverse move for L iterations, drop expired entries"]:::update
  s4 --> s5{"f(x) better than f(x*)?"}:::decide
  s5 -->|yes| s6["x* = x"]:::update
  s5 -->|no| s7
  s6 --> s7{"Budget used up?"}:::decide
  s7 -->|no| s1
  s7 -->|yes| s8(["Return x*"]):::term
  linkStyle default stroke:#5f5f5f
```

$$x \leftarrow \arg\min_{x' \in N(x)} \{\, f(x') : \text{move not tabu, or } f(x') < f(x^{\ast}) \,\}$$

## Simulated annealing (SA)

```mermaid
flowchart TD
  %% Colours: cmcrameri devon steps 3 and 5-8, grayC steps 1 and 3
  classDef term fill:#b0abee,stroke:#4272bc,color:#262626
  classDef step fill:#e5e3fa,stroke:#4272bc,color:#262626
  classDef decide fill:#cbc6f4,stroke:#4272bc,color:#262626
  classDef update fill:#ffffff,stroke:#4272bc,color:#262626
  s0(["Start: solution x, x* = x, temperature T = T₀"]):::term
  s0 --> s1["Random neighbour x′ of x"]:::step
  s1 --> s2["Δ = f(x′) − f(x)"]:::step
  s2 --> s3{"Δ ≤ 0 or r ≤ exp(−Δ/T)?"}:::decide
  s3 -->|yes| s4["x = x′; if better than x*, x* = x"]:::update
  s3 -->|no| s5
  s4 --> s5["Cool down: T = α·T"]:::step
  s5 --> s6{"Budget used up?"}:::decide
  s6 -->|no| s1
  s6 -->|yes| s7(["Return x*"]):::term
  linkStyle default stroke:#5f5f5f
```

$$\Delta = f(x') - f(x), \qquad P(\text{accept}) = \begin{cases} 1 & \Delta \le 0 \\ e^{-\Delta / T} & \Delta > 0 \end{cases}, \qquad T \leftarrow \alpha\,T$$

## Grey wolf optimizer (GWO)

```mermaid
flowchart TD
  %% Colours: cmcrameri devon steps 3 and 5-8, grayC steps 1 and 3
  classDef term fill:#b0abee,stroke:#4272bc,color:#262626
  classDef step fill:#e5e3fa,stroke:#4272bc,color:#262626
  classDef decide fill:#cbc6f4,stroke:#4272bc,color:#262626
  classDef update fill:#ffffff,stroke:#4272bc,color:#262626
  s0(["Start: random population of wolves X₁ … Xₙ"]):::term
  s0 --> s1["Evaluate; α, β, δ = the three best wolves"]:::update
  s1 --> s2["a = 2 − 2·t / Tₘₐₓ"]:::step
  s2 --> s3["Every wolf: X₁, X₂, X₃ from α, β, δ with A = 2a·r₁ − a, C = 2·r₂"]:::step
  s3 --> s4["New position X = (X₁ + X₂ + X₃) / 3"]:::step
  s4 --> s5["Decode, evaluate; update α, β, δ"]:::update
  s5 --> s6{"Budget used up?"}:::decide
  s6 -->|no| s2
  s6 -->|yes| s7(["Return α"]):::term
  linkStyle default stroke:#5f5f5f
```

$$a = 2 - 2\,\frac{t}{T_{\max}}, \qquad A = 2a\,r_1 - a, \qquad C = 2\,r_2$$

$$D_\alpha = \lvert C_1 X_\alpha - X \rvert, \qquad X_1 = X_\alpha - A_1 D_\alpha \quad (\text{likewise } X_2 \text{ from } \beta,\ X_3 \text{ from } \delta), \qquad X \leftarrow \frac{X_1 + X_2 + X_3}{3}$$

$\lvert A \rvert > 1$: the wolf moves away from the leaders (exploration); $\lvert A \rvert < 1$: towards them (exploitation).

## Beluga whale optimization (BWO)

```mermaid
flowchart TD
  %% Colours: cmcrameri devon steps 3 and 5-8, grayC steps 1 and 3
  classDef term fill:#b0abee,stroke:#4272bc,color:#262626
  classDef step fill:#e5e3fa,stroke:#4272bc,color:#262626
  classDef decide fill:#cbc6f4,stroke:#4272bc,color:#262626
  classDef update fill:#ffffff,stroke:#4272bc,color:#262626
  s0(["Start: random population X₁ … Xₙ; best X*"]):::term
  s0 --> s1["Balance factor B_f = B₀·(1 − t / (2·Tₘₐₓ)), B₀ random in (0, 1)"]:::step
  s1 --> s2{"B_f above 0.5?"}:::decide
  s2 -->|yes| s3["Exploration (pair swimming): sin/cos move relative to a random whale"]:::step
  s2 -->|no| s4["Exploitation (preying): towards X* with a Lévy flight"]:::step
  s3 --> s5["Evaluate; update X*"]:::update
  s4 --> s5
  s5 --> s6["Whale fall with probability W_f: Xᵢ = r₅·Xᵢ − r₆·X_r + r₇·X_step"]:::step
  s6 --> s7["Evaluate; update X*"]:::update
  s7 --> s8{"Budget used up?"}:::decide
  s8 -->|no| s1
  s8 -->|yes| s9(["Return X*"]):::term
  linkStyle default stroke:#5f5f5f
```

$$B_f = B_0 \left(1 - \frac{t}{2\,T_{\max}}\right), \qquad \text{exploration if } B_f > 0.5$$

$$\text{exploration: } X_{i,j} \leftarrow X_{i,p_j} + \left(X_{r,p_1} - X_{i,p_j}\right)(1 + r_1)\,\sin(2\pi r_2) \quad (\cos \text{ for odd } j)$$

$$\text{exploitation: } X_i \leftarrow r_3 X^{\ast} - r_4 X_i + C_1 \cdot L_F \cdot (X_r - X_i), \qquad C_1 = 2 r_4 \left(1 - \frac{t}{T_{\max}}\right)$$

$$\text{whale fall: } W_f = 0.1 - 0.05\,\frac{t}{T_{\max}}, \qquad X_{\text{step}} = (u_b - l_b)\,\exp\left(-\frac{C_2\,t}{T_{\max}}\right), \qquad C_2 = 2\,W_f\,n$$

$L_F$: Lévy flight step; $X_r$: random whale; $u_b, l_b$: bounds of the search space; $n$: population size.

## Sources

- Kennedy, J., Eberhart, R. (1995). Particle swarm optimization. *Proc. ICNN'95*, 1942–1948. https://doi.org/10.1109/ICNN.1995.488968
- Dorigo, M., Maniezzo, V., Colorni, A. (1996). Ant system: optimization by a colony of cooperating agents. *IEEE Trans. SMC-B* 26(1), 29–41. https://doi.org/10.1109/3477.484436
- Holland, J. H. (1975). *Adaptation in Natural and Artificial Systems*. University of Michigan Press.
- Glover, F. (1989). Tabu search, part I. *ORSA Journal on Computing* 1(3), 190–206. https://doi.org/10.1287/ijoc.1.3.190
- Kirkpatrick, S., Gelatt, C. D., Vecchi, M. P. (1983). Optimization by simulated annealing. *Science* 220, 671–680. https://doi.org/10.1126/science.220.4598.671
- Mirjalili, S., Mirjalili, S. M., Lewis, A. (2014). Grey wolf optimizer. *Advances in Engineering Software* 69, 46–61. https://doi.org/10.1016/j.advengsoft.2013.12.007
- Zhong, C., Li, G., Meng, Z. (2022). Beluga whale optimization: a novel nature-inspired metaheuristic algorithm. *Knowledge-Based Systems* 251, 109215. https://doi.org/10.1016/j.knosys.2022.109215
