# Exercise 2, Part A: construction heuristic and local search

The flow chart is a Mermaid diagram. GitLab shows it directly; in Positron or VS Code, install the extension *Markdown Preview Mermaid Support* and open the Markdown preview.

## Notation

- customers $i, j \in I = \{1, \dots, 96\}$, teams $g \in G = \{1, \dots, 4\}$, capacity $Q = 24$
- load shape $x_i \in \mathbb{R}^{24}$ with mean 1
- distance $d_{ij} = \sum_{h=1}^{24} (x_{ih} - x_{jh})^2$
- medoid $m_g \in I$ of team $g$, team $g(i)$ of customer $i$, members $T_g = \{ i : g(i) = g \}$

## Problem

$$\min_{m,\ g(\cdot)} \; F = \sum_{i \in I} d_{i,\,m_{g(i)}}$$

$$\text{s.t.} \quad \lvert T_g \rvert = Q \quad \forall g \in G, \qquad g(m_g) = g \quad \forall g \in G, \qquad m_g \ne m_h \quad \forall g \ne h$$

## Flow of Part A

```mermaid
flowchart TD
  %% Colours: cmcrameri devon steps 3 and 5-8, grayC steps 1 and 3
  classDef term fill:#b0abee,stroke:#4272bc,color:#262626
  classDef step fill:#e5e3fa,stroke:#4272bc,color:#262626
  classDef decide fill:#cbc6f4,stroke:#4272bc,color:#262626
  classDef update fill:#ffffff,stroke:#4272bc,color:#262626
  s0(["Start: distance matrix d, capacity Q"]):::term
  s0 --> s1["Step 1, PAM BUILD: choose 4 medoids"]:::step
  s1 --> s2["Step 2, regret assignment: Q customers per team"]:::step
  s2 --> s3["Step 3: best exchange of two customers of different teams"]:::step
  s3 --> s4{"Δ below 0?"}:::decide
  s4 -->|yes| s5["Apply the exchange"]:::update
  s5 --> s3
  s4 -->|no| s6["Medoid update: most central member of every team"]:::update
  s6 --> s7{"Any medoid changed?"}:::decide
  s7 -->|yes| s3
  s7 -->|no| s8(["Return medoids, teams and objective trace"]):::term
  linkStyle default stroke:#5f5f5f
```

## Step 1: medoids (PAM BUILD)

$$m_1 = \arg\min_{j \in I} \sum_{i \in I} d_{ij}$$

$$D_i(M) = \min_{m \in M} d_{im}, \qquad m_{k+1} = \arg\min_{j \notin M} \sum_{i \in I} \min\{ D_i(M),\ d_{ij} \}$$

Capacities are ignored; ties go to the lowest index.

![PAM BUILD on the toy instance](part_a_build.png)

*Left: the first medoid is the customer with the smallest total distance. Right: four medoids; without capacities the teams would have 6, 3, 4 and 3 customers instead of 4.*

## Step 2: regret assignment

$$c_{ig} = d_{i,\,m_g}, \qquad G^{\text{open}} = \{ g : \lvert T_g \rvert < Q \}$$

$$r_i = c_i^{(2)} - c_i^{(1)}, \qquad c_i^{(1)} \le c_i^{(2)} \text{: the two smallest } c_{ig} \text{ with } g \in G^{\text{open}}$$

$$i^{\ast} = \arg\max_{i \text{ unassigned}} r_i, \qquad g(i^{\ast}) = \arg\min_{g \in G^{\text{open}}} c_{i^{\ast} g}$$

Each medoid starts in its own team. With only one open team left, $r_i = \infty$.

![Regret assignment on the toy instance](part_a_regret.png)

*Left: costs of the first customer chosen; its gap between best and second-best team is the largest. Right: order of assignment; the ringed customers end in their second-best team because their best team is already full.*

## Step 3: local search

Exchange of two non-medoid customers $i, j$ with $g(i) \ne g(j)$:

$$\Delta_{ij} = d_{i,\,m_{g(j)}} + d_{j,\,m_{g(i)}} - d_{i,\,m_{g(i)}} - d_{j,\,m_{g(j)}}$$

Apply the best exchange $(i, j) = \arg\min \Delta_{ij}$ as long as $\Delta_{ij} < 0$. Then update every medoid:

$$m_g \leftarrow \arg\min_{j \in T_g} \sum_{i \in T_g} d_{ij}$$

Repeat both until nothing changes. Team sizes stay $Q$.

![Exchange move and objective trace](part_a_local_search.png)

*Left: best exchange at the regret start; customer i moves to team 4, customer j to team 3. Right: objective trace. The dashed line is the exact assignment for the step-1 medoids; the local search ends below it because it also moves the medoids.*

![Medoid update and local optimum](part_a_medoid_update.png)

*Left: in team 1 the most central member becomes the new medoid. Right: local optimum of Part A on the toy instance.*

## Gap of the greedy step

Exact assignment for fixed medoids: every medoid stays in its own team, the other customers fill $Q - 1$ slots per medoid (Hungarian algorithm, `scipy.optimize.linear_sum_assignment`):

$$\min_{z} \sum_{i \in I} \sum_{g \in G} c_{ig}\, z_{ig} \quad \text{s.t.} \quad \sum_{g \in G} z_{ig} = 1 \ \ \forall i, \qquad \sum_{i \in I} z_{ig} = Q \ \ \forall g, \qquad z_{m_g g} = 1 \ \ \forall g, \qquad z_{ig} \in \{0, 1\}$$

Without $z_{m_g g} = 1$, the solver may move a medoid into another team: squared distances violate the triangle inequality.

$$\text{gap} = \frac{F_{\text{regret}} - F_{\text{exact}}}{F_{\text{exact}}}$$

Toy instance: $F_{\text{regret}} = 34.3$, $F_{\text{exact}} = 31.4$, gap 9 %; local search: $F = 22.5$.
