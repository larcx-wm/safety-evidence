# When can you trust a world model's "pass"?

Before a test, write down in plain words which "passes" of a world model you will believe, and promise how many of them are wrong at most. Then check if the promise holds on robot programs nobody has seen. A safety case would need exactly that.

| | |
|---|---|
| Status | **Done, 31 December 2026. Verdict: mixed.** The rule kept its promise on new programs of the usual kind, and missed it on all three harder sets. An ordinary simulator did better without a world model |
| Has anyone done it? | Nearly. Others measured how often world models are wrong. We found nobody who locks a trust rule first and then tests it |
| Score after checking | 2 out of 5 |
| How it is tested | In simulation on a cloud machine, plus 419 real robot trials that others published |

- [PLAN.md](PLAN.md): the question, the pass marks and how the plan came about
- [EVIDENCE.md](EVIDENCE.md): who is already close, with sources
- [RESULTS.md](RESULTS.md): what came out, what did better, and the independent check
- `code/` and `results/`

Idea 002 of 124 in [larcx-wm](https://github.com/larcx-wm). The research was done by AI agents on 28 and 31 December 2026, so check a source before you quote it.
