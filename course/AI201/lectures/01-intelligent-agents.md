# Unit 1 – Intelligent agents

**Outcome:** LO01 · **Reading:** AIMA Ch. 1–2 · **Week:** 1

## 1.1 What is AI?
Four views of AI: thinking humanly, acting humanly (Turing test), thinking rationally (logic), and
**acting rationally**. This course follows the *rational agent* view: build systems that do the right thing
given what they know.

## 1.2 Agents
An **agent** perceives its environment through **sensors** and acts on it through **actuators**. The
**agent function** maps every percept sequence to an action; the **agent program** implements it on a
physical architecture.

> A **rational agent** chooses, for each possible percept sequence, the action expected to maximise its
> performance measure, given the evidence from the percepts and its built-in knowledge.

Rational is not omniscient: an agent can only use what it has perceived. Rationality also includes
*information gathering* (looking before crossing the street) and *learning*.

## 1.3 PEAS
To design an agent, first specify the task environment with **PEAS**:

| | Automated taxi | Oral-exam examiner (this project) |
|---|---|---|
| **P**erformance | Safe, fast, legal, comfortable trip | Valid grade, fair questions, short time, calm student |
| **E**nvironment | Roads, traffic, pedestrians | Student, exam room, course material |
| **A**ctuators | Steering, brake, accelerator, horn | Synthesised voice, screen |
| **S**ensors | Cameras, GPS, speedometer | Microphone (→ speech recognition), clock |

## 1.4 Properties of task environments

| Property | Question to ask | Example |
|---|---|---|
| Fully vs partially observable | Can the sensors see the whole relevant state? | Chess: fully; poker: partially |
| Single vs multi-agent | Do other agents affect the performance measure? | Crossword: single; taxi: multi |
| Deterministic vs stochastic | Is the next state fully determined by state + action? | 8-puzzle: deterministic; dice games: stochastic |
| Episodic vs sequential | Do current decisions affect future ones? | Image classification: episodic; chess: sequential |
| Static vs dynamic | Does the world change while the agent thinks? | Crossword: static; taxi: dynamic |
| Discrete vs continuous | Are states/time/actions finite & distinct? | Chess: discrete; taxi: continuous |
| Known vs unknown | Does the designer/agent know the rules ("physics")? | |

The hardest case — partially observable, multi-agent, stochastic, sequential, dynamic, continuous, unknown —
is the real world. An oral exam is partially observable (we only hear the answer, not the understanding),
sequential and dynamic.

## 1.5 Agent types
1. **Simple reflex** – condition–action rules on the current percept only. Fails when the world is partially observable.
2. **Model-based reflex** – keeps an internal state that tracks the unobserved parts of the world.
3. **Goal-based** – chooses actions that reach a goal (needs search/planning).
4. **Utility-based** – chooses actions that maximise expected utility when goals conflict or are uncertain.
5. **Learning agent** – performance element + critic + learning element + problem generator.

## Key points
- Rationality depends on: the performance measure, prior knowledge, available actions and the percept sequence.
- Always specify PEAS before designing an agent.
- Environment properties decide which agent design and which algorithms are appropriate.
