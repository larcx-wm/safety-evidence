# When can you trust a world model's "pass"?

Frozen: 2026-12-31 11:07 (UTC). Nothing of the test sets had been made or looked at before this.

## The question

For one world model and one narrow kind of robot job, can you write down **in advance** when "passed in the model" really means "passes in reality"?

**Example (made up).** A maker says: "my robot program passed this job in the world model." The rule says: "Believe that if all 12 imagined runs passed, the run is shorter than 40 steps and the object isn't a ball. Then at most 1 in 10 of these passes is wrong. Otherwise test it for real."

**What it is for.** A safety case needs a claim with a number that holds for cases nobody has seen. One average error rate doesn't say which passes to believe.

**The words used here**
- **Program:** the software that moves the robot.
- **Job:** the object, where it starts, where it must go, what is in the way, and the time allowed.
- **Case:** one program on one job.
- **Pass in the model:** more than half of the imagined runs of that case succeed.
- **Wrong pass:** a case that passed in the model and fails for real.
- **The rule:** at most three plain conditions, all known before the real run, plus a promise: at most 10% of the passes it accepts are wrong. The promise is counted over many programs together. A single program can be clearly worse.
- **Interval:** the range the true number most likely lies in (95%). We get it by drawing the programs again and again from the ones we have, 10,000 times.

## What is already known

[EVIDENCE.md](EVIDENCE.md) has the sources. In short:
- TwinTrial (December 2026) paired 419 real robot trials with five world models. Single verdicts were right about half of the time. Its fitted trust score worked weakly on a new task for one model and not at all for another.
- A program's own real record predicts 74% of the single outcomes there. That needs no world model.
- In another paper (seen only as a search summary), a 90% promise covered only about 55% once the robot program changed.
- Nobody was found who writes a trust rule down, locks it, and then tests it on unseen cases.

## Round 1: a simulated table, with known truth

**In simulation.** "Reality" is a physics simulator (MuJoCo). So the true odds of each case can be measured by running it 20 times.

- **The job:** a robot finger pushes an object to a goal on a table within 20 to 60 steps. Seven kinds of object: box, disc, bar, T-shape, ball, tall can, and a chain of three links. About one job in seven has a wall somewhere on the way. Nobody can see how slippery or heavy the object is, and that changes from run to run.
- **The programs:** controllers with ten settings, such as speed, delay and how well the camera is calibrated. Some are good and some are bad. Many have blind spots: kinds of object whose place they always misjudge.
- **The world model:** a small model that looks at a picture and predicts what happens next (a JEPA). It turns each camera picture into 96 numbers and predicts the next ones from the robot's moves. It also learns to read off where the object is and what it looks like. It is trained on 9,000 recorded runs by 100 old programs. A program then runs *inside* it: the program acts on what the model says, and the model answers with the next step.
- **An imagined test** is 12 runs: 3 networks x 4 tries with the program's own shakiness.

**The steps**
1. **Suggest.** 4,000 more runs by the same old programs, on new jobs, that the model never saw. The model imagines them too. Comparing the two suggests a list of rules.
2. **Confirm.** 240 new programs on 14 new jobs each are run **once** for real, and 12 times in the model. These 3,360 pairs decide which rule is written down.
3. **Lock** the rule and its promise in `code/rules.json`, and push it.
4. **Test, once.** 160 other programs on 16 other jobs each. Each of the 2,560 cases is really run 20 times.

This is done for 3 world models with different random starts. Each gets its own rule.

**The recipe** (`code/trust.py`). It may use these facts:
- from the imagined runs: how many of the 12 passed, how far from the goal they ended, how much they spread, how far the three networks drift apart, signs that the model sees something it doesn't know, and how much time was left;
- from the job: the number of steps, the kind of object, the distance, steps to spare, and whether there is a wall.

Step 1 lists the rules that no other rule beats on both size and mistakes. They have at most three conditions and keep at least a fifth of the passes. How often a rule is wrong is judged here by a fitted score that never saw the same program, because single outcomes are noisy. Rules above 10% are dropped.

Step 2 tries them on the new pairs, the safest-looking first. A rule is confirmed if the upper limit of its wrong passes is at most 10% (one-sided, 95%, never below the exact limit for independent runs). It stops at the first rule that isn't confirmed. The widest confirmed rule wins. If none is confirmed, the rule is "never trust it".

**What it is compared with.** All of them approve the *same number* of cases as the rule does. So the question is always: how many of the approved cases really fail? Where there are several ways, the one that does best on the test counts.
1. **Trust every pass,** with one average error rate.
2. **The simplest fix:** trust the passes where most of the 12 imagined runs agree, or those that end closest to the goal.
3. **A few real trials:** 5 real runs of each new program. Its plain record, the record corrected by what the model says (the idea behind SureSim), or the record plus the share of imagined passes.
4. **The job alone, without a world model:** a predictor that learned from all recorded runs and pairs which *jobs* go well. It doesn't see the program.

Reported beside them, not marks:
- **The best a good engineer could do without a world model:** number 4 plus 5 real runs of each new program; a predictor that also reads the program's ten settings; and an ordinary simulator, set up by hand with some wrong guesses. The last two have it easy here. Real learned programs have no ten readable settings, and this simulator uses the same physics engine as our "reality".
- **A black box:** a fitted score on the same facts as the rule and three more about the job. It shows what is lost by writing the rule in plain words.
- **Doing nothing:** never trust it. That approves no case and makes no mistake.

### Pass marks

Each one has to be met by **all three** world models.

1. **Real.** Passes are wrong less often inside the rule than outside it: by at least 5 points, and the interval of the difference stays above zero.
2. **Kept.** The promise holds: at most 10% of the accepted passes are wrong, and the interval ends at 12.5% or lower.
3. **Not empty.** The rule accepts at least a third of the passes.
4. **Useful.** At the same number of approvals, each of the comparisons 1 to 4 has more wrong ones: by at least 2 points, with the interval above zero.

If the recipe finds no rule, all four are missed.

Marks 1, "trust every pass" and "the job alone" are easy once a rule exists. The new programs come from the same source as those that confirmed the rule, so mark 2 should hold here too. The hard ones are mark 3, the simplest fix, a few real trials, and all of round 2.

## Round 2: harder

### 2a. When the promise is most likely to break, in simulation

The strongest objection: a rule written on yesterday's programs says little about tomorrow's. So the same locked rules are used, once, on three new sets.
- **Outside:** 96 ordinary programs, but the objects are bigger or smaller, and more slippery or stickier, than in any recording, and mostly heavier or lighter than usual. Not far outside: most sizes are within 10% of the edge of the recorded range, and none is more than 30% beyond it. The friction value is 0.12 to 0.2 or 0.6 to 1.0, against 0.2 to 0.6 in the recordings.
- **Tuned in the model:** the maker tunes 48 programs for each world model until they pass as often as possible *in that model*. This is what makers do, and it can also find and use the model's mistakes.
- **Broken:** 96 programs with one large fault, such as a long delay or steering the wrong way. Most of these faults are beyond anything in the recordings.

20 jobs for each program. Marks 1 and 2 are judged again on each set. Mark 4 is printed too, without deciding.

### 2b. Real robots

[TwinTrial-Franka419](https://huggingface.co/datasets/Robbyant-Research/TwinTrial-Franka419) (CC BY 4.0) has 419 real trials of 3 robot programs on 7 tasks. Five video world models ran the same program from the same first picture for 30 seconds, and an AI judge said pass or fail. Together they said "pass" 402 times.

The question: **are passes inside a rule wrong less often than passes outside it, on a task the rule has never seen?**
- For each task in turn, a rule is made from the other six and tried on this one. It has at most two conditions and keeps at least a third of the passes. Among those, the one with the smallest upper limit of wrong passes wins.
- Facts it may use, all known before the real run: how many imagined runs of the same program on the same task passed, how many of the other four world models agree, the judge's scores for how believable the video is, and how sure the judge is that the job was done.
- Passes are only compared within the same task. An easy task can influence which rule is picked, but not its score. Tasks where the rule accepts all or none of the passes drop out, so the result may rest on as few as three tasks.
- Errors may go together within a task, and within a real trial that several models share. The wider of these two intervals counts, with the t limits for so few tasks.
- **Agrees:** at least 5 points fewer wrong passes inside, the interval is above zero, and at most 5% of the shuffles do as well. A shuffle mixes the real outcomes among trials of the same task and program and then redoes everything. If shuffles often do as well, the rule may only show which program is better. **Disagrees:** the interval ends below 5 points. **Too weak to say:** anything else.

What this step can see, from 300 made-up sets of outcomes each:
- With no real effect it says "agrees" in 1% of them, "too weak to say" in 92% and "disagrees" in 7%.
- If no fact matters but one program is much better, it says "agrees" in 2%. Without the shuffles it would be 7%, and up to 10% in a more extreme world.
- An effect that comes from how believable the video is, with a gap of 18 points, is found in 76%.
- One that comes from models that agree is found in 75% at a gap of 34 points, and in 18% at 14 points.
- One that comes from the share of imagined passes is found in only 9% at 19 points.

So if the idea is useless on real robots, this step will most likely say "too weak". Only "agrees" may be called support from real robots.

Reported beside it: a rule written by hand now ("the video is believable, and at least two of the four other models agree"); the same count of approvals by models that agree, by the share of imagined passes, by the judge's own score, by the program's real record on the other tasks, and by 5 real trials; and the numbers if a success after 30 seconds counts too.

There is no promise here. 28% of all passes are wrong, and even two real trials of the same case agree only 71% of the time.

## The verdict

One rule, applied by `code/round.py verdict`:
- **Fails:** round 1 misses mark 1 or mark 2, or the rule doesn't beat "trust every pass", "the simplest fix" or "the job alone". It also fails if the promise clearly breaks on all three sets of round 2a and real robots don't agree. Clearly broken means: for at least two of the three world models the whole interval lies above 10%.
- **Holds:** every mark of round 1 is met, marks 1 and 2 are met on all three sets of round 2a, and real robots don't disagree. Unless real robots agree, it reads "holds, in simulation only".
- **Mixed:** anything else, with the list of what was missed.

RESULTS.md always opens with: the rules in words, how many accepted passes were wrong in round 1 and in each set of round 2a, what real robots say, and every way that did better than the rule, with or without a world model.

## What I expect

This is from practice cases, with the final three world models and as many pairs as in the real test. Every number is the share of approved cases that really fail, for the three models. In brackets: the share of passes the rule accepts.

| Practice programs | The rule | Passes it rejects | The simplest fix | A few real trials | The job alone | Ordinary simulator |
|---|---|---|---|---|---|---|
| Ordinary | 5 to 7% (33 to 38%) | 34 to 35% | 12 to 13% | 12% | 22 to 24% | 3% |
| Outside | 7 to 11% (33 to 43%) | 38 to 40% | 16 to 18% | 16 to 21% | 26 to 30% | not run |
| Tuned in the model | 11 to 13% (34 to 38%) | 31 to 37% | 18 to 20% | 14 to 23% | 7 to 11% | 4% |
| Broken | 32 to 38% (20 to 26%) | 47 to 48% | 33 to 40% | 22 to 31% | 57 to 59% | not run |
| Alike (first kind) | 3 to 9% (35 to 41%) | 24 to 25% | 10 to 12% | 11 to 13% | 4% | 2% |

On ordinary programs, a black box on the same facts had 4 to 5%, the job plus 5 real runs 8 to 9%, and the job plus the program's settings 3%.

So I expect:
- **Round 1:** marks 1, 2 and 4 are met. Mark 3 is close to a coin toss, because the rules accept only just a third of the passes.
- **Round 2a:** the promise holds or nearly holds outside the recordings, is just missed on tuned programs, and clearly breaks on broken ones. Nothing in the rule warns of that.
- **Round 2b:** too weak to say.
- **Verdict:** mixed. And a hand-made simulator, or the job plus the program's settings, does better than the rule without any world model.

## How this plan came about

The parts that a reader should know before believing any result:
- **The simulated world was changed after a loss.** In a first version the programs differed less from each other. There, the job alone did better than a trust rule (2 to 3% wrong against 5 to 9%). Then I compared the world with TwinTrial's published success rates. In TwinTrial the program explains half of the differences and the task a third. Counted the same way, it was about 10% for the program and 50 to 60% for the job in my first version. So I made the programs differ more and gave them blind spots. Now it is about 25 to 30% for the program and 30 to 35% for the job. So the program still matters less here than in TwinTrial. This change also turned the loss against "the job alone" into a win. To show how much depends on it, the locked rules are also used on **96 programs of the first kind** (the set "alike"). That is reported beside the verdict.
- **The recipe was changed after it found no rule.** The first version found none on the practice cases. About 35 settings were tried on the same 160 practice programs. More old runs and a smoother estimate solved it. So the practice numbers are probably a bit too good.
- **A mistake was found by the last reviewer, and repairing it helps the idea.** In the model, a ball that had rolled counted as "fallen over". In reality it doesn't. That made the model reject good runs, and also blurred what it learned about cans and discs. The check is now the same in both, and the world models were trained again.
- **The third mark is easier than in the first draft.** That one asked for a third of *all runs*. Now it is a third of the *passes*, because only passes can be trusted. The share of all cases is reported too.
- The number of programs was raised after a reviewer worked out that a good rule would have failed by bad luck in about half of the cases.

Four AI agents looked for loopholes and a fifth tried to prove them wrong. All of their 49 findings held at least in part, and the fifth found the mistake about the ball. Then four fresh agents checked the repaired version and found ten more things. The most important: on real robots, "agrees" could have come out because one program is better than another, not because the rule works. So the shuffles now decide too. Also, the height of an object was compared in the wrong unit in the model (tiny effect), and the simulator set up by hand was treated a bit unfairly. All of it is repaired. These agents are the same kind of AI that runs the test.

## Limits known before the start

- Round 1 and 2a are one simulated job and a small world model. Two real runs of the same case agree 87% of the time here, but only 71% in TwinTrial. Our world model is right in about 8 of 10 cases, theirs in about 5 of 10. So a 10% promise may be possible here and not on real robots.
- The programs never see a picture. For real they get the object's place with some noise, and in the model what the model reads off. A program that acts on imagined pictures can go wrong in one more way.
- The world model learned from exact positions that a real lab would first have to measure.
- The world model learned from recordings of the same simulator that plays "reality" here. Only the sets "outside" and "broken" leave the recorded range. In a real lab, much more would differ between the recordings and the later use.
- The rule needs 3,360 real runs to be confirmed. That is a lot of robot time.
- The programs differ in settings, not in kind. All are hand-made controllers. Many are worse than anything a maker would hand in, so the numbers are also given for programs that pass at least 40% of their jobs in the model.
- The three world models share recordings, pairs and test cases. Only their random starts differ.
- In 2b the pass comes from a world model *and* an AI judge. The five models share parts and the same 419 real trials. Two of the seven tasks give 65% of the passes. Some wrong passes may be robots that were only too slow.
- What was known about TwinTrial before freezing: its totals per model, its real success rate per task and program, and the paper's own finding on how agreement changes with the judge's scores, for passes and fails together. That text was on disk before the rule by hand was written. No split of the wrong passes by any fact was looked at.
- Whether a safety assessor would accept or pay for such a rule needs people to ask. It isn't tested.

## Changes after this was frozen

Each one is logged with the time and the reason. A run that dies before it saves a result is repeated with the same code and the same cases, and logged. None died.

No pass mark, rule, model or test case changed, and each set was opened once.

- **31 December 2026, 12:44 and 13:17 UTC, after all results were known:** `code/charts.py`. Numbers with one decimal, more room for labels, and a line on the real-robot chart that says "too weak to say". A fourth chart was added: the rule against two ways without a world model. The pictures moved to `results/charts/`. The row "All tasks" was taken out of the real-robot chart, because it mixed easy and hard tasks. At 13:37 the set of first programs was renamed "programs that differ less" in the charts.
- **13:14 UTC, after all results were known:** `code/afterwards.py` was added, because the independent check raised questions the plan had not asked. It works out what each condition of the rule adds, how the rivals do with the same help, the weak spots, the faults, and ten other random draws of the imagined runs. RESULTS.md marks these numbers with "afterwards". None is a mark. At 13:37, after three agents had read the results page, it got a check of the recorded ranges, the black box with its own interval, the simulator trusted when more than half of its runs pass, the model's own warning sign on all three harder sets (before: only on faulty programs), and how many single programs would miss 10% by chance.
