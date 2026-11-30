# Unit 2 – Problem solving by searching (uninformed search)

**Outcome:** LO02 · **Reading:** AIMA Ch. 3.1–3.4 · **Weeks:** 2–3

## 2.1 Problem formulation
A search problem has five parts:
1. **Initial state** – e.g. `In(Arad)`.
2. **Actions(s)** – actions applicable in state *s*.
3. **Transition model** Result(s, a) – the state reached by doing *a* in *s*.
4. **Goal test** – is *s* a goal?
5. **Action cost** c(s, a, s′) – a **path cost** is the sum of action costs.

A **solution** is a sequence of actions from the initial state to a goal; an **optimal** solution has the lowest
path cost. Choosing what to leave out of the state is **abstraction**.

*Example – 8-puzzle:* state = position of the 8 tiles and the blank; actions = move blank Left/Right/Up/Down;
goal = the target configuration; each move costs 1. The 8-puzzle has 9!/2 = 181,440 reachable states.

## 2.2 Search trees and the frontier
Search algorithms build a search tree from the initial state. The **frontier** holds nodes generated but
not yet expanded. A **reached** (explored) set avoids repeated states (*graph search*). Algorithms differ
only in *which frontier node they expand next*.

Evaluation criteria: **completeness** (finds a solution if one exists), **cost optimality**,
**time** and **space** complexity, in terms of branching factor *b*, depth of the shallowest solution *d*
and maximum depth *m*.

## 2.3 Algorithms

| Algorithm | Frontier | Complete? | Optimal? | Time | Space |
|---|---|---|---|---|---|
| Breadth-first (BFS) | FIFO queue | Yes (finite b) | Yes if all step costs equal | O(b^d) | O(b^d) |
| Uniform-cost (UCS / Dijkstra) | Priority queue on g(n) | Yes (costs ≥ ε > 0) | Yes | O(b^(1+⌊C*/ε⌋)) | same |
| Depth-first (DFS) | LIFO stack | No (infinite paths/loops) | No | O(b^m) | O(bm) |
| Depth-limited | Stack, depth ≤ ℓ | No if ℓ < d | No | O(b^ℓ) | O(bℓ) |
| Iterative deepening (IDS) | DFS with ℓ = 0,1,2… | Yes | Yes if equal costs | O(b^d) | O(bd) |

**Why IDS is the default uninformed method:** it combines BFS's completeness and optimality (for unit costs)
with DFS's linear memory. Re-generating the upper levels costs little because most nodes are at the bottom level.

**BFS memory problem:** with b = 10, d = 10 and 1 KB per node BFS needs about 10 TB of memory — memory, not time, runs out first.

## 2.4 Worked example
Graph: S→A (1), S→B (5), A→C (1), C→G (5), B→G (1). Goal G.
- BFS expands by depth: S, A, B, … finds S→B→G (2 steps, cost 6).
- UCS expands by cost: S(0), A(1), C(2), B(5), then G via B (6) vs via C (7) → returns S→B→G with cost 6.
- DFS (alphabetical order) may return S→A→C→G with cost 7 — not optimal.

## Key points
- Formulate first; the choice of state representation decides the size of the search space.
- BFS: optimal for equal costs, exponential memory. UCS: optimal for any positive costs.
- DFS: little memory, not complete or optimal. IDS: best uninformed choice for large spaces with unknown depth.
