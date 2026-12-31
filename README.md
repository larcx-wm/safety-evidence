# When can you trust a world model's "pass"?

A world model is an AI that imagines what a robot will do. A robot program can pass a test there and still fail for real. So we asked: can you write down before the test which passes to believe, and promise that at most 10% of them are wrong? Then we checked the promise on robot programs nobody had seen. Such a promise could help someone who has to show that a robot is safe. We have not asked anyone yet.

| | |
|---|---|
| Status | **Done, 31 December 2026. Verdict: mixed.** The rule kept its promise on new programs of the usual kind, and missed it on all three harder sets. In simulation, an ordinary simulator did better without a world model, but it had a head start. The real robot trials were too few to give an answer |
| Has anyone done it? | Nearly. Others measured how often world models are wrong. We found nobody who locks a trust rule first and then tests it |
| Score as a business idea, given on 28 December before the test | 2 out of 5: a research question, not a business |
| How it is tested | In simulation on a cloud machine, plus 419 real robot trials that others published |

- [PLAN.md](PLAN.md): the question, the pass marks and how the plan came about
- [EVIDENCE.md](EVIDENCE.md): who is already close, with sources
- [RESULTS.md](RESULTS.md): what came out, what did better, and the check by other AI agents
- `code/` and `results/`

Idea 002 of 124 in [larcx-wm](https://github.com/larcx-wm). The research was done by AI agents on 28 and 31 December 2026, so check a source before you quote it.
