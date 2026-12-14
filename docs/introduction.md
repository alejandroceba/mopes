# Machine Learning and Optimization in Energy Systems: introduction to the exercise sessions

---

## 1. Why these exercises?

Energy systems are full of decisions under constraints. A household chooses when to heat, charge and store electricity under a dynamic tariff. A utility groups its customers into service segments. A project developer selects PV sites under a budget. These decisions need two kinds of tools:

- **Decision methods** (optimization, heuristics, reinforcement learning) choose the best action for given inputs.
- **Data methods** (machine and deep learning) provide those inputs: forecasts, features and patterns.

The exercises connect both, using a few well-known energy-economic examples that return several times.

```mermaid
flowchart LR
    Q["Energy-economic<br/>question"] --> D["Data<br/>what do we know?"]
    D --> M["ML / DL<br/>what do we expect?"]
    M --> O["Decision method<br/>what should we do?"]
    O --> V["Verification<br/>is it feasible, robust,<br/>and worth it?"]
    V -. new insights .-> Q
```

## 2. The concept: step by step, on familiar examples

![Lecture blocks and exercise sessions](figures/roadmap.png)

The exercises follow the lecture:

1. **Sessions 1 and 2:** decision methods on **given data**. You formulate an LP and a MILP for a household and design a heuristic and a metaheuristic of your choice for customer segmentation. Nothing distracts from the model itself.
2. **Sessions 3 and 4:** **the same problems again**, now with the full pipeline. You produce the inputs yourself from raw data with clustering, regression, classification and RNN/LSTM, then reuse your own optimization code from sessions 1 and 2.
3. **Session 5:** a new problem, PV site planning, in which a CNN provides the input for a multi-objective MILP.
4. **Session 6:** the household again, but a reinforcement-learning agent decides step by step instead of an optimizer planning ahead.


### The common pipeline

![From raw data to a verified decision](figures/pipeline.png)

The complete workflow ends with **independent verification**. A solver status "optimal" or a low test error is not the goal. The goal is a decision that respects all physical and economic constraints, is checked by your own code, and is evaluated on data the model has not seen. In the worksheets, the public tests belong to the regular part; your own independent checks and sensitivity experiments belong to the optional BONUS.

### Who uses which method?

```mermaid
flowchart TB
    subgraph Household["Household: PV, heat pump, battery, EV"]
        S1["Session 1<br/>LP + MILP"] --> S4["Session 4<br/>forecasts → LP/MILP"]
        S4 --> S6["Session 6<br/>RL agent"]
    end
    subgraph Customers["Utility: customer segments"]
        S2["Session 2<br/>heuristic + metaheuristic"] --> S3["Session 3<br/>clustering → heuristics"]
    end
    subgraph Sites["Developer: PV portfolio"]
        S5["Session 5<br/>CNN → multi-objective MILP"]
    end
```

## 3. How we work

### Teams, sessions and deliverables

You work in **teams of three to four**. Each session has the same rhythm:

```mermaid
flowchart LR
    A["Session start<br/>question, data, methods<br/>(15 min)"] --> B["Team work<br/>in the session<br/>and at home"]
    B --> C["Submission<br/>code, results,<br/>short report"]
    C --> D["Presentation<br/>5–10 min per team<br/>+ discussion"]
    D --> A
```

![Team cycle](figures/teamwork.png)

- **Understand the question.** What is decided, by whom, and under which constraints? Which data are given, which must be estimated?
- **Model and code.** Write down the formulation first, then implement it. Split the work but review each other's code.
- **Test and verify.** Run the public tests. Your own checks for the full instance are part of the BONUS.
- **Analyze and interpret.** What does the result mean economically? Sensitivity experiments are part of the BONUS.
- **Prepare and present.** A few slides with plots, the key numbers, and an honest discussion of limitations.

### Tools you may and should use

| Resource | Good for | Mind |
| --- | --- | --- |
| Lecture slides and recordings | methods, notation, formulations | the exercise often goes one step further |
| Literature and documentation (SciPy, scikit-learn, TensorFlow, Stable-Baselines3) | APIs, examples, background | cite what you use |
| AI assistants (chat or code assistants) | explaining errors, drafting code, alternative formulations, reviewing your code | **you are responsible for every line**: test it, understand it, and be able to explain it in the presentation; note in your report where AI helped |
| Public tests in each package | checking your interfaces and small reference cases | passing them is necessary, not sufficient |
| Your team | reviews, pair programming, discussing results | everyone presents a part |

### Regular part and BONUS

Every worksheet has a regular part, implementing the models and methods, and an optional part marked **BONUS**: analysis, validation and discussion around the implementation. Plan your time for the regular part first.

### What a good result looks like

- **Reproducible:** code, seeds and environment; a fresh run gives the same numbers.
- **Verified (BONUS):** balances and constraints are recomputed independently, not taken from the solver.
- **Explained:** plots of schedules or segments and a comparison with a simple baseline; a sensitivity experiment is part of the BONUS.
- **Critical:** limits of the data and the model are named, and forecast quality is kept separate from decision quality.

## 4. The six exercises at a glance

| Session | Energy-economic question | Input modeling | Decision method | Data |
| --- | --- | --- | --- | --- |
| 1 | How should a household with PV, heat pump, battery and EV run its devices under a dynamic tariff? | given | LP, MILP | 3 typical days |
| 2 | How does a utility split its customers into equal-sized service teams? | given features | construction heuristic, local search, metaheuristic of your choice | 96 load shapes |
| 3 | The same, starting from raw smart-meter data | cleaning, features, K-Means, hierarchical clustering | methods of session 2 | 120 customers, 4 seasons |
| 4 | The household plans tomorrow: what do forecast errors cost? | trees, boosting, classification, RNN/LSTM | LP/MILP of session 1 | 1 year history |
| 5 | Which PV sites should a developer build, cheap or low-impact? | CNN on site maps vs. boosting | multi-objective MILP (epsilon constraint) | 480 maps, 24 sites |
| 6 | Can an agent learn to run the household without planning ahead? | own reward design | PPO (reinforcement learning) | 1 year in 15-min steps |

---

### Session 1: household demand-side management as LP and MILP

**Question.** A single-family house has 6 kWp PV, an air-source heat pump for room heating and hot water, an 8 kWh battery, an EV with an 11 kW wallbox, and a washing machine and dishwasher. Electricity costs follow a dynamic tariff; feed-in is not paid when spot prices are negative. When should the household buy, store, heat and charge?

![Household system](figures/ex1_household.png)

![Three typical days: PV, base load, price and blocking hours](figures/ex1_typical_days.png)

**Methods.**

```mermaid
flowchart LR
    A["Part A: LP<br/>continuous powers,<br/>storage balances,<br/>comfort band"] --> B["Part B: MILP<br/>heat-pump on/off and modes,<br/>min run/off times, ramps,<br/>blocking hours, EV min power,<br/>appliance start times"]
    B --> C["LP relaxation<br/>as lower bound"]
```

**What you learn:** writing balances and state equations, turning operating rules into binary constraints, solver status and MIP gap, and the value of flexibility under a dynamic tariff.

---

### Session 2: customer segmentation with a heuristic and a metaheuristic

**Question.** A utility assigns 96 customers to four service teams of exactly 24 customers. Customers with similar load shapes should share a team, and each team is represented by a real customer (medoid).

![Customer load shapes](figures/ex2_load_shapes.png)

**Methods.**

```mermaid
flowchart LR
    A["Construction<br/>greedy medoids +<br/>regret assignment"] --> B["Local search<br/>swap customers,<br/>move medoids"]
    B --> C["Metaheuristic of your choice<br/>e.g. simulated annealing,<br/>tabu search, genetic algorithm"]
    E["Exact assignment<br/>(Hungarian) for<br/>fixed medoids"] -.-> C
```

**What you learn:** why the problem is combinatorial, how heuristics build and improve solutions, why metaheuristics escape local optima, and why none of them guarantees optimality.

---

### Session 3: segmentation from raw meter data with clustering

**Question.** A larger portfolio of 120 customers, now with raw hourly readings including gaps, spikes and sign errors. Which natural groups exist, and how far does the five-team capacity rule distort them?

![Raw smart-meter data](figures/ex3_raw_meter.png)

**Methods.**

```mermaid
flowchart LR
    A["Raw readings"] --> B["Cleaning<br/>gaps, spikes,<br/>sign errors"]
    B --> C["Features<br/>daily or seasonal<br/>load shapes"]
    C --> D["Clustering<br/>K-Means, Ward,<br/>average linkage"]
    D --> E["Capacity rule<br/>heuristics of session 2<br/>with clustering start"]
```

**What you learn:** data cleaning with domain knowledge, how feature engineering changes clusters, choosing *k* with elbow, silhouette and dendrogram, and the difference between natural clusters and an operational constraint.

---

### Session 4: household planning with forecasts

**Question.** The household of session 1 plans tomorrow, but base load, PV, hot-water demand and the EV's presence are unknown. How good are the forecasts, and what do their errors cost?

![History and planning day](figures/ex4_forecast_task.png)

**Methods.**

```mermaid
flowchart LR
    H["1 year history"] --> R["Regression<br/>tree vs. boosting:<br/>PV, base load, hot water"]
    H --> K["Classification<br/>EV at home?"]
    H --> L["RNN / LSTM<br/>base load,<br/>one-step vs. day-ahead"]
    R --> O["LP / MILP<br/>from session 1"]
    K --> O
    L --> O
    O --> B["BONUS: backtest and<br/>ex-post evaluation"]
```

**What you learn:** chronological validation, probabilities and thresholds, why a good one-step forecast can still be a poor day-ahead forecast, and how forecast errors become costs, lost EV charging, or an empty hot-water tank.

---

### Session 5: PV site planning with a CNN and multi-objective optimization

**Question.** A developer selects whole PV projects from 24 candidate sites. The portfolio must reach 2,500 MWh per year within a budget of EUR 4 million and the grid limits per zone. Cheap sites tend to have a higher land impact. Which trade-offs exist?

![Site maps and candidate sites](figures/ex5_pv_maps_sites.png)

**Methods.**

```mermaid
flowchart LR
    M["Site maps<br/>irradiance, shading"] --> C["CNN vs.<br/>boosting baseline"]
    C --> Y["Annual yield<br/>per site"]
    Y --> E["Epsilon constraint:<br/>min cost s.t.<br/>impact ≤ ε"]
    E --> P["Nondominated<br/>trade-offs"]
```

**What you learn:** spatial deep learning, that a simple baseline can beat a CNN, the epsilon-constraint method, and why choosing a trade-off is a preference decision.

---

### Session 6: household control with reinforcement learning

**Question.** Can an agent learn to run the household in 15-minute steps, deciding from what it sees at each moment instead of planning the whole day?

![RL loop](figures/ex6_rl_loop.png)

**Methods.**

```mermaid
flowchart LR
    R["Your reward<br/>function"] --> T["Train PPO<br/>on 338 days"]
    T --> E["Test on 28<br/>unseen days"]
    E --> C["Compare with random<br/>and rule-based agents<br/>on standardized KPIs"]
    C -. redesign .-> R
```

**What you learn:** environments, observations and actions, reward design and reward hacking, training budget and hyperparameters, and why rewards of different designs are not comparable but standardized key figures are.

---

## 5. Before the next session

1. Form your team and set up the technical environment as described in the separate guide *Student setup guide* (Word document).
2. Download the package for session 1, run the public tests, and inspect the three typical days.
