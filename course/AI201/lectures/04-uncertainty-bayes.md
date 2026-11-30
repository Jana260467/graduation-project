# Unit 4 – Reasoning under uncertainty: probability, Bayes' rule, naive Bayes

**Outcome:** LO04 · **Reading:** AIMA Ch. 12 (and 20.2 for naive Bayes learning) · **Weeks:** 5–6

## 4.1 Why probability?
Agents rarely know the whole truth (partial observability, noisy sensors, laziness, ignorance).
Probability summarises this uncertainty; **decision theory = probability + utility**.

## 4.2 Basics
- P(a) ∈ [0, 1]; P(true) = 1; P(a ∨ b) = P(a) + P(b) − P(a ∧ b).
- **Conditional probability:** P(a | b) = P(a ∧ b) / P(b).
- **Product rule:** P(a ∧ b) = P(a | b) P(b).
- **Marginalisation:** P(a) = Σ_b P(a, b).
- **Independence:** P(a | b) = P(a). **Conditional independence:** P(a | b, c) = P(a | c).

## 4.3 Bayes' rule
P(cause | effect) = P(effect | cause) · P(cause) / P(effect)

- P(cause) = **prior**, P(effect | cause) = **likelihood**, P(cause | effect) = **posterior**.
- P(effect) = Σ_c P(effect | c) P(c) normalises the result.

**Worked example (medical test).** A disease affects 1% of people. The test detects it 90% of the time
(sensitivity) and gives a false positive 5% of the time. A person tests positive.
P(D | +) = 0.9 × 0.01 / (0.9 × 0.01 + 0.05 × 0.99) = 0.009 / 0.0585 ≈ **0.154**.
Only about 15% — the low prior dominates. Ignoring the prior is the **base-rate fallacy**.

## 4.4 Naive Bayes
Assume the features (effects) are conditionally independent given the class (cause):
P(C | x₁…xₙ) ∝ P(C) · Π P(xᵢ | C). Predict the class with the largest value.

- Training = counting frequencies. Use **Laplace (add-one) smoothing** so an unseen word does not make the
  whole product zero.
- Multiply many small numbers → use **log probabilities** (sum of logs) to avoid underflow.
- Works well for text classification (spam filtering) even though the independence assumption is false,
  because only the *ranking* of classes must be right.

**Worked example (spam).** P(spam)=0.4, P(ham)=0.6. P("free"|spam)=0.3, P("free"|ham)=0.02,
P("meeting"|spam)=0.01, P("meeting"|ham)=0.1. Message: "free meeting".
spam: 0.4×0.3×0.01 = 0.0012; ham: 0.6×0.02×0.1 = 0.0012 → a tie; the prior and each word matter.

## Key points
- Bayes' rule turns the easy direction (cause → effect) into the useful one (effect → cause).
- Always include the prior. Normalise at the end.
- Naive Bayes = Bayes' rule + conditional independence; smoothing and logs make it work in practice.
