# What was found: When can you trust a world model's "pass"?

## Update, 31 December 2026: searched again before the test

Five AI agents searched and a sixth tried to prove them wrong. arxiv.org could not be opened from here, so several papers were read as text copies on huggingface.co, and some only as search summaries. Those are marked.

**Has anyone done it? Nearly, and closer than on 28 December.** Nobody was found who writes a trust rule for a world model's verdicts, locks it, and checks it on unseen pairs of real and imagined runs. That is weak proof that nobody has. The gap is narrow.

| Work | What it did | What it leaves open |
|---|---|---|
| [TwinTrial, "Correlation Is Not Agreement"](https://huggingface.co/papers/2612.26425.md), December 2026 | 419 real robot trials, each paired with verdicts from five world models. Closed-loop verdicts match reality 48 to 52% of the time, while two real trials of the same case match 71% of the time. A trust score fitted on other tasks helps a little for some models. **The data is open:** [TwinTrial-Franka419](https://huggingface.co/datasets/Robbyant-Research/TwinTrial-Franka419), CC BY 4.0 | A rule written down in advance, how often a *pass* is right, a comparison with a few real trials, a locked test |
| [Validate the Dream](https://huggingface.co/papers/2607.07196.md), July 2026 | Its top level is almost this idea: inside declared conditions, show that imagined outcomes match real ones | The authors did not do that level |
| [WorldSimProbe](https://huggingface.co/papers/2608.09298.md), August 2026 | Accuracy is local: good for usual motions, poor for contact and unusual motions | The truth is a simulator, and it has no pass or fail rule |
| [WALL-SS](https://huggingface.co/papers/2608.26239.md), August 2026 | 600 matched pairs. 45 of 332 real failures looked like successes, mostly at contact and insertion | The weak spots were found afterwards, by the maker |
| [SC3-Eval](https://huggingface.co/papers/2606.18610.md), June 2026 | Stops an imagined run when it drifts from the commanded motion | Only reports how well robot programs are ranked |
| [GE-Sim 2.0](https://huggingface.co/papers/2605.27491.md), May 2026 | 120 real runs, closed loop. 44 of 57 passes of its best version were right | No table of single runs is public |
| [Calibrated for Which Policy?](https://arxiv.org/pdf/2610.35877), October 2026 (search summary only) | A 90% promise covered only about 55% when the robot program changed | It is about predicted states, not pass or fail |
| [HALT](https://neurips.cc/virtual/2026/166141), 2026 (search summary only) | Says for how many steps a world model can be trusted, with a guarantee | It guarantees prediction error in simulation, not that a pass means a real pass |

**Rivals that turned out to be strong**
- **The robot program's own real record.** In TwinTrial it predicts 74% of single outcomes on other tasks, and so does one real trial of the same case. The world models match reality 48 to 52% of the time.
- **Splitting the error by verdict.** A pass is right far more often than a fail.
- **Correcting an average with a few real trials** ([SureSim](https://arxiv.org/abs/2510.04354), and [prediction-powered inference](https://github.com/aangelopoulos/ppi_py)) is weak when the model tracks reality badly. It gives an average, not which verdicts to trust.

**Corrections to what stands below**
- GigaWorld-1's "324,000 rollouts" are short pieces, 20 to 30 per full run. Its paired outcomes are not public.
- WorldOracle's data is public, but it holds no world model outcomes, and only 12 runs by a robot program with a known result.
- So the draft plan's two data sets can't be used. TwinTrial can.

**Traps in TwinTrial** (found by the sixth agent)
- Only 7 tasks, 3 robot programs and one lab. Half of 7 tasks is too few for an honest interval.
- Its open-loop verdicts replay the motion measured in the real run. They can't exist before the real run, so only the closed-loop verdicts count here.
- The verdict comes from the world model plus an AI judge that watches the imagined video. A rule tested there covers both together.
- Its totals are published. Agents working here saw the totals per model and the real success rates, but no split of the errors by condition.

---

*Below: the first search, 28 December 2026, unchanged.*

From the sweep on 28 December 2026. AI agents did the searching and judging, and nobody was interviewed. Only a few of these sources were reopened by hand, so check one before you quote it.

**Verdict:** Research question, not a business, 2 out of 5. How sure: medium.

## The version worth testing
A test method, not a company yet: for one interactive world model and one narrow kind of robot task, work out in advance the conditions under which 'passed in the model' reliably means 'passed in reality', then check that claim on paired real runs the model's owner has not seen. The output is a short statement of what the model's verdicts may and may not be used for, with error rates and every run counted, including failures.

## Closest company or paper
SafeWorld is the closest company. It sells robot safety testing in simulation and says it is developing ways to show its results are credible by calibrating against real-world performance (https://www.webwire.com/ViewPressRel.asp?aId=364886). The difference: it runs on NVIDIA's ordinary Isaac simulators, the release does not mention world models, and the credibility work is unfinished. The closest paper is the July 2026 'Validate the Dream' paper (https://arxiv.org/abs/2607.07196). It sets out five levels a world model must pass before its verdicts count, but it only measured the lower levels, on two driving models, and did not show that verdicts carry over to reality.

## Who might pay
Nobody confirmed. The likeliest future payers are safety assessors who lack world-model skills, second-tier self-driving firms that already face outside assessors, and small firms selling world-model test environments for robots. I found no public request, tender or contract from any of them. The large self-driving firms have the need but the evidence shows them doing the work in-house.

## Biggest risk
No outside buyer appears. Under UN Regulation 185 the manufacturer must prove its simulator and the approval authority or its technical service decides if it is suitable, so a start-up has no required role. Zoox is hiring its own lead for this job, and Wayve and Waabi check their own simulators. Everyone else can use an ordinary simulator that has already been certified, plus real tests.

## The judge's reasons
All three attacks wound the idea, and together they remove the business case but not the open question.

WHAT IS REAL: The July 2026 paper says every existing credibility procedure assumes a physics-based simulator and that none has been applied to a generative world model. My searches found no outside service that states when a world model's verdicts count. That is weak evidence of absence, but it matches what the skeptics found.

WHAT FAILS IN THE ORIGINAL IDEA:
1. The proof file for cars already has a public checklist and a named judge. I opened UN Regulation 185. It requires evidence that simulator results correlate with physical tests, that untested valid inputs do not cause unrealistic behaviour, and that random variation is measured. The authority or its technical service then documents whether each simulator is suitable. The text does not mention machine learning or neural models, but it applies to 'each simulation toolchain'. It is not yet in force; the date shown is January 2027, to be confirmed.
2. 'Proof the tests were run' is weak as a main selling point. The authority may ask to see the simulator run, must audit the information and may require more tests. I found no clause that directly requires failed runs to be reported, so that small gap remains.
3. The need is real but handled in-house. The Zoox advert describes almost this exact job, at $208,000 to $287,000 base salary. Avride's advert shows that outside assessors do review whole safety cases, but it says nothing about paying for a simulator check.
4. The US proposal that would have required an outside safety-case report was withdrawn. The notice says likely participation was minimal and that there was no established group of experienced assessors. That second point could be an opening, but it is not demand.

WHERE THE SKEPTICS DISAGREED: The 'simpler' attack says ordinary simulators beat world models. I do not think that is settled. In the PolaRiS study the Ctrl-World video model clearly mis-ranked policies, but the newer SC3-Eval reports a 0.929 correlation, and an ordinary simulator, SIMPLER, scored only 0.402 in another team's test. These are different tests, and SC3-Eval and PolaRiS are judged by their own authors. The fair reading is that every simulator needs checking for each use. That supports the research question, not a purchase.

WHY NOT 'WORTH TESTING': that needs a believable kind of buyer, and none has asked in public. WHY NOT 'DROP': the higher levels of proof are undemonstrated, and public paired data makes a cheap study possible.

WHAT WOULD RAISE IT: an assessor or authority saying it cannot judge a generative simulator, a paid contract for such a check, or an approval delayed over one. A November 2026 review also says an EU route for outside review of some machine-learning safety parts in machinery starts on 20 January 2027; I did not check whether it would create demand here.

NOT CHECKED: the full ISO/PAS 34506 text, UN Regulation 171, TÜV SÜD's own requirement list, and whether the public datasets have the fields the test needs. One secondary page on Xpeng and the UN rules blocked access and was not used. All 3 of my searches were used and none was refused.

## The three attacks
### It isn't new: wounds it

Every part of this idea is already being built by someone. I found no single source that has the whole thing, so this is a wound and not a kill.

1. SafeWorld is the closest company, and the earlier rounds missed it. It left stealth on 5 October 2026 with $12.2M in seed money. It sells robot safety testing in simulation, maps tests to requirements, and one of its lead investors calls it 'independent safety infrastructure'. It says it is running early pilots with carmakers, warehouse automation firms and medical device makers. Its 1 December 2026 press release says it produces safety evidence from hundreds of thousands of simulated tests. The same release says it is 'developing methods to establish the credibility of simulation results' by calibrating against real-world performance, and that it is exploring alignment with NVIDIA Halos. That is this idea's core promise, funded and in front of buyers. The gap is that it runs on NVIDIA Isaac Sim and Isaac Lab, and I saw no mention of world models. The credibility work is described as in development, not finished.

2. 51Sim has presented the learned-simulator half for cars. At the ASAM conference on 5 November 2026 it was scheduled to present a method combining neural reconstruction with generative simulation, plus a quantitative credibility framework aligned with UN R171. This weakens the claim that nobody addresses credibility for learned simulators under the rules. I read only the abstract. It shows no outside assessor, product or price, and does not say 'world model'.

3. NVIDIA is the big player most likely to absorb the car market. Halos SAFE sets out five kinds of credibility evidence, including matching simulation to real reference data, measuring uncertainty, and a final statement of whether a tool is suitable for a defined claim. It plans one overall credibility manual plus manuals for individual elements. The same brief says its most advanced simulators use neural reconstruction, and that it uses Cosmos Transfer to vary weather. My inference, not NVIDIA's statement, is that those manuals will have to cover learned parts.

4. Outside scoring of world models against reality is already live. WorldOracle opened on 16 October 2026. It compares a model's predicted video with the paired real robot run, includes failed attempts, accepts closed models, requires every listed episode, bans filtering by success, and records a checksum of each upload. It is a research leaderboard on fixed tasks, not a safety file. It is also not fully independent, because NVIDIA researchers co-wrote it and NVIDIA's Cosmos 3 is ranked on it.

5. The method is already public. The July 2026 admissibility paper gives a five-level ladder for when a world model's verdicts count as evidence, so the framework itself is not something to own.

What stops this being a kill: that paper also says every existing procedure assumes a physics-based simulator and that none has been applied to a generative world model. I found nobody selling an outside statement of the uses for which an interactive world model's pass or fail results count.

### A simpler fix works: wounds it

For cars, the plain fix is already written into the rules, and it covers both halves of the idea.

1. THE PROOF FILE AND THE OUTSIDE CHECK
- I opened the text of UN Regulation 185, which round 2 had not read. Section 7.2.1 tells the maker what to show for "each simulation toolchain", with no limit to physics-based ones.
- The list includes: scope and limits; results that correlate with physical tests, using suitable statistics; no unrealistic behaviour on valid inputs that were not tested; input space explored; output variation measured for random (stochastic) models; deterministic re-runs, or evidence that their absence is acceptable.
- Paragraph 8.2.1 then makes the approval authority or its technical service decide and record whether each toolchain is suitable. So a public checklist exists, and a named outside assessor already gives the verdict the idea wants to sell.

2. PROOF THE TESTS WERE RUN
- Under 8.2.1.2.2 the authority may make the maker run the toolchain and generate results in front of it.
- Under 8.2.1.2.3 it audits the information and may require more tests.
- Each output record must be traceable to its inputs. Vehicle confirmatory testing must include track and real-world tests, though track may be dropped if road evidence is enough.
- The older EU rule 2022/1426 says approval testing may not rest on simulation alone, that simulation is not a substitute for the listed physical tests, and that the toolchain version used must be stored.
- A signed log adds little to being watched and re-tested.

3. A PLAINER SIMULATOR DID BETTER IN THE ONE DIRECT COMPARISON I FOUND
- PolaRiS (physics engine plus scanned scenes) averaged r = 0.90 against real robots over six scenes, worst scene 0.81. In the same study the Ctrl-World video model often hallucinated during object contact and clearly mis-ranked policies.
- Ctrl-World's own table shows one policy closing a laptop in 70% of real trials and 5% of imagined ones.
- In driving, the WorldLens benchmark found every world model it tested collapsed in closed-loop use.
- A team can buy an ordinary platform that TUV SUD has already assessed, and keep the world model for training and for finding problems.

4. A SIMPLE STATISTICAL FIX EXISTS
- SureSim pairs a few real trials with many simulated ones and gives valid confidence ranges even when the simulator is biased. It saved 20-25% of hardware trials, and correctly gave no benefit when the simulator was too poor.
- Waabi has published a paired real-versus-simulated trajectory test that it says also works on black-box neural simulators.

WHY THIS IS NOT A KILL
- Newer world models are much better at ranking robot policies: SC3-Eval reports r = 0.929 over seven policies (self-reported, short tabletop tasks), and in its test even Ctrl-World scored 0.83-0.88.
- Ordinary simulators can fail too: a Tsinghua team measured SIMPLER at only 0.402 on newer policies.
- Wayve already uses its world model for safety validation and says road testing alone is not enough, so for such a maker "use an ordinary simulator" is not a real answer.
- The rule says what must be shown, not how to show it for a generative model. The July 2026 admissibility paper says no existing procedure has been applied to one.
- A rule that demands a file can also create demand for help writing it.

### Nobody would pay: wounds it

The firms with this problem are few and rich, and the pages I read show them doing the job themselves. The outside sign-off is already sold by someone else.

1. THE EXACT JOB IS BEING STAFFED IN-HOUSE. Zoox has an open advert for a simulation verification and validation lead at $208,000 to $287,000 a year. The hire must show how closely the simulator matches reality, write the validation reports, and say when and where simulated miles can support safety clearance. Generative scene synthesis is listed as a bonus skill. That is almost word for word the proof file this idea sells. Wayve says it is building the credibility of its GAIA world model as a validation tool itself. Waabi measures and publishes its own simulator realism. Waymo had several 'Simulation Realism' roles open, and Nuro had a verification role covering simulation realism that feeds its safety case.

2. FEW BUYERS. In California, 4 firms hold deployment permits (Mercedes-Benz, Nuro, Waymo, Zoox), 6 hold driverless-testing permits and 25 hold with-driver permits. Only some use a world model for testing, and fewer would count its results as formal proof. My estimate, not a sourced count: roughly 5 to 15 plausible driving buyers worldwide, with the best funded already doing the work. For robots, one investigation found only 7 of 27 world builders had published any comparison of simulated and real task results. I found no robot maker asking for this service.

3. NO RULE GIVES A START-UP A PAID ROLE. The EU's 2022 rule for fully automated vehicles puts the work of proving the simulator on the manufacturer and the review on the approval authority. In the US, the regulator withdrew in June 2026 the voluntary programme that would have required a third-party safety-case report. Its notice says industry expected very low participation and that costs could outweigh benefits. The new ISO/PAS 34506 method is a specification that makers, technical services and authorities can apply themselves.

4. OUTSIDE CHECKING THAT DOES GET BOUGHT GOES TO ESTABLISHED NAMES. Aurora and Torc used Edge Case Research. Applied Intuition used TÜV SÜD, then marketed the result as sparing its customers from proving the simulator themselves. NVIDIA plans a credibility manual for its own safety-evaluation framework and runs an inspection lab that Agility is joining. Edge Case's product already takes in simulation results and produces traceable evidence.

5. WEAK SALES SIGNS NEARBY. Provael, the closest small vendor, states that no subscription has been sold and that all 3 founding and all 3 early-rate places were open on 9 December 2026. Its entry report costs only $1,950. Foretellix, which had raised $135 million for driving-safety testing tools, cut about 18% of staff in January 2026, though it blamed efficiency and AI tools, not weak demand. Edge Case now also lists US government contract vehicles and defence, space, and oil and gas as markets, so driving alone may not be its whole business.

WHY THIS IS NOT A KILL. Some firms do pay outsiders. Avride's advert says third-party assessors review its safety case at each deployment gate, Aurora commissioned a three-month outside review, and Torc did something similar. The Zoox advert also proves the pain is real and budgeted. The US regulator noted there was no established group of experienced assessors, which can be read as an opening. I found no company that sold this exact service and closed. What fails is 'we build your proof file'. What stays unproven is 'we are the outside check on a world model', for which I found no buyer, price or tender.


## Sources
- https://eur-lex.europa.eu/eli/reg/2026/2601: UN Regulation 185. Section 7.2.1 makes the manufacturer prove each simulation toolchain, including correlation with physical tests (7.2.1.14.2), no unrealistic behaviour on untested valid inputs (7.2.1.10.1) and measured variance for stochastic models (7.2.1.3.6.5). Section 8.2.1 makes the approval authority or its technical service audit this and document suitability. Confirmatory testing must include real-world testing; track testing can be omitted in some cases. A word search found no mention of machine learning, neural or generative models. Entry into force shown as January 2027, to be confirmed.
- https://arxiv.org/html/2607.07196: Says existing credibility procedures assume a physics-based simulator and none has been applied to a generative world model. Proposes five levels, measures only the lower ones on two driving models, and says better-looking video did not mean better response to actions. The top level needs a demonstrated match between simulated and real outcomes.
- https://jobs.lever.co/zoox/fd2dfb61-b04c-4489-85ee-f55389c11126: Zoox is hiring a lead to show how closely its simulator matches reality and when simulated miles can support safety clearance, at $208,000 to $287,000 base salary. Shows the pain is real and is being handled in-house.
- https://job-boards.greenhouse.io/avride/jobs/4295102009: Avride's safety case lead must prepare for third-party safety case assessments at each phase gate. Some firms do use outside assessors, but the advert does not mention simulator or world-model checks.
- https://wayve.ai/thinking/validating-the-ai-driver/: Wayve uses its GAIA world model for safety validation and says reducing the gap to reality is crucial to GAIA's credibility. It describes its own tools; I saw no outside assessor in the passages I read.
- https://waabi.ai/insights/simulator-realism-the-new-safety-standard-for-the-av-industry: Waabi publishes a paired real-versus-simulated test, says it can also be used on black-box neural simulators, and reports its own 99.7% realism score. The method is public and self-measured.
- https://www.webwire.com/ViewPressRel.asp?aId=364886: SafeWorld press release, 1 December 2026: safety evidence from hundreds of thousands of simulated tests on NVIDIA Isaac Sim, and credibility methods described as still being developed. World models are not mentioned.
- https://www.asam.net/program-7/ai-driven-high-fidelity-autonomous-driving-simulation-and-quantitative-credibility-evaluation/: Abstract of a 51Sim talk scheduled for 5 November 2026: neural reconstruction plus generative simulation, with a credibility framework aligned with UN R171. It shows no service, price or outside assessor.
- https://docs.nvidia.com/halos-safe/technical-brief/making-halos-safe-credible-and-auditable: NVIDIA plans a credibility manual for its safety-evaluation framework plus manuals for individual parts, ending in a statement of suitability for a defined claim. This page does not mention Cosmos or neural reconstruction.
- https://www.appliedintuition.com/blog/tuv-sud-vivaldi-certification: TÜV SÜD certified Applied Intuition's simulation platform against over 100 requirements, and the vendor says this saves customers months of defending their tools. The post does not mention world models, neural or generative simulation.
- https://public-inspection.federalregister.gov/2026-12980.pdf: The US road-safety regulator withdrew its voluntary self-driving programme, which would have required a third-party safety-case summary. It cites likely minimal participation and an apparent lack of an established group of experienced assessors.
- https://ground.foresightflow.org/: November 2026 review: 7 of 27 world builders had a published simulated-versus-real task comparison, and the accepted simulator version could not be traced for two self-driving approvals. It says an EU outside-review route for specified machine-learning safety components applies from 20 January 2027.
- https://provael.com/pricing: A nearby small vendor's prices: a $1,950 report and an assessment at $25,000 list price. All three founding places and all three early-rate places were still open on 9 December 2026, a weak sign of low demand.
- https://arxiv.org/html/2512.16881v2: PolaRiS study: the open Ctrl-World video model often hallucinated during object contact and clearly mis-ranked policies. The authors compare it with their own physics-based method.
- https://arxiv.org/html/2606.18610: SC3-Eval reports a 0.929 correlation with real results across seven robot policies using a video world model. Self-reported, but it weakens the claim that ordinary simulators always win.
- https://arxiv.org/html/2606.10366: In a test of newer policies, the ordinary simulator SIMPLER averaged only 0.402 correlation with reality, against 0.725 and 0.785 for two others. Ordinary simulators also need checking for each use.
- https://arxiv.org/abs/2510.04354: SureSim combines a few paired real trials with many simulated ones to give confidence ranges, saving over 20-25% of hardware testing. It is the simple baseline to beat; it was tested with a physics simulator, not a world model.
- https://arxiv.org/abs/2607.02642: GigaWorld-1 abstract: over 324,000 simulated rollouts paired with real robot runs across 7 video world models, and the authors say code, models and datasets are released. This makes a cheap study plausible.
- https://arxiv.org/abs/2610.18826: WorldOracle abstract: scores seven world models against paired real runs, including failed ones, and says datasets, evaluation code and a leaderboard are released. The abstract does not claim to say when a verdict counts as safety evidence.
- https://runwayml.com/research/accelerating-robot-policy-evaluation: Runway tested eight robot policies in its own world model and reports a 0.95 correlation with reality. It says the study covers ranking policies, not predicting absolute success rates.
- https://ycombinator.com/companies/one-robot: One Robot (YC Winter 2026) sells world-model test environments for hard robot handling tasks. It is a possible customer, but the page shows no request for outside validation.
- https://warwick.ac.uk/fac/sci/wmg/news-and-events/news/first-international-standard-for-trusted-simulation-for-automated-vehicles/: Announces ISO/PAS 34506 for qualifying simulators. Wayve's policy lead hopes it will develop to cover the latest simulation methods, which suggests learned simulators may not be fully covered yet.
- https://roboticsandautomationnews.com/2026/10/05/safeworld-emerges-from-stealth-with-12-2-million-to-develop-robot-safety-simulation-technology/105530/: SafeWorld raised $12.2M seed co-led by Shine Capital and a16z Speedrun, sells safety testing and simulation software, and says it is running early pilots with major carmakers, warehouse automation leaders and medical device makers. An investor describes it as independent safety infrastructure.
- https://www.safeworld.ai: Company site: a safety testing and evaluation platform for robots working around people that maps tests to relevant requirements and safety best practices. Demo by contact form; no price shown.
- https://magica.com/news/safeworld-nvidia-robot-safety-benchmark: Independent write-up of the SafeWorld announcement: simulation credibility remains work in progress, with no comparative scores, no complete scoring method and no completed Halos alignment or certification.
- https://docs.nvidia.com/halos-safe/technical-brief/our-architecture: Says NVIDIA's most advanced simulators use NuRec neural reconstruction, and that Cosmos Transfer is used to model weather and lighting effects. So learned parts sit inside the framework whose credibility is to be documented.
- https://worldoracle-benchmark.github.io/submission: WorldOracle submission rules: closed and open models accepted, every required trajectory must be submitted, filtering by success and silent replacement are prohibited, and a checksum is recorded for each package. Its 'Certified' label only means an approved logo and a verified public model resource, not safety certification.
- https://www.humanoidsdaily.com/features/worldoracle-tests-world-models-against-real-world-executions: Paid article supplied by the WorldOracle team: platform opened to developers on 16 October 2026; joint work of Princeton, UT Austin, Toronto, NVIDIA and AGIBOT; models tested include NVIDIA's Cosmos 3; one example shows a world model predicting a successful grasp that failed in reality.
- https://newsroom.accenture.com/news/2026/tuv-sud-and-accenture-accelerate-certification-of-physical-ai-in-automated-factories-and-warehouses-with-nvidia-technologies-to-drive-manufacturing-productivity: 21 October 2026 joint concept: uses Omniverse, the Cosmos world model platform and Isaac Sim to generate a structured evidence package for TÜV SÜD review, with TÜV SÜD keeping certification responsibility. It is a concept and does not say the world model itself is assessed.
- https://docs.provael.com/latest/any-stack/: Provael's current docs say its report file contains every episode of a run and that a separate manifest records what ran and binds it to the report. That partly covers proof the tests were run. I saw no claim that other, unreported runs would be disclosed.
- https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32022R1426: EU rule for fully automated vehicles. Type-approval testing may not be based solely on computer simulation, simulation is not a substitute for the Part 3 physical tests, and the authority conducts or witnesses a minimum set of tests. Toolchain versions must be stored, outputs traced to their setup, and a 'simulation handbook' produced, which the authority may audit. It also says simulation is useful for scenarios that are hard to stage physically.
- https://arxiv.org/html/2510.10125v3: Ctrl-World's own table: for closing a laptop, one policy succeeded 0.70 in reality and 0.05 in the world model. The authors say the model tends to underestimate execution success and can fail on precise interactions or long tasks. Most other tasks had smaller gaps.
- https://arxiv.org/html/2512.10958: WorldLens driving benchmark: despite strong open-loop scores, all tested world models collapsed in closed-loop use with only marginal route completion and frequent collisions or off-road drift. The authors call current synthetic data an inadequate substitute for real data in high-level control. I did not see GAIA-4 or Waabi World among the tested models.
- https://waymo.com/blog/2025/11/independent-audits/: TUV SUD audited Waymo's safety case programme against industry best practice and ISO 15026-2, showing that a large developer used an established assessor. It does not say that TUV SUD assessed Waymo's simulator.
- https://genorma.com/en/standards/iso-pas-34506-2026: Scope of ISO/PAS 34506:2026: a qualification scheme for virtual test environments in open-loop and closed-loop use. It excludes assessment of individual simulation models. The full standard was not read.
- https://boards-api.greenhouse.io/v1/boards/waymo/jobs?content=true: Waymo's public job feed: 296 open roles, including several titled Simulation Realism and internships on generative world models. The two adverts I read in detail are about building realistic simulation data, not writing a credibility file, so this is weaker support than Zoox.
- https://boards-api.greenhouse.io/v1/boards/nuro/jobs?content=true: Nuro's verification engineer role includes ensuring simulation realism and linking test results to the safety case, all in-house. A separate Nuro role manages third-party certifications and external audits.
- https://www.freightwaves.com/news/torque-partners-with-edgecase-to-develop-comprehensive-driverless-safety-case: COUNTER-EVIDENCE: in August 2025 Torc engaged Edge Case Research for independent assessment of its driverless safety case and evidence criteria. Outside review gets commissioned, but from an established firm; no price given.
- https://www.post-gazette.com/business/tech-news/2024/11/11/edge-case-autonomy-safety-test-pittsburgh/stories/202411110085: Edge Case, then 10 years old, appointed a chief executive with a defence background. He said no existing regulation required this safety work, though all companies were doing some of it.
- https://www.ecr.ai/guardian: Edge Case's product takes in engineering data, simulation results and live signals and turns them into traceable evidence for regulatory approval and third-party reviewers. It covers much of the proof-file idea, without naming world models.
- https://www.ecr.ai/contracts: Edge Case lists US federal contract vehicles running to 2029 and 2030, a sign it also sells to government. No contract values given.
- https://gcn.com/halos-for-robotics-nvidia-launches-full/21576/: NVIDIA extended its safety system and inspection lab to robots in June 2026. Agility will use the inspection programme before final third-party certification, and more than 43 companies are said to have joined.
- https://www.calcalistech.com/ctechnews/article/hjjj7b6vzx: Foretellix cut 29 people, about 18% of staff, in January 2026 after raising $135 million. The company cited efficiency and AI tools and claimed continued growth, so this is only a weak sign about demand.
- https://www.dmv.ca.gov/portal/vehicle-industry-services/autonomous-vehicles/autonomous-vehicle-testing-permit-holders/: California permits: 25 firms testing with a driver (17 November 2026), 6 testing driverless (5 November 2026), 4 allowed to deploy (17 December 2026). A rough ceiling on serious US driving buyers.
- https://arxiv.org/abs/2607.07196: I opened the full-text version. The paper proposes a ladder of checks before a world model's test verdicts count, and says its own measurements do not accredit any world model as a test judge. It is research, not evidence of a buyer.
- https://www.autonomousvehicleinternational.com/news/adas/ivex-raises-e5m-to-scale-ai-based-automotive-safety-testing.html (not opened): COUNTER-EVIDENCE from a search result only (page blocked): IVEX, a driving-safety assessment tool vendor, reportedly raised EUR 5 million in September 2026. Not relied on.
