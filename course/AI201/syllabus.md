# AI201 – Introduction to Artificial Intelligence

**Credits:** 3 (2 h lecture + 2 h lab per week) · **Level:** Year 2, Computer Science / AI programmes
**Prerequisites:** Programming in Python, Discrete Mathematics, Introductory Probability & Statistics
**Language of instruction:** English with Arabic explanation; **oral exam:** Arabic (MSA or Egyptian Arabic), technical terms may stay in English
**Main textbook:** S. Russell & P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020 (AIMA)
**Supporting (free):** the AIMA Python code (github.com/aimacode/aima-python); scikit-learn user guide; course lecture notes in [lectures/](lectures/)

## Course description

The course introduces the main ideas of artificial intelligence: rational agents, problem solving by search,
reasoning under uncertainty, machine learning and neural networks, and the ethical use of AI. Students
implement core algorithms in Python and learn to explain and justify design choices — which is exactly what
an oral examination tests.

## Learning outcomes

By the end of the course the student will be able to:

| ID | Learning outcome | Highest Bloom level | Unit |
|---|---|---|---|
| LO01 | Describe intelligent agents with PEAS and classify task environments | 2 Understand | 1 |
| LO02 | Formulate problems as state-space search and apply uninformed search (BFS, DFS, UCS, IDS) | 3 Apply | 2 |
| LO03 | Apply informed search (greedy best-first, A*) and analyse heuristics for admissibility and consistency | 4 Analyze | 3 |
| LO04 | Apply probability, Bayes' rule and naive Bayes to reason under uncertainty | 3 Apply | 4 |
| LO05 | Train, evaluate and compare supervised learning models; diagnose over- and under-fitting | 5 Evaluate | 5 |
| LO06 | Explain how neural networks learn (perceptron, activation, loss, gradient descent, back-propagation) | 4 Analyze | 6 |
| LO07 | Evaluate ethical risks of an AI system (bias, fairness, privacy, accountability) and propose mitigations | 6 Create | 7 |

Programme-level link: the outcomes cover *knowledge* (LO01, LO04), *problem solving* (LO02, LO03), *analysis and
evaluation* (LO05, LO06) and *professional responsibility* (LO07).

## Weekly schedule (12 teaching weeks)

| Week | Unit | Topic | AIMA reading | Lab |
|---|---|---|---|---|
| 1 | 1 | What is AI? Agents, rationality, PEAS | Ch. 1–2 | Python refresher, agent simulator |
| 2 | 2 | Problem formulation, state spaces | Ch. 3.1–3.3 | 8-puzzle state representation |
| 3 | 2 | Uninformed search: BFS, DFS, UCS, IDS | Ch. 3.4 | Implement BFS / DFS on a maze |
| 4 | 3 | Informed search: greedy, A*, heuristics | Ch. 3.5–3.6 | A* on a grid map |
| 5 | 4 | Probability review, Bayes' rule | Ch. 12 | Bayes calculator |
| 6 | 4 | Naive Bayes classification | Ch. 12.6, 20.2 | Spam filter with naive Bayes |
| 7 | — | **Midterm** (written) | | |
| 8 | 5 | Supervised learning, decision trees, k-NN | Ch. 19.1–19.3, 19.7 | scikit-learn: trees and k-NN |
| 9 | 5 | Evaluation: splits, cross-validation, metrics, over-fitting | Ch. 19.4 | Cross-validation and confusion matrix |
| 10 | 6 | Perceptron, MLP, gradient descent | Ch. 21.1–21.2 | Perceptron from scratch |
| 11 | 6 | Back-propagation, training in practice | Ch. 21.3–21.4 | Small MLP in scikit-learn / PyTorch |
| 12 | 7 | Ethics and safety of AI | Ch. 27 | Bias audit of a trained classifier |

## Assessment

| Component | Weight | Notes |
|---|---|---|
| Labs (10 × 2%) | 20% | Weekly, auto-graded notebooks |
| Midterm (written) | 20% | Units 1–4 |
| Project (pairs) | 20% | Build and evaluate a search or ML solution |
| **Oral exam (AI Examiner pilot)** | 10% | 15 min, Arabic, 4–5 questions from the bank, graded by the rubric; human examiner reviews flagged sessions |
| Final (written) | 30% | All units |

The oral exam during the pilot is *formative-plus*: the AI grade is advisory until two human examiners have
checked agreement (exit criterion for the pilot).

## Policies

- Academic integrity: the oral exam checks that students can explain their own project and the core ideas.
- Data: oral-exam audio is stored on site only, under the project's data inventory and the consent form.
- Accessibility: students may request a human-only oral exam or extra time.
