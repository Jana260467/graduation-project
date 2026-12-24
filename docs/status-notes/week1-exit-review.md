# Week 1 exit record — reviewed at the start of Week 2

Week 2 guide, Part A (slide 3): "only call it done when it is shown". Reviewed Sunday 10 January 2027, about
10 minutes, chaired by the tech lead. Owner of this file: Student 4. Prepared 21 December 2026 from the
repository; the **Status on 10 Jan** column is filled in the room, from what is shown live.

Guide numbering of the contracts is used where it differs from the repository (see `docs/contracts/review-week2.md`).

| # | Week 1 exit item | Owner | Evidence in the repository (21 Dec) | To show live on Sun 10 Jan | Status on 10 Jan |
|---|---|---|---|---|---|
| 1 | Charter approved by the sponsor | TL | `docs/project-charter.md` (draft), sponsor email in `docs/requests/sponsor-request.md` | Signed charter (reference) | Done / Partly / Not |
| 2 | Two team leads and charters agreed | TL | `docs/team1-charter.md`, `docs/team2-charter.md`; 4 gives/needs mismatches in `docs/charter-gives-needs-check.md` | Both charters agreed, mismatches resolved | Done / Partly / Not |
| 3 | Pilot course chosen; scoring sheet kept | TL, SME | `docs/course-shortlist.md` (AI201 4.55/5), `course/AI201/` | Kick-off decision recorded | Done / Partly / Not |
| 4 | Rubric owners and two examiners named | TL | `docs/examiners-and-rubric-owners.md` — names blank | Names and booked hours | Done / Partly / Not |
| 5 | RACI agreed | TL | `docs/raci.md` (draft) | TL agreement | Done / Partly / Not |
| 6 | Six contracts drafted (v0) | TL, ML, INT | `contracts/*.v0.schema.json` + examples; `python contracts/validate.py` → 6/6 valid; CI green | Run the validator | Done / Partly / Not |
| 7 | Data inventory v0 shared with the DPO | DPO | `docs/data-inventory-v0.md`, `docs/requests/dpo-request.md` | DPO's acknowledgement | Done / Partly / Not |
| 8 | Both Sparks set up and reachable | INT | `platform/infra/spark_setup.sh`, `docs/spark-setup-checklist.md` | `nvidia-smi` on both Sparks; reachability from the x86 server | Done / Partly / Not |
| 9 | vLLM answers on Spark 1; Team 1 checked Arabic | INT, ML | `platform/serving/`, `eval/arabic_check/`; Arabic check folded into the Week 2 benchmark | A live vLLM answer from another machine | Done / Partly / Not |
| 10 | Three Arabic clips transcribed, first WER | SP | **Done 21 Dec 2026** on the recording laptop: microphone fixed (branch `student2-week2-mic-fix`), 3 read clips, faster-whisper large-v3 on CPU, **WER 21.4%** (t01 12.5%, t03 33.3%, t04 12.5%; 28 words). Audio stays on the laptop | `eval/results/speech-smoke-week1.json`; `mic_check.py --device 9` live | Done / Partly / Not |
| 11 | Repository with owners; tracker; CI | INT | Repo, 25 issues, CI green; CODEOWNERS usernames and branch protection still to do | CODEOWNERS with real users; protected `main` | Done / Partly / Not |
| 12 | Recording protocol reviewed; IT hours agreed | SP, IT | `docs/recording-protocol.md` v0.2 (PR #29); `docs/it-agreement.md` (not confirmed) | DPO/TL review recorded; IT hours in writing | Done / Partly / Not |

Expected at the review (from the evidence above, to be confirmed live): item 6 Done; items 3 and 11 Partly; the rest
Partly or Not until people and hardware are available. Every item not Done goes to
[`docs/planning/week1-carry-overs.md`](../planning/week1-carry-overs.md).
