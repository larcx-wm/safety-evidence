# When can you trust a world model's "pass"?

**Not frozen yet.** Second draft, 31 December 2026. The first draft (28 December) is in the git history.

## The question

For one world model and one narrow kind of robot job, can you write down **in advance** when "passed in the model" really means "passes in reality"?

**Example.** A maker says: "my robot program passed this job in the world model." The rule says: "Believe that if all 12 imagined runs passed, the run is shorter than 40 steps and the object isn't a ball. Then at most 1 in 10 of these passes is wrong. Otherwise test it for real."

**What it is for.** A safety case needs a claim with a number that holds for cases nobody has seen. One average error rate doesn't say which passes to believe.

**The words used here**
- **Program:** the software that moves the robot.
- **Job:** the object, where it starts, where it must go, what is in the way, and the time allowed.
- **Case:** one program on one job.
- **Pass in the model:** more than half of the imagined runs of that case succeed.
- **Wrong pass:** a case that passed in the model and fails for real.
- **The rule:** at most three plain conditions, all known before the real run, plus a promise: at most 10% of the passes it accepts are wrong.

## What is already known

[EVIDENCE.md](EVIDENCE.md) has the sources. In short: TwinTrial (December 2026) paired 419 real robot trials with five world models and found that single verdicts are right about half of the time. It tried a fitted trust score, not a rule that is written down and locked first. Nobody was found who did that.

## Round 1: a simulated table, with known truth

**In simulation.** "Reality" is a physics simulator (MuJoCo). So the true odds of each case can be measured by running it 20 times.

- **The job:** a robot finger pushes an object to a goal on a table within 20 to 60 steps. Seven kinds of object: box, disc, bar, T-shape, ball, tall can, and a chain of three links. A third of the jobs have a wall somewhere on the way. Nobody can see how slippery or heavy the object is, and that changes from run to run.
- **The programs:** controllers with ten settings, such as speed, delay and how well the camera is calibrated. Some are good and some are bad. Many have blind spots: kinds of object whose place they always misjudge. How much programs and jobs differ was set by TwinTrial's published success rates, before any method was scored on these programs.
- **The world model:** a small JEPA. It turns each camera picture into 96 numbers and predicts the next ones from the robot's moves. It also learns to read off where the object is. It is trained on 9,000 recorded runs by 100 old programs. A program then runs *inside* it: the program acts on what the model says, and the model answers with the next step.
- **An imagined test** is 12 runs: 3 networks x 4 draws of the program's own noise.

**The steps**
1. **Suggest.** 4,000 recorded runs by the old programs were held back from training. The model imagines them too. Comparing the two suggests a list of rules.
2. **Confirm.** 80 new programs on 20 new jobs each are run **once** for real, and 12 times in the model. These 1,600 pairs decide which rule is written down.
3. **Lock** the rule and its promise in `code/rules.json`.
4. **Test, once.** 80 other programs on 32 other jobs each. Each of the 2,560 cases is really run 20 times.

This is done for 3 world models with different random starts. Each gets its own rule.

**The recipe** (`code/trust.py`). It may use these facts:
- from the imagined runs: how many of the 12 passed, how far from the goal they ended, how much they spread, how far the three networks drift apart, how unusual the codes look, and how much time was left;
- from the job: the number of steps, the kind of object, the distance, steps to spare, and whether there is a wall.

The held-back recordings suggest: among all rules with at most three conditions that keep at least a fifth of the passes, it lists those that no other rule beats on both size and mistakes. The new pairs confirm, the safest-looking rule first: the upper 95% limit of its wrong passes, resampling whole programs, must be at most 10%. It stops at the first rule that isn't confirmed. The widest confirmed rule wins. If none is confirmed, the rule is "never trust it".

**What it is compared with.** All of them approve the *same number* of cases as the rule does. So the question is always: how many of the approved cases really fail?
1. **Trust every pass,** with one average error rate.
2. **The simplest fix:** trust the passes where the most imagined runs agree, 12 of 12 first.
3. **A few real trials:** 5 real runs of each new program correct how far its passes are trusted. There are two ways: its plain record, or the model's rate corrected by those 5 runs (the idea behind SureSim). The one that does better on the test counts.
4. **No world model:** an ordinary predictor that learned from the outcomes of the same recorded runs and the same pairs which *jobs* go well. It approves the safest jobs without looking at the program.

Reported beside them, not marks:
- **The best a good engineer could do:** number 4 plus 5 real runs of each new program, and an ordinary simulator that was set up by hand with some wrong guesses.
- **A black box:** a fitted score on the same facts as the rule. It shows what is lost by writing the rule in plain words.
- **Doing nothing:** never trust it. That approves no case and makes no mistake.

### Pass marks

Each one has to be met by **all three** world models. All intervals are 95%, from resampling whole programs 10,000 times.

1. **Real.** Passes are wrong less often inside the rule than outside it: by at least 5 points, and the interval of the difference stays above zero.
2. **Kept.** The promise holds: at most 10% of the accepted passes are wrong, and the upper limit is at most 12.5%.
3. **Not empty.** The rule accepts at least a third of the passes.
4. **Useful.** At the same number of approvals, each of the comparisons 1 to 4 has more wrong ones: by at least 2 points, with the interval above zero.

If the recipe finds no rule, all four are missed.

## Round 2: harder

### 2a. When the promise is most likely to break, in simulation

The strongest objection: a rule written on yesterday's programs says little about tomorrow's. So the same locked rules are used, once, on three new sets.
- **Tuned in the model:** the maker tunes 24 programs for each world model until they pass as often as possible *in that model*. This is what makers do, and it can also find and use the model's mistakes. 40 jobs each.
- **Broken:** 48 programs with one fault that is worse than anything in the recordings, such as a long delay or steering the wrong way. 30 jobs each.
- **Outside:** 48 ordinary programs, but objects are bigger or smaller, heavier or lighter, and more slippery or stickier than in any recording. 30 jobs each.

Marks 1 and 2 are judged again on each set.

### 2b. Real robots

[TwinTrial-Franka419](https://huggingface.co/datasets/Robbyant-Research/TwinTrial-Franka419) (CC BY 4.0) has 419 real trials of 3 robot programs on 7 tasks. Five video world models ran the same program from the same first picture, and an AI judge said pass or fail. Together they said "pass" 402 times.

The question is mark 1 only: **are passes inside a rule wrong less often than passes outside it, on a task the rule has never seen?**
- For each task in turn, a rule is made from the other six and tried on this one. It has at most two conditions and keeps at least a third of the passes. Among those, the one with the smallest upper limit of wrong passes wins.
- Facts it may use, all known before the real run: how many imagined runs of the same program on the same task passed, how many of the other four world models agree, and the judge's scores for how believable the video is.
- Passes are only compared within the same task, so an easy task can't make a rule look good. The interval lets errors go together within a task and uses the t limits for so few tasks.
- **Agrees:** the interval is above zero. **Disagrees:** its upper end is below 5 points. **Too weak to say:** anything else.

Made-up outcomes were used to check this step. With no real effect it finds one in 2.5% of the draws. With a gap of 20 points it finds it in 83%.

Reported beside it: a rule written by hand now, before looking ("the video is believable, and at least two of the four other models agree"), and the program's real record on the other tasks.

There is no promise here. 28% of all passes are wrong, and even two real trials of the same case agree only 71% of the time.

## The verdict

One rule, applied by `code/round.py verdict`:
- **Holds:** every mark of round 1 is met, marks 1 and 2 are met on all three sets of round 2a, and round 2b doesn't disagree.
- **Fails:** round 1 misses mark 1 or mark 2, or the rule doesn't beat "trust every pass", "the simplest fix" or "no world model".
- **Mixed:** anything else.

RESULTS.md always opens with: the rules in words, how many accepted passes were wrong in round 1 and in each set of round 2a, and what beat the rule. If the black box or the good engineer does better, it says so.

## What I expect

**Mixed.** This is what the practice cases say, with one practice world model that isn't used in the test:

| Practice set | Accepts | Wrong inside | Wrong outside | Same number, "simplest fix" | Same number, no world model |
|---|---|---|---|---|---|
| Ordinary new programs | 50% of passes | 8% | 33% | 12% | 22% |
| Outside | 51% | 11% | 41% | 16% | 27% |
| Tuned in the model | 53% | 13% | 46% | 23% | 13% |
| Broken | 36% | 33% | 49% | 41% | 58% |

So I expect the promise to hold for ordinary programs and to break for tuned and broken ones. The black box should beat the written rule (5% wrong instead of 8%). For real robots I have no guess.

## Limits known before the start

- Round 1 and 2a are one simulated job and a small world model. Whether the numbers carry over to large video models is unknown. That is why there is a 2b.
- "Reality" differs from the model in what nobody can see (weight, slipperiness). A real lab differs in more ways.
- The rule needs 1,600 real runs to be confirmed. That is a lot of robot time.
- The programs differ in settings, not in kind. All are hand-made controllers.
- The three world models share recordings, held-back runs, new pairs and test cases. Only their random starts differ.
- In 2b the pass comes from a world model *and* an AI judge. The five models share parts and the same 419 real trials. Most passes come from two of the seven tasks.
- TwinTrial's totals per model and its real success rate per task and program were seen before this plan was frozen. No split of the wrong passes by any fact was looked at.
- Whether a safety assessor would accept or pay for such a rule needs people to ask. It isn't tested.

## Changes after this was frozen

None yet. Each one is logged with the time and the reason.
