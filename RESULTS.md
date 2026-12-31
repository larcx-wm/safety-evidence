# Results: When can you trust a world model's "pass"?

Verdict: mixed

**Why:** a trust rule can be written down in advance, and it kept its promise on new robot programs of the usual kind. It missed the promise on all three harder sets. On real robots the test was too weak to say anything. And an ordinary simulator, set up by hand, did better everywhere without any world model.

Rounds 1 and 2a happened **in simulation**. Round 2b uses real robot trials that others published. The [plan](PLAN.md) was frozen and the rules were locked in public before any test case was made. Each test set was opened once.

## In short

**The rule in words:** trust a pass if

1. the middle one of 12 imagined runs ends at most **20 mm** from the goal (the job itself allows 35 mm),
2. there is **no wall**, and
3. the object is **not a ball**.

Three world models were trained, and each got its own rule. The first two got this one. The third also leaves out T-shapes.

**The promise:** at most 10% of the passes it accepts are wrong. "Wrong" means: passed in the model, fails for real.

| New cases | Wrong among accepted passes (3 world models) | Wrong among rejected passes | Promise |
|---|---|---|---|
| **Round 1:** ordinary new programs | 7.0%, 6.5%, 6.2% | 37 to 41% | **Kept** |
| **Round 2a:** objects outside the recordings | 11.7%, 13.8%, 11.8% | 42 to 47% | **Missed.** Clearly so for one model of three |
| Programs tuned in the world model | 10.3%, 13.9%, 10.6% | 39 to 45% | **Missed.** Clearly so for one model of three |
| Programs with a fault | 22.4%, 23.6%, 17.9% | 47 to 48% | **Broken.** Clearly so for all three |

The plan calls the two middle sets "unclear", because only one model is clearly above 10%. But all six numbers are above it.

**Real robots:** too weak to say. More under [round 2b](#2b-real-robots).

**What did better than the rule,** with the same number of approvals:

| Way | Needs a world model? | Where it did better |
|---|---|---|
| **An ordinary simulator, set up by hand** | **No** | On every simulated set, clearly, for all three models: 2.5% wrong in round 1. It has it easy here, because it uses the same physics engine as our "reality" |
| A predictor that reads the job and the program's ten settings | No | In round 1 (2.9 to 4.6%), outside and tuned. Clearly for two or three of the three models. Not on faulty programs. Real learned programs have no such settings |
| The job alone | No | On tuned programs a little better for two models of three, never clearly. The same if each program also gets 5 real runs |
| A black box on the same facts, plus three more about the job | Yes | A little on every set, clearly for one to three models. With 5 real runs of each program: clearly on every set |
| A few real trials of each program, plus the model | Yes | On faulty programs a little better for two models of three, not clearly |
| On real robots: 5 real trials, the program's real record on other tasks, the share of imagined runs that pass, or the judge's score | Yes, they pick among its passes | 13%, 15%, 16% and 19% wrong, against 20% for the rules. These differences are uncertain |

![Do you need the world model?](results/charts/who_wins.png)

## What this means

- **Writing down where not to trust works, on average.** On every simulated set the accepted passes were wrong far less often than the rejected ones.
- **The promise doesn't travel.** It belongs to the kind of programs that confirmed it. When the objects or the programs changed, it was off. **And nothing gave a warning:** among the accepted passes, the model's own sign for "this looks unusual" could not tell faulty programs from ordinary ones. It was a coin toss.
- **It is an average, not a promise for one program.** Even in round 1, about 1 in 10 programs had more than 10% wrong. Among tuned programs, which is what a maker would hand in, it was about half.
- **First ask if an ordinary simulator can do the job.** The world model is only worth it where that can't be built. This test can't say how often that is.

## Round 1

160 new programs on 16 new jobs each. All 2,560 cases were really run 20 times (in simulation). Every mark had to be met by all three world models.

| Mark | World model 1 | 2 | 3 | Passed? |
|---|---|---|---|---|
| 1. Real: rejected passes are wrong more often, in points | +33.7 [30.2, 37.2] | +32.7 [29.3, 36.2] | +30.4 [27.1, 33.7] | **Yes** |
| 2. Kept: accepted passes that are wrong | 7.0% [5.3, 9.0] | 6.5% [4.9, 8.4] | 6.2% [4.6, 8.2] | **Yes** |
| 3. Not empty: share of the passes it accepts | 49% | 49% | 43% | **Yes** |
| 4. Useful: at the same number of approvals, how many more are wrong with | | | | |
| - trust every pass | +17.1 [15.0, 19.2] | +16.8 [14.9, 18.8] | +17.5 [15.4, 19.6] | **Yes** |
| - the simplest fix | +5.1 [3.3, 7.0] | +6.1 [3.9, 8.2] | +4.3 [1.9, 6.8] | **Yes** |
| - a few real trials | +4.8 [2.5, 7.1] | +5.3 [2.9, 7.5] | +4.8 [2.3, 7.2] | **Yes** |
| - the job alone | +19.8 [15.5, 24.1] | +20.3 [16.0, 24.6] | +19.7 [15.1, 24.2] | **Yes** |

Brackets are 95% intervals. The rule approves 22 to 26% of all cases. For the rest you still have to test for real.

![Which approvals can you believe?](results/charts/round1_methods.png)

**Three things make this win smaller than it looks.** All were worked out afterwards.

**1. Much of it comes from "no balls, no walls".** Neither half of the rule keeps the promise alone:

| Trust a pass if | Wrong (3 models) | Share of the passes | Promise kept? |
|---|---|---|---|
| always | 24.1, 23.3, 23.7% | 100% | No |
| it ends within 20 mm | 15.9, 14.8, 14.6% | 64 to 65% | No |
| no ball, no wall (model 3: no T-shape either) | 15.5, 14.6, 14.5% | 65 to 75% | No |
| **the rule: both** | 7.0, 6.5, 6.2% | 43 to 49% | **Yes** |
| all 12 imagined runs pass, no ball, no wall | 4.1, 3.8, 4.0% | 19 to 26% | Yes, but it accepts less than a third |
| no ball, no wall, and no world model at all | 46.7, 46.7, 45.8% | - | No |

The simplest fix was not allowed to leave out balls and walls. If it is, "closest to the goal" *is* the rule. With the same help, 5 real trials per program come within 2 to 3 points of it, and 5 real trials plus the model's count are as good. So the finding is not a clever rule. It is which two kinds of job to avoid.

**2. The job alone was not allowed to see the model's pass.** If it may only pick among the passes, it has 14 to 16% wrong instead of 26 to 27%. The mark would still be met.

**3. It depends on how different the programs are.** In the first version of the simulated world the job alone beat the rule. I then compared that world with real robot data and made the programs differ more, before the plan was frozen. So the plan asked for a run on 96 programs of the first kind too. There the promise holds as well (6.3, 6.8, 6.7% wrong). But the job alone does as well as the rule (6.9, 6.6, 5.3%), and by the plan's own marks that would have been "fails".

**Where the rule is weak.** The 10% is an average over good and bad spots:

| Accepted passes in round 1 | Wrong |
|---|---|
| Bars | 10 to 13% |
| All other kinds of object | 3 to 8% |
| Ending 16 to 20 mm from the goal | 13 to 14% |
| Ending within 12 mm | 1 to 2% |

The pairs that confirmed the rule had already shown the weak spots, for bars even more strongly (17 to 19% wrong). My recipe only checked the average.

## Round 2

### 2a. When the promise is most likely to break, in simulation

The same locked rules, once on each new set. Share of approved cases that really fail, lowest to highest of the three world models:

| | Ordinary (round 1) | Objects outside | Tuned in the model | With a fault | First kind, not a mark |
|---|---|---|---|---|---|
| **The rule** | **6.2 to 7.0%** | **11.7 to 13.8%** | **10.3 to 13.9%** | **17.9 to 23.6%** | **6.3 to 6.8%** |
| Trust every pass | 23.3 to 24.1% | 30.8 to 32.2% | 25.1 to 29.0% | 36.8 to 37.3% | 17.7 to 18.7% |
| The simplest fix | 10.5 to 12.5% | 16.8 to 19.8% | 15.8 to 17.5% | 21.6 to 24.4% | 11.3 to 11.9% |
| A few real trials | 11.0 to 11.8% | 17.5 to 19.8% | 16.9 to 20.6% | 19.6 to 22.0% | 11.3 to 12.4% |
| The job alone | 25.9 to 26.8% | 28.8 to 31.6% | 10.4 to 13.5% | 44.2 to 48.5% | 5.3 to 6.9% |
| The job + 5 real runs | 9.9 to 11.7% | 18.8 to 22.5% | 9.8 to 13.6% | 23.5 to 27.2% | 3.7 to 5.8% |
| The job + the program's settings | 2.9 to 4.6% | 7.6 to 9.3% | 4.6 to 8.6% | 25.2 to 27.4% | 2.1 to 3.0% |
| Ordinary simulator, set up by hand | 2.5% | 5.3% | 2.6 to 5.2% | 4.1 to 6.1% | 2.3% |
| Black box on the same facts | 3.6 to 6.2% | 8.8 to 12.1% | 5.9 to 7.5% | 15.4 to 18.8% | 3.4 to 4.8% |

![Does the promise hold?](results/charts/promise.png)

- **Objects outside the recordings:** missed, by 2 to 4 points. The draw I got was a lucky one. The imagined runs contain random shakiness, and with ten other draws 11.7 to 14.5% were wrong. In half of those draws the plan would have called the promise "broken" here instead of "unclear". The verdict would be the same. (Afterwards.)
- **Tuned programs:** missed, by up to 4 points. Here the kind of job matters more than the program, so a predictor that only looks at the job does as well as the rule. Bars were the worst spot again (23 to 32% wrong).
- **Faulty programs:** broken. Ten programs that think the object is much too small make up almost half of the mistakes. The very shaky programs did no harm: the rule accepted none of their cases.
- **The simulator needs no trust rule.** If you simply trust a case when all 12 of its runs pass, it keeps the 10% promise on every set, faulty programs included (2.3 to 5.3% wrong), and approves about as many cases as the rule, fewer only on faulty programs. (Afterwards.)

**How often single programs break the promise.** Share of programs with more than 10% wrong, among those with at least 5 accepted passes:

| | Ordinary | Objects outside | Tuned | With a fault |
|---|---|---|---|---|
| More than 10% wrong | 9 to 14% | 27 to 44% | 43 to 65% | 63 to 72% |
| Worst single program | 29% wrong | 59% | 39% | 78% |

### 2b. Real robots

[TwinTrial](https://huggingface.co/datasets/Robbyant-Research/TwinTrial-Franka419) has 419 real trials of 3 robot programs on 7 tasks. Five video world models imagined the same trials and said "pass" 402 times. For each task in turn, a rule was made from the other six tasks and tried on this one. These are other rules than in the simulation, because other facts are known here.

**Too weak to say.** The rules accepted 158 passes, and 20% of them were wrong. Of the passes they rejected, 32% were wrong. Within the same task the gap is 16 points, with an interval from -8 to +40.

**Don't read that as a good sign:**
- **Shuffled outcomes give nearly the same gap.** If the real outcomes are shuffled among trials of the same task and program, the gap is still 14 points on average, and a third of the shuffles do as well as the real data. So most of the gap only says that one of the three programs is better.
- **Trusting only that best program does better.** 189 passes, 12% wrong inside and 41% outside. (Afterwards.)
- **It rests on three tasks.** On the other four the rules rejected every pass, also on one where 43 of 46 were right.

It is no evidence against the idea either. These rules mostly use the share of imagined runs that pass. By the plan's own rehearsal, this step would find a real effect of that kind in only 1 of 10 cases.

![On real robots](results/charts/round2b_real.png)

## Independent check

Four AI agents checked the work separately with their own code. They are the same kind of AI that ran the test, so this is no outside review.

**The numbers and the verdict stand.**

- **Worked out again from the raw files:** every count, share, mark and the verdict came out the same. Five other ways to compute the intervals change no mark.
- **Run again:** 27,000 simulated "real" runs gave the same outcome as stored, and all imagined runs came out the same to the last digit. With fresh random numbers the error rates moved by about 1 point at most.
- **Leaks:** none found. No program or job of a test set was used before.
- **Real robots:** all numbers of round 2b came out the same. About 30 other choices of the rule recipe were tried. None gives "agrees" or "disagrees".

**What they changed on this page:** the first summary was too kind. It hid that the lead over the simplest fix comes from leaving out balls and walls, that "unclear" means above 10% for all three models, that the real-robot gap is mostly one better program, and that the pairs had shown the weak spots before the rule was locked. It was also too harsh in one place: the world model does real work. Without it, "no ball, no wall" alone is 46 to 47% wrong instead of 6 to 7%.

**The strongest doubt that is left:** a safety assessor gets one program from one maker, not 160 from the same source as those that confirmed the rule. For that single program the promise says little, and nothing in the method warns when it no longer applies.

`code/afterwards.py` works out the numbers marked "afterwards" from the files in `results/`.

## What this does not show

- **It is one simulated job and a small world model.** Two real runs of the same case agree 87% of the time here, but only 71% in TwinTrial. So a 10% promise may be out of reach on real robots.
- **"Reality" is a simulator too.** The world model learned from recordings of the same simulator, and the ordinary simulator uses the same physics engine. With a real lab both would do worse, and we can't say which one more.
- **It was expensive.** The rule needed 3,360 real runs to be confirmed, 4,000 to be suggested, and the world model had learned from 9,000 more. A few real trials of each program cost 800 in round 1. After the first purchase the rule costs no more real runs, as long as the promise still applies.
- **The programs are hand-made controllers** that differ in settings, not learned ones. They got the object's place, not a picture.
- **Round 2b tests the world model and an AI judge together,** on 7 tasks in one lab.
- **Nobody was asked** if a safety assessor would accept such a rule or pay for it.

More limits are in the [plan](PLAN.md#limits-known-before-the-start).

## Changed after the plan was frozen

No pass mark, rule or model changed, and nothing was scored twice. Charts were relabelled, and one script was added for the numbers marked "afterwards". The plan's log has the times.
