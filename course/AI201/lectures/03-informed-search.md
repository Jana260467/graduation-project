# Unit 3 – Informed (heuristic) search

**Outcome:** LO03 · **Reading:** AIMA Ch. 3.5–3.6 · **Week:** 4

## 3.1 Heuristic functions
A **heuristic** h(n) estimates the cost of the cheapest path from node *n* to a goal, using problem
knowledge. h(goal) = 0. Example: straight-line distance to Bucharest on the Romania map.

## 3.2 Greedy best-first search
Expands the node with the smallest **h(n)**. Fast in practice but **not optimal** and not complete in
infinite or looping spaces (graph-search version is complete in finite spaces).

## 3.3 A* search
Expands the node with the smallest **f(n) = g(n) + h(n)**: the cost so far plus the estimated cost to go.

- **Admissible** heuristic: never overestimates, h(n) ≤ h*(n) for every n.
  *A\* tree search is cost-optimal if h is admissible.*
- **Consistent** (monotone) heuristic: h(n) ≤ c(n, a, n′) + h(n′) for every successor n′ (triangle inequality).
  Every consistent heuristic is admissible. *A\* graph search is cost-optimal if h is consistent*, and f
  never decreases along a path.
- With an inadmissible heuristic A* may return a sub-optimal path, but can be faster (weighted A*).

## 3.4 Designing heuristics (8-puzzle)
- h₁ = number of misplaced tiles.
- h₂ = sum of Manhattan distances of the tiles from their goal positions.

Both are admissible because each comes from a **relaxed problem** (a tile can move anywhere / to any
adjacent square). h₂(n) ≥ h₁(n) for all n, so **h₂ dominates h₁** and A* with h₂ never expands more nodes.
Example result (AIMA, depth 12 solutions): IDS ≈ 3.6 million nodes; A*(h₁) ≈ 227 nodes; A*(h₂) ≈ 73 nodes.

**Effective branching factor b\***: if A* generates N nodes for a solution at depth d, b\* solves
N + 1 = 1 + b\* + (b\*)² + … + (b\*)^d. A good heuristic has b\* close to 1.

## 3.5 Worked example
Graph: S→A (1), S→B (4), A→B (2), A→G (12), B→G (5). h(S)=7, h(A)=6, h(B)=2, h(G)=0.
1. Expand S (f=7): A f=1+6=7, B f=4+2=6.
2. Expand B (f=6): G f=4+5=9.
3. Expand A (f=7): B via A has g=3 < 4 → update B f=3+2=5; G via A f=13.
4. Expand B (f=5): G f=3+5=8 (better than 9).
5. Expand G (f=8) → path S→A→B→G, cost 8, optimal.
Check admissibility: true costs h*(S)=8, h*(A)=7, h*(B)=5 → all h ≤ h*, admissible.
Check consistency: h(A)=6 > c(A,B)+h(B)=2+2=4 → **not consistent**. That is why B had to be re-opened in
step 3: graph search that never re-opens expanded nodes would have returned S→B→G with cost 9.

## Key points
- A* = UCS + heuristic. With h = 0 it *is* UCS.
- Admissible → optimal (tree search); consistent → optimal (graph search).
- Prefer the dominating admissible heuristic; relaxed problems are a reliable way to invent one.
- A*'s weakness is memory: it keeps all generated nodes.
