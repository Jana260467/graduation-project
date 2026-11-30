# Unit 7 – Ethics and responsible AI

**Outcome:** LO07 · **Reading:** AIMA Ch. 27 · **Week:** 12

## 7.1 Why ethics is part of engineering
AI systems make or support decisions about people: loans, hiring, health, and — in this project — grades.
Errors are not evenly distributed, and the people affected often cannot see how the decision was made.

## 7.2 Bias and fairness
Sources of bias: **historical** (the data reflects past discrimination), **representation**
(some groups under-represented, e.g. a speech model trained mostly on MSA performs worse on Egyptian dialect),
**measurement** (a proxy label such as "arrests" for "crime") and **deployment** (used outside its context).

Fairness criteria (they can conflict; you usually cannot satisfy all at once):
- **Demographic parity:** equal positive-decision rates across groups.
- **Equal opportunity:** equal true-positive rates (recall) across groups.
- **Equalised odds:** equal TPR and FPR across groups.
- **Calibration:** a score of 0.7 means 70% for every group.

## 7.3 Privacy
Collect the minimum data (data minimisation), state the purpose, keep it only as long as needed (retention),
pseudonymise identifiers, and get informed consent — for example, oral-exam audio is personal data and
stays on site, never in a public repository.

## 7.4 Transparency, accountability and human oversight
- People affected should know an AI is involved and be able to contest the decision.
- A named human is accountable; **human-in-the-loop** review for low-confidence or disputed cases.
- Document models (model cards) and data (datasheets).

## 7.5 Mitigations along the life-cycle
Data: audit representation, rebalance, collect missing groups. Model: fairness constraints, calibration.
Evaluation: report metrics **per group**, not only overall. Deployment: monitoring, appeal process, human review.

## Case for discussion – an AI oral examiner
Risks: dialect bias in speech recognition lowers grades of some students; LLM graders may be lenient or harsh;
anxious students perform worse with a machine; recordings could leak.
Mitigations: measure WER per dialect group; multi-model grading council with human review of disagreements;
calm voice and practice sessions; on-site storage, consent and a retention limit; human-only alternative on request.

## Key points
- Bias enters through data, labels, models and deployment; measure it per group.
- Fairness definitions conflict; choose one deliberately and justify it.
- Privacy, transparency and a named accountable human are design requirements, not afterthoughts.
