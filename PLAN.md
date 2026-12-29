# When can you trust a world model's "pass"?

**Draft, written 28 December 2026. Nothing has been run.** The pass marks below are a first suggestion. Settle them, write "Frozen" with the time here, and only then look at any test result.

Status: Not started

## The question
For one world model and one narrow kind of robot job, can you write down in advance when "passed in the model" really means "passes in real life"?

**Example.** A seller says a new robot program passes 90% of its simulated box-folding tests (made-up number). The report says: trust this for known box sizes and short runs, not for soft bags.

## Before any code
1. Open the paired data that the WorldOracle and GigaWorld-1 authors say they released. It needs the real result, the imagined result, the task and the robot program for each run.
2. Ask five safety assessors and five world model sellers if they would pay $10,000 or more for this report. If none would, treat it as research only.

## The test
1. Split the tasks in half before looking at any result.
2. On the first half, write down simple conditions for when a verdict should be trusted, such as run length, object type or how much the picture drifts.
3. Lock those conditions. Then open the second half once.

What gets compared:
- **One average error rate** for everything.
- **A few real trials** used to correct the simulated score (the SureSim method).
- **The written conditions.**

Count every run, including the ones that broke.

## Pass marks (draft)
1. **Real.** On the unseen half, verdicts are wrong clearly less often inside the conditions than outside them.
2. **Useful.** The conditions beat both the average error rate and the few-real-trials correction.
3. **Not empty.** At least a third of all runs fall inside the conditions. Otherwise the rule is "never trust it".

"Beats" means the 95% interval of the difference stays above zero, resampling whole tasks, not single attempts. Any miss is reported as a miss.

## It's wrong if
Verdicts are just as wrong inside the conditions as outside. Then there is nothing useful to certify.

## Where it can run
Probably, if the data comes with verdicts already scored. This is an estimate, not measured.

## Not checked yet
- Whether the released data has the needed fields.
- The full text of ISO/PAS 34506 and UN Regulation 171.

## Changes after this was written
None yet. Log each one with the time and the reason.
