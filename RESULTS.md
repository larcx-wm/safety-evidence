# Results: When can you trust a world model's "pass"?

Verdict: mixed

**Why:** a trust rule can be written down in advance. On new robot programs from the same source as those that confirmed it, it kept its promise and met every mark. Then it missed the promise on all three harder sets. By the plan's rule that makes it "mixed", which is also what the plan had expected.

The plan allowed three verdicts. "Holds": every mark is met, also on the harder sets. "Fails": the rule loses in round 1, or the promise clearly breaks on all three harder sets and real robots give no support. "Mixed" is everything between.

**The win in round 1 is fragile.** It would have been "fails" if the simplest rival had been allowed to leave out the same kinds of jobs, or if the robot programs had been more alike. Both are explained under [round 1](#round-1).

**Two more things to know.** In simulation, an ordinary simulator did better on every set without any world model. It had it easy, because it uses the same physics engine as our "reality". And on real robots the 10% promise was never tested. There I only asked if a rule can tell better passes from worse ones, and the data was too weak to say.

## What was tested

A world model is an AI that imagines what a robot will do. A robot program can be tried out in it without a robot. But some programs pass there and fail for real. So: can you write down before the test which passes to believe, and promise that at most 10% of those are wrong?

- **The job, in simulation:** a robot finger pushes an object to a goal on a table. "Reality" is a physics simulator. So in rounds 1 and 2a a "real run" is a run in that simulator, and no robot moved. Only round 2b uses real robots.
- **A case** is one robot program on one job. The world model imagines it 12 times. If more than half of these runs succeed, the case **passes**.
- **Wrong:** each case is then really run 20 times. If 2 of the 20 fail, it counts as 10% wrong. So "7% wrong" means that 7 of 100 real runs of the accepted passes failed.
- **Round 1** uses 160 ordinary new programs. **Round 2a** uses three harder sets: objects bigger or smaller, and more slippery or stickier, than anything recorded; programs tuned until they do well in the world model; and programs with one large fault. **Round 2b** uses real robot trials that others published.

Everything in simulation was done with three world models that differ in their random start. The real robot trials come with five others. The [plan](PLAN.md) was frozen and the rules were locked in public before any test case was made. **"Afterwards"** marks numbers I thought of when the results were already known. Trust them a little less.

## In short

**The rule in words:** trust a pass if

1. the middle one of the 12 imagined runs ends at most **20 mm** from the goal (the job itself allows 35 mm),
2. there is **no wall**, and
3. the object is **not a ball**.

Each world model got its own rule. The first two got this one. The third also leaves out T-shapes.

| New cases | Wrong among accepted passes (3 world models) | Wrong among rejected passes | Promise of at most 10% |
|---|---|---|---|
| **Round 1:** ordinary programs | 7.0%, 6.5%, 6.2% | 37 to 41% | **Kept** |
| **Round 2a:** objects outside the recordings | 11.7%, 13.8%, 11.8% | 42 to 47% | **Missed,** clearly for one model of three |
| Programs tuned in the world model | 10.3%, 13.9%, 10.6% | 39 to 45% | **Missed,** clearly for one model of three |
| Programs with a fault | 22.4%, 23.6%, 17.9% | 47 to 48% | **Broken,** clearly for all three |

"Clearly" means that the whole 95% interval is on one side, so bad luck is a poor explanation. The plan calls a promise broken if that is so for at least two of the three models.

**Real robots:** too weak to say. See [round 2b](#2b-real-robots).

**What did better than the rule.** These are the ways it was compared with:

- **Ordinary simulator:** an engineer builds the job by hand in a normal physics simulator and runs the program there 12 times.
- **The job alone:** a guess from the kind of job, without knowing the program. **+ settings:** it also reads the program's ten settings. Real learned programs have no such settings.
- **Black box:** a score from the same facts as the rule and three more about the job. Nobody can read why it says yes. Its lead is the price of writing the rule in plain words.
- **A few real trials:** 5 real runs of each program, partly mixed with what the world model says.
- **The simplest fix:** the passes where most of the 12 imagined runs agree, or those that end closest to the goal.

Each way accepts as many cases as the rule does. Only "trust every pass" accepts all passes. The table shows how many of the accepted cases were wrong, lowest to highest of the three world models. **Bold: better than the rule, clearly so for at least two of the three.**

| | World model? | Ordinary | Objects outside | Tuned | With a fault | Differ less* |
|---|---|---|---|---|---|---|
| The rule | Yes | 6.2 to 7.0% | 11.7 to 13.8% | 10.3 to 13.9% | 17.9 to 23.6% | 6.3 to 6.8% |
| Ordinary simulator, set up by hand | No | **2.5%** | **5.3%** | **2.6 to 5.2%** | **4.1 to 6.1%** | **2.3%** |
| The job + the program's settings | No | **2.9 to 4.6%** | **7.6 to 9.3%** | **4.6 to 8.6%** | 25.2 to 27.4% | **2.1 to 3.0%** |
| Black box | Yes | 3.6 to 6.2% | **8.8 to 12.1%** | **5.9 to 7.5%** | **15.4 to 18.8%** | **3.4 to 4.8%** |
| Black box + 5 real runs of each program | Yes | **3.0 to 5.2%** | **8.6 to 11.2%** | **5.8 to 6.8%** | **12.9 to 17.3%** | **3.3 to 4.1%** |
| The job + 5 real runs of each program | No | 9.9 to 11.7% | 18.8 to 22.5% | 9.8 to 13.6% | 23.5 to 27.2% | 3.7 to 5.8% |
| The job alone | No | 25.9 to 26.8% | 28.8 to 31.6% | 10.4 to 13.5% | 44.2 to 48.5% | 5.3 to 6.9% |
| A few real trials | Yes | 11.0 to 11.8% | 17.5 to 19.8% | 16.9 to 20.6% | 19.6 to 22.0% | 11.3 to 12.4% |
| The simplest fix | Yes | 10.5 to 12.5% | 16.8 to 19.8% | 15.8 to 17.5% | 21.6 to 24.4% | 11.3 to 11.9% |
| Trust every pass | Yes | 23.3 to 24.1% | 30.8 to 32.2% | 25.1 to 29.0% | 36.8 to 37.3% | 17.7 to 18.7% |

*96 programs that differ less from each other, like those in my first simulated world. In that world the job alone had beaten an earlier rule. Here it does about as well as the rule. The plan asked for this set, but it doesn't count for the verdict.

A little better in places, but not clearly for two models: the black box on ordinary programs. The job alone, with or without 5 real runs, on tuned programs and on those that differ less. A few real trials on faulty programs.

![Do you need the world model?](results/charts/who_wins.png)

## What this means

- **Writing down where not to trust works, on average.** On every simulated set the accepted passes were wrong far less often than the rejected ones.
- **Don't count on the promise elsewhere.** It was off on three of the four other sets.
- **The world model gave no warning.** Its own sign for "this looks unusual" was a coin toss on all three harder sets. A plain check of the ranges would have helped: every object of the set "outside" was bigger or smaller than anything recorded, and you can know that before the run. (Afterwards.)
- **First ask if an ordinary simulator can do the job.** Here it won every time, but with a head start. Which one wins with a real robot, this test can't say.

**If you want to build on this**
- **The world models tested on real robots are much weaker than ours.** Ours is right in 8 of 10 cases. The five in TwinTrial are right in about 5 of 10. So a 10% promise may be out of reach for them.
- **Tuned programs are what you would really get.** A maker tunes a program in the world model first and then shows you the pass. On such programs the rule missed its promise, with 10.3 to 13.9% wrong.
- **A customer brings one program, not 160.** The promise is an average over many programs. For one program it says little.
- **It covers part of the work.** The rule accepts 22 to 26% of all ordinary cases. The rest still need real tests.
- **It is expensive.** It took 9,000 recorded runs to train the world model, 4,000 to find the rule and 3,360 to confirm it. Trying each of the 160 programs 5 times takes only 800. But that is no full replacement: it still used the world model's passes, and 11.0 to 11.8% of what it accepted was wrong.
- **Nobody was asked** if a safety assessor would accept such a rule, or pay for it.

## Round 1

160 new programs on 16 new jobs each make 2,560 cases. Four things had to be true for all three world models. Brackets are 95% intervals. In rows 1 and 4 the whole interval also had to be above zero.

| What had to be true | Needed | Model 1 | Model 2 | Model 3 | Met? |
|---|---|---|---|---|---|
| 1. Rejected passes are wrong more often than accepted ones | 5 points more | 33.7 [30.2, 37.2] | 32.7 [29.3, 36.2] | 30.4 [27.1, 33.7] | **Yes** |
| 2. The promise is kept | at most 10%, interval ends at 12.5% or lower | 7.0% [5.3, 9.0] | 6.5% [4.9, 8.4] | 6.2% [4.6, 8.2] | **Yes** |
| 3. The rule accepts enough of the passes | a third | 49% | 49% | 43% | **Yes** |
| 4. More wrong than the rule: trust every pass | 2 points more | 17.1 [15.0, 19.2] | 16.8 [14.9, 18.8] | 17.5 [15.4, 19.6] | **Yes** |
| 4. ... the simplest fix | 2 points more | 5.1 [3.3, 7.0] | 6.1 [3.9, 8.2] | 4.3 [1.9, 6.8] | **Yes** |
| 4. ... a few real trials | 2 points more | 4.8 [2.5, 7.1] | 5.3 [2.9, 7.5] | 4.8 [2.3, 7.2] | **Yes** |
| 4. ... the job alone | 2 points more | 19.8 [15.5, 24.1] | 20.3 [16.0, 24.6] | 19.7 [15.1, 24.2] | **Yes** |

The plan had called some of these easy in advance: 1, 2, "trust every pass" and "the job alone". The three models share recordings and test cases, so they are not three separate proofs.

![Which approvals can you believe?](results/charts/round1_methods.png)

**Three things make this win smaller than it looks.** The first was worked out afterwards, and so was the second, except for the 40% numbers. Those and the third were planned.

**1. The rule beats the simplest fix because it may leave out kinds of jobs.** Neither half of the rule keeps the promise alone:

| Trust a pass if | Wrong (3 models) | Share of the passes | Promise kept? |
|---|---|---|---|
| always | 24.1, 23.3, 23.7% | 100% | No |
| it ends within 20 mm | 15.9, 14.8, 14.6% | 64 to 65% | No |
| no ball and no wall (model 3: no T-shape either) | 15.5, 14.6, 14.5% | 65 to 75% | No |
| within 20 mm and no ball (model 3: no T-shape either) | 9.4, 8.5, 8.7% | 48 to 55% | Yes |
| **the rule:** within 20 mm, no ball, no wall | 7.0, 6.5, 6.2% | 43 to 49% | **Yes** |
| all 12 imagined runs pass, no ball, no wall | 4.1, 3.8, 4.0% | 19 to 26% | Yes, but it accepts less than a third |
| no ball and no wall, without the world model | 46.7, 46.7, 45.8% | - | No |

If the simplest fix may leave out the same jobs, it becomes the rule itself: the passes that end closest to the goal. Then there is no win left, and by the plan's marks that would have been "fails". Five real trials of each program with the same help come within 2 to 3 points of the rule. If they also use the number of imagined runs that passed, they are as good. So the rule is not clever. It puts two plain things together: end well inside the goal, and leave out a few kinds of jobs, above all balls.

**2. Much of the win over the job alone comes from bad programs.** Among programs that pass at least 40% of their jobs in the model, the job alone has 13 to 16% wrong and the rule about 5%. Among those that pass at least 80%, it is 5 to 7% against 2 to 3%. Also, the job alone may not see the model's pass. If it may, it has 14 to 16% wrong. The mark would be met in each case.

**3. It depends on how much the programs differ.** In my first simulated world the programs were much alike, and the job alone beat the rule. Then I compared that world with real robot data, saw that real programs differ more, and changed it. That was before the plan was frozen, but it turned a loss into a win. On 96 programs of the first kind the rule still keeps its promise (6.3, 6.8, 6.7% wrong). But the job alone does as well (6.9, 6.6, 5.3%). As the main test, that would have been "fails".

**Where the rule is weak (afterwards).** The 10% is an average over good and bad spots:

| Accepted passes in round 1 | Wrong |
|---|---|
| Bars | 10 to 13% |
| All other kinds of object | 3 to 8% |
| Ending 16 to 20 mm from the goal | 13 to 14% |
| Ending within 12 mm | 1 to 2% |

The cases that confirmed the rule had already shown this, for bars even more strongly (17 to 19% wrong). My method only looked at the average.

## Round 2

### 2a. When the promise is most likely to break, in simulation

The same locked rules, once on each new set. The numbers are in the big table above.

![Does the promise hold?](results/charts/promise.png)

- **Objects outside the recordings:** missed by 2 to 4 points. That was a bit lucky. There is chance in the imagined runs, and with ten other sets of random numbers 11.7 to 14.5% were wrong. In five of the ten the promise would have counted as broken. The verdict would be the same. (Afterwards.)
- **Programs tuned in the model:** missed by up to 4 points. Here the kind of job matters more than the program, so the job alone does as well as the rule. Bars were the worst spot again, with 23 to 32% wrong. (Bars: afterwards.)
- **Programs with a fault:** broken. Ten programs that take the object for much smaller than it is make almost half of the mistakes. Very shaky programs did no harm, as the rule accepted none of their cases. (Afterwards.)
- **The simulator needs only a very simple rule.** If you trust a case when all 12 of its runs pass, it keeps the 10% promise on every set, faulty programs included (2.3 to 5.3% wrong). It then accepts more cases than the rule in round 1 and outside, about as many on tuned programs, and fewer on faulty ones. If you trust it when more than half of its runs pass, it mostly doesn't keep the promise. (Afterwards.)

**Single programs.** Counted are programs with at least 5 accepted passes. They have only about 8 each, so one bad job is enough to get above 10%. Chance alone would give as many on tuned programs, and even more on the other sets. (Afterwards.) To judge a single program you need many more jobs.

| | Ordinary | Objects outside | Tuned | With a fault |
|---|---|---|---|---|
| Programs with more than 10% wrong | 9 to 14% | 27 to 44% | 43 to 65% | 63 to 72% |
| Worst single program | 29% wrong | 59% | 39% | 78% |

### 2b. Real robots

[TwinTrial](https://huggingface.co/datasets/Robbyant-Research/TwinTrial-Franka419) has 419 real trials of 3 robot programs on 7 tasks. Five video world models imagined the same trials, and together they said "pass" 402 times. For each task in turn, a rule was made from the other six tasks and tried on this one. These are other rules than in the simulation, because other facts are known here.

**Too weak to say.** The rules accepted 158 passes, and 20% of them were wrong. They rejected 244, and 32% of those were wrong. But some tasks are easier than others. Compared only within the same task, the gap is 16 points. Its interval goes from -8 to +40, so there may be no gap at all.

- **The gap may come from one good program.** I shuffled the real outcomes between trials of the same task and program. That removes everything the rule could know beyond those two. A third of the shuffles still did as well as the real data. The gap was still 14 points on average. (The 14 points: afterwards.)
- **Trusting only that good program does better:** 189 passes, 12% wrong inside and 41% outside. (Afterwards.)
- **It rests on three tasks.** On the other four the rules rejected every pass, also on one where 43 of 46 were right.
- **It is no evidence against the idea either.** Six of the seven rules use the share of imagined runs that pass. In a rehearsal with made-up data, this step found a real effect of that kind in only 1 of 10 cases.

Four other ways to pick 158 passes had fewer wrong ones than the rules' 20%: 5 real trials of the same program and task (13%), the program's real record on other tasks (15%), the share of imagined runs that pass (16%) and the AI judge's own score (19%). These differences are uncertain.

![On real robots](results/charts/round2b_real.png)

## Independent check

Four AI agents checked the work, three of them with their own code. Then three more read this page: one checked every sentence against the files, one attacked its framing, and one read it as an outsider. They are the same kind of AI that ran the test, so this is no outside review.

**The numbers and the verdict stand.**

- **Worked out again from the raw files:** every count, share, mark and the verdict came out the same. Five other ways to compute the intervals change no mark.
- **Run again:** 27,000 simulated "real" runs and all imagined runs gave the stored outcomes. With fresh random numbers the error rates moved by about 1 point at most. No world model was trained again in full.
- **Leaks:** none found. No program or job of a test set was used before.
- **Real robots:** the numbers came out the same. About 30 other choices of how to make the rules were tried, and none gives a clear answer.

**What they changed:** the first version of this page was too kind to the rule. It said only deep in the text how much depends on leaving out balls and walls, and on how much the programs differ. It didn't say that the first of these alone would have turned the verdict into "fails". In two places it was too harsh on world models: it said the simulator won "everywhere", and that nothing gave a warning. Two fresh agents then checked the new version.

**The strongest doubt that is left:** a safety assessor gets one program from one maker, not 160 from the same source as those that confirmed the rule.

`code/afterwards.py` works out the numbers marked "afterwards". Most can be made again from the files in `results/`. The ten other sets of random numbers, the range check and the real-robot numbers also need the big files, which are not here.

## What this does not show

- **It is one simulated job, and an easy one.** Two real runs of the same case agree 87% of the time here, and only 71% in TwinTrial.
- **"Reality" is a simulator too.** The world model learned from its recordings, and the ordinary simulator shares its physics engine. In a real lab both would do worse, and we can't say which one more.
- **The programs are hand-made controllers** that differ in settings, not learned ones. They got the object's place, not a picture.
- **Round 2b tests the world model and an AI judge together,** on 7 tasks in one lab.

More limits are in the [plan](PLAN.md#limits-known-before-the-start).

## Changed after the plan was frozen

No pass mark, rule or model changed, and every mark comes from the one planned scoring. Charts were changed, and one script was added for the numbers marked "afterwards". The [plan's log](PLAN.md#changes-after-this-was-frozen) has the times.
