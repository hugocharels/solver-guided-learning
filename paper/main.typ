#import "style.typ": *


#let title = "Solver-Guided Training for Required Cooperation in Multi-Agent Reinforcement Learning"
#show: article.with(title: title)

#align(center)[
  #text(size: 16pt, weight: "bold", hyphenate: false, title)
  #v(8pt)
  #text(size: 11pt)[Hugo Charels]
  #v(1pt)
  #text(size: 9.5pt)[Université libre de Bruxelles, Brussels, Belgium]
]
#v(10pt)

#block(inset: (x: 0.9cm))[
  #set text(size: 9.2pt)
  #set par(leading: 0.55em)
  *Abstract.* In some multi-agent tasks an agent cannot reach its goal unless a teammate first helps it, and the teammate gains nothing by helping. This cooperation is hard to find by trial and error: a successful episode is rare, and the reward of the environment can pay an agent that leaves its teammate behind. For the layouts of the Laser Learning Environment that are certified to require cooperation, a solver knows how to solve each layout. We study how to use what this solver computes, in training only. We define twelve interventions in four groups, on the reward, on the state in which an episode starts, on the moment it ends and on the data, two of which use no solver and serve as controls, and we evaluate eleven of them on three value-based deep multi-agent learners, DQN, VDN and QMIX. We ask which interventions raise success on layouts never seen in training after a fixed number of training steps, on which layouts each one helps, whether they can be put together, and whether they still help on larger layouts; the first two questions are asked on the reward of the environment and on a reward paid at joint exit only. #later[Results: to finish with RQ4. So far, on 500 test layouts opened once, with DQN, VDN and QMIX together: the plain learner solves 0.43 of the layouts, and the two best interventions, a potential on the crossings left paid with joint exit only and a reverse curriculum, 0.63 each, all after 2,000,000 steps. Twelve of sixteen methods are better than the plain learner on the same reward; the gains are large on QMIX and small on DQN. The plain learner is still improving at that point, and most methods learn faster more than they generalize better: when they solve as many training layouts as the plain learner, only the two interventions on the start state keep a clear gain on the environment reward (described, not tested). The best method without a solver, a bonus for crossing, reaches 0.56: the two best interventions, which use the solver, are 0.07 above it (described, not tested), but on the environment reward the solver's potentials are not clearly above this bonus. Learning from demonstrations alone does worse than the plain learner; the one combination of interventions run on ten seeds is above the best single intervention by 0.02 only, under the margin of the test, and giving each layout one of two interventions, which pay different rewards, within one run does worse (validation layouts); ending an episode, with nothing paid, when joint success has become impossible is better than the plain learner in 13 of 30 pairs of layout and learner, and worse in none; in short runs on one hand-written layout, 64 of 144 comparisons with the plain learner are better and 2 are worse. Described, not tested: on 60 generated layouts, only the four interventions that give the way to the solution still work when the solution is long.]

  *Keywords:* multi-agent reinforcement learning, required cooperation, reward shaping, curriculum learning, learning from demonstrations, generalization, Laser Learning Environment
]

#block(width: 100%, stroke: 0.5pt + rgb("#888"), inset: 9pt, radius: 2pt)[
  #set text(size: 8.8pt)
  #set par(leading: 0.5em)
  *State of this draft, 30 December 2026.* @sec-setup describes the study as it is to be run, and part of it is not run yet. Grey italic text marks a choice that is still open. A figure with a red caption is an example drawn with invented values (@app-examples). _Tested_ means compared with the plain learner by the statistical test of @sec-setup-stats, which says whether a difference could come from the seeds alone.
  #table(
    columns: (auto, 1fr, auto),
    align: left,
    inset: (x: 5pt, y: 3pt),
    table.header([Part], [State], [Where]),
    [Settings of the learners], [run: 130 runs, settings chosen for DQN, VDN and QMIX], [@sec-setup-tuning],
    [Settings of the short runs of RQ2], [run: 840 runs, a new setting kept for each of DQN, VDN and QMIX], [@sec-setup-tuning],
    [Dead-end termination], [run and tested: 600 runs, 10 seeds, settings set by hand], [@sec-results-deadend],
    [RQ1, generalization], [run and tested on the test layouts, opened once on 28 December: 530 runs, 10 seeds, DQN, VDN and QMIX], [@sec-results-rq1],
    [RQ1, three times longer], [running since 29 December: 36 runs, no result yet], [@sec-setup-metrics],
    [RQ2, properties of the layouts of RQ1], [run on the validation and the test layouts: described, not tested, by design], [@sec-results-rq2],
    [RQ2, eight hand-written layouts], [run and tested: 4,800 runs, 10 seeds, with the settings chosen], [@sec-results-rq2],
    [RQ2, 60 generated layouts], [run: 7,200 runs, two seeds a layout; described, not tested, by design], [@sec-results-rq2],
    [RQ3, combinations of interventions], [run and tested on the test layouts: 48 runs; the combination that passed the pilot is above the best single intervention by less than the margin], [@sec-results-rq3],
    [RQ3, one intervention per layout], [run and tested on the validation layouts only: 30 runs, worse than the best single intervention; 30 more with the same total reward on every layout, not tested; both added after the test layouts were opened], [@sec-setup-rq3],
    [RQ4, $7 times 7$ layouts with three agents], [running since 29 December: 300 runs, the first of five seeds finished, no score read yet; the test is fixed], [@sec-setup-rq4],
    [Level 6], [run, not tested: 5 seeds, three learners, settings of earlier work], [@sec-results-level6],
    bottomrule,
  )
  *Still open.* Whether the test layouts are opened a second time, for one intervention per layout (@sec-setup-rq3).

  *Size of the runs.* The tuning is 130 runs of 2,000,000 steps, RQ1 is 530, and 36 more three times longer, RQ3 is 108, and RQ4 is 300 on larger layouts. The short runs of RQ2 are 12,000 runs of 50,000 steps, after 840 for their settings. On four GPUs a seed of RQ1 (53 runs) takes 13 to 15 hours; the 4,800 short runs on the hand-written layouts took 17 hours on five GPUs (@sec-setup-order).
]

= Introduction <sec-intro>

In some multi-agent tasks, an agent cannot reach its goal unless a teammate first helps it, and the teammate gains nothing by helping. We say that such a task _requires_ cooperation. The Laser Learning Environment (LLE) is built around such tasks @molinghen_laser_2024 (@fig-lle). A laser beam kills any agent of another colour that enters it, unless an agent of the beam's colour stands in the beam and blocks it. The blocking agent receives no reward for this step. The transition is necessary for the team and unrewarded, a _zero-incentive_ transition @molinghen_zero_2025.

#figure(
  image("/figures/lle-layout.png", width: 80%),
  caption: [A layout of LLE @molinghen_laser_2024. An agent can cross a beam of another colour only while an agent of the beam's colour stands in it.],
) <fig-lle>

Earlier work of our group gives a way to generate many such layouts and to know that each one requires cooperation @molinghen_certifying_2026. An exact solver decides whether a layout can be solved only if one agent crosses a beam that a teammate blocks. The same article trains learners on diverse pools of certified layouts and reports that they rarely reach joint success on layouts they were not trained on @molinghen_certifying_2026. The difficulty is therefore not one layout that a hand-written reward could fix: it is thousands of generated layouts.

The solver that certifies a layout also knows how to solve it. For every state it gives the number of joint steps left to joint success on a shortest way, which we write #Ts, and so an optimal joint policy, the states from which success is no longer possible, and the beam crossings that remain. This information exists only for layouts that have been solved, and only with full access to the layout. Deployed agents do not have it. The question of this paper is how to use it _during training only_, so that agents learn to cooperate and keep that skill on layouts they have never seen, where no solver is available.

We call _intervention_ any change to training that leaves the evaluated task unchanged. Ten of the twelve we define use the solver's output; the two others use none and serve as controls. Interventions differ in the part of training they change: the reward, the state in which a training episode starts, the moment it ends, or the data the learner trains on.

== Research questions

The paper asks four questions. _Fit_ is joint success on the training layouts; _generalization_ is joint success on layouts never seen in training.

One choice runs through them: the reward under an intervention. The environment reward of LLE pays each agent's exit, which also pays an agent that leaves its teammate behind. Each reward intervention is therefore run twice, on top of the environment reward and on a reward paid at joint exit only, and the first two questions are answered for both.

#rq[RQ1][Which interventions improve generalization after a fixed number of training steps, and on which reward?] Learners train on a pool of generated layouts and are evaluated on layouts they never saw. For each learner we report its generalization, its fit and how fast it learns, with each intervention alone and without any.

#rq[RQ2][On which layouts does each intervention help or hurt, and on which reward?] Layouts differ in what the agents must do to solve them. We describe each layout by properties computed without training, by the solver and by random play, and set what each intervention gains on a layout against these properties: on the layouts of RQ1, and in short runs that train on one layout at a time, where we compare how fast the layout is learned. Eight hand-written $5 times 5$ layouts, one per named type of layout, add cases that the generator does not produce.

#rq[RQ3][Can interventions be put together to do better than the best one alone?] We put them together in two ways: on the same layout, by combining interventions on every training layout, and one per layout, by giving each training layout the intervention that suits its properties. We compare both with the best single intervention.

#rq[RQ4][Do the interventions still help to learn a larger layout, with more agents and more lasers?] The first questions are asked on $5 times 5$ layouts with two agents. We train the plain learner and the four interventions that do best in RQ1 on generated $7 times 7$ layouts with three agents and two lasers, apart for each of four kinds of required cooperation. As a case study we also train on level 6 of the LLE article @molinghen_laser_2024, a $13 times 12$ layout with four agents and three lasers.

== Contributions

- *Interventions that put a solver's output into training*, in four groups: the reward, the start state, the end of an episode and the data. Twelve are defined, each so that it is added to a deep multi-agent learner and leaves the evaluated task unchanged; eleven are evaluated, on DQN, VDN and QMIX. Two reward terms that use no solver serve as controls (@sec-interventions).
- *A description of a layout that requires cooperation, made without training on it*: properties computed by the solver and by random play, and the cooperation sequence diagram, which shows what each agent must do and when (@sec-kinds, @sec-setup-rq2).
- *A design that separates what an intervention changes from what the reward under it changes*: each reward intervention and the plain learner are run on two rewards, every method of a seed trains on the same layouts, and the layouts used for the choices are not those used for the numbers reported (@sec-setup).
- #later[The results: to write once RQ4 is finished. Tested so far: dead-end termination (@sec-results-deadend), the hand-written layouts of RQ2 (@sec-results-rq2) and, on the test layouts, RQ1 (@sec-results-rq1) and the combination of RQ3 (@sec-results-rq3).]

The study is on LLE only. The first three questions are asked on $5 times 5$ layouts with two agents, where the solver lists every state; RQ4 goes to larger layouts.


= Related work <sec-related>

*A centralized or privileged teacher for decentralized agents.* The closest work is that of #cite(<lee_improved_2019>, form: "prose"). An exact solution of the centralized version of a Dec-POMDP (value iteration on the MMDP, or the MPOMDP) generates demonstrations, which are mixed into the policy update of a decentralized actor-critic learner with a share that decays over training; the solution is not used at execution. Our interventions on the data (@sec-data) therefore follow an existing idea, and we do not present them as new. #cite(<lee_improved_2019>, form: "prose") evaluate it on small fixed Dec-POMDP benchmarks; they do not study held-out layouts or other interventions. Other work learns the teacher instead of solving the task exactly: a centralized controller imitated by decentralized agents @lin_decentralized_2022, a teacher with global observations distilled into local students @zhao_ctds_2022, global information distilled into local inputs @chen_ptde_2024, and a centralized guider kept close to the decentralized learners @li_multiagent_2026. #cite(<cai_provable_2024>, form: "prose") analyse expert distillation with privileged information and show that it can fail under partial observation without a condition on the environment (their deterministic filter condition); a solver that sees the whole layout is such a privileged expert. In single-agent learning, a teacher that sees the true state of the environment has trained a driving policy that sees only images @chen_learning_2020.

*Planners and demonstrations.* In multi-agent path finding, demonstrations from a centralized planner train decentralized policies together with reinforcement learning and shaping @sartoretti_primal_2019, or alone, by imitation of a large set of solver solutions @andreychuk_mapf_2025. In other work a planner is part of the policy at execution @skrynnik_learn_2024. Path finding needs agents to avoid conflicts but has no step that one agent must take for another at no gain. A planner can also be a partner rather than a teacher, as in human-AI coordination @carroll_utility_2019. Demonstrations in cooperative multi-agent learning have been given per agent @yu_beyond_2024, as sub-optimal team demonstrations @peng_hybrid_2020, or as single-agent demonstrations @wang_solo_2025. In single-agent value-based learning, DQfD adds demonstrations to the replay with a margin loss and pre-training @hester_deep_2018, and demonstrations in the replay with a cloning loss have been used to overcome exploration in a sparse-reward robot task @nair_overcoming_2018. Pre-training on demonstrations followed by online multi-agent learning has been applied to flocking @qiu_sample_2022. Imitating the solver online, on the states the learner visits, is the idea of DAgger @ross_reduction_2011.

*Start states and curricula.* Starting episodes near the goal and moving the start back is the idea of reverse curriculum generation @florensa_reverse_2017 and of Backplay, which starts from the end of one demonstration @resnick_backplay_2018. Starting from states of one demonstration is used by #cite(<salimans_learning_2018>, form: "prose"), and a guide policy that plays the first steps of an episode by #cite(<uchendu_jump_2023>, form: "prose")#[;] reverse and forward curricula from demonstrations are combined by #cite(<tao_reverse_2024>, form: "prose"). Without demonstrations, Go-Explore returns to states the agent has already reached and explores from there @ecoffet_first_2021. In multi-agent learning, start states have been generated by a learned model @liu_imagine_2024, tasks have been ordered by a curriculum over configurations @chen_variational_2021, and, in multi-agent path finding, a reverse curriculum has been placed on the goal, which is drawn near each agent's start and then further from it @phan_confidence_2024.

*Shaping, subgoals and exploration without a solver.* Exploration bonuses @burda_exploration_2019 @pathak_curiosity_2017, committed exploration @mahajan_maven_2019, a curiosity reward from the prediction error of the agents' values @zheng_episodic_2021, diversity between agents that share parameters @li_celebrating_2021, a hierarchy of policies @xu_haven_2023 and subgoals @jeon_maser_2022 address the same lack of successful episodes without a solver. Reward machines give the structure of a team task by hand @neary_reward_2021. None of these methods is run in this study (@sec-limitations). States from which the task can no longer be solved have been studied for exploration in single-agent learning: #cite(<fatemi_dead_2019>, form: "prose") learn an auxiliary value function that keeps the policy away from them. #cite(<eysenbach_leave_2018>, form: "prose") learn a policy that resets the environment, and use its value to stop the agent before a state it cannot come back from. Here the solver gives these states, and dead-end termination ends the episode there. Potential-based shaping leaves the optimal policy unchanged under its conditions @ng_policy_1999; when episodes end, the potential of the last state can change the optimal policy @grzes_reward_2017. With several agents, it leaves the Nash equilibria of the game unchanged, but it can change the joint policy that is learned @devlin_theoretical_2011. Potential-based shaping has been combined with difference rewards @devlin_potential_2014, and potentials have been computed from symbolic plans in multi-agent learning @devlin_plan_2016. In single-agent classical planning, #cite(<gehring_reinforcement_2022>, form: "prose") turn planning heuristics, which estimate the distance to the goal, into dense rewards, and the learned value functions carry over to new problem instances. The LLE library has its own shaping of this form (`pbrs`), which pays an agent the first time it enters each beam and uses no solver; we run it as an intervention (@sec-interventions). #Ts shaping is of this family: its potential comes from an exact solver over the full layout instead of a symbolic plan or a heuristic. We do not claim it as new, and it is not policy-invariant here (@sec-interventions).

*Choice of the layouts, and withdrawal.* Earlier work chooses which layout to train on next, from the agent's errors on each layout @jiang_prioritized_2021, or generates the layouts themselves as a curriculum @dennis_emergent_2020. Here the layouts are sampled uniformly from a fixed pool, and an intervention is applied to all of them. A question this paper does not ask is the withdrawal of the interventions before the end of training. When a student is trained with the help of a teacher policy, the weight of the teacher can be lowered during training so that the student ends on its own objective @schmitt_kickstarting_2018, or the teacher can be followed only as long as doing so is better than learning from the reward alone @shenfeld_tgrl_2023.

*Generalization to held-out layouts.* Training on a pool of generated levels and testing on unseen ones is the protocol of #cite(<cobbe_quantifying_2019>, form: "prose") and #cite(<cobbe_leveraging_2020>, form: "prose")#[;] #cite(<kirk_survey_2023>, form: "prose") survey this setting and the limits of benchmarks built only on procedural generation. In cooperative multi-agent learning, SMACv2 generates its scenarios and evaluates on unseen ones @ellis_smacv2_2023. Two studies on Overcooked are closer to ours. #cite(<jha_crossenvironment_2025>, form: "prose") train on many generated layouts and evaluate on held-out ones, with new partners. #cite(<ruhdorfer_overcooked_2025>, form: "prose") evaluate on layouts and with partners not seen in training, and find that methods that generate the training layouts as a curriculum generalize poorly. Both change which layouts the agents train on; we keep the layouts fixed and change the help given on them. Held-out evaluation has also been done on new co-players alone @leibo_scalable_2021.

*What we did not find.* We found no work that compares several solver-derived interventions on a benchmark where cooperation is required and unrewarded: each alone and put together, on two rewards, by type of layout and on a larger layout, evaluated without the solver on held-out generated layouts. We also found no work on LLE that uses a solver, a curriculum or demonstrations; the follow-up we read is a diagnosis of zero-incentive transitions @molinghen_zero_2025. These are statements about the papers we read, not claims that no such work exists.


#set figure(placement: auto)

= Background <sec-background>

This section describes the $5 times 5$ layouts with two agents, on which the first three questions are asked. The larger layouts of RQ4 have more agents and more lasers, a longer time limit and another way to compute #Ts. They are described in @sec-setup.

== The Laser Learning Environment

LLE is a cooperative grid world @molinghen_laser_2024 (@fig-lle-annotated). Each agent has a colour, and so does each laser. A beam kills an agent of another colour that enters it. An agent of the beam's colour can stand in it: the beam is then blocked beyond that agent, and its teammates can cross. All steps are joint: the agents act at the same time.

#figure(
  image("/figures/lle-annotated.png", width: 46%),
  caption: [The elements of a layout of LLE, from the environment's documentation @molinghen_laser_2024. The red agent stands in the red beam and blocks it; the yellow agent can then cross.],
) <fig-lle-annotated>

The reward is paid to the team: $+1$ when an agent exits, $+1$ more when all agents have exited, $-1$ when an agent dies, and $+1$ when an agent collects a gem. The layouts of this study have no gems, so nothing is paid before an exit, and nothing is paid for blocking a beam. We call this the _environment reward_: it pays each exit and the joint exit. Each reward intervention is also trained on a second reward, _joint exit only_, which pays $+1$ at joint success and nothing else (@sec-setup). An episode ends at joint success, when an agent dies, or after 25 steps. The time limit is terminal: the learner does not count anything after it. The elapsed fraction of the time is part of each agent's observation, as #cite(<pardo_time_2018>, form: "prose") advise when the time limit belongs to the task. Each agent observes the grid from its own position (the "perspective" observation of LLE), the same input for every learner and method.

_Joint success_ is an episode in which all agents exit before the time limit. The _exit rate_ is the share of agents that exit.

== Cooperative learning and the learners

The task is cooperative: the agents share one reward, and each agent chooses its action from its own observation. Three learners carry the four questions. They differ in how they train the agents on the shared reward.

- *DQN* learns one value per agent with deep Q-learning @mnih_human_2015, each agent on its own, trained on the team reward. Nothing links the agents' values.
- *VDN* learns one value per agent and sums them into a team value, trained on the team reward @sunehag_value_2018.
- *QMIX* mixes the agents' values with a monotonic function conditioned on the state @rashid_qmix_2018 @rashid_monotonic_2020.

With IPPO and MAPPO they are the five learners of the certification article @molinghen_certifying_2026, benchmarked together on other cooperative tasks @papoudakis_benchmarking_2021. IPPO and MAPPO are in the experiment on dead-end termination only (@app-deadend), for the reason given in @sec-setup-tuning.

== Certified layouts

The layouts come from the generator of the certification article @molinghen_certifying_2026: $5 times 5$ grids with two agents and one laser. Each layout is certified to require cooperation: joint success is impossible unless an agent crosses a beam that its teammate blocks. Such a crossing is a _required crossing_. With one laser, every crossing of a blocked beam is required.

Three words are used throughout. The _helper_ is the agent of the colour of the beam: it can stand in the beam, and it blocks the beam from its tile on. The _helped agent_ is the other one: it dies in the beam, unless the helper blocks it. A _crossing_ is the step in which the helped agent enters the blocked beam.

== The solver and #Ts

The solver is exhaustive. A state is the positions of the two agents and which of them are alive; a layout has a few hundred reachable states. For each training layout, the solver lists them all and gives each one #Ts, the number of joint steps left to joint success on a shortest way. #Ts is infinite in a _dead end_ (both agents alive, joint success no longer possible, for example after an agent has exited alone while its teammate still needed it) and after a death. #Ts does not count the time limit. From the same table the solver gives $n(s)$, the fewest required crossings still to make on a shortest way to joint success. On a layout with one laser, $n$ is 1 before the crossing and 0 once it is made; it is 1 again if the helped agent goes back to the side it came from, and in a dead end.

The solver's plan is, from any state, the first joint action, in the order of LLE's available actions, that leads to a state whose #Ts is one lower. So the plan of a layout is always the same path. Every method that uses the solver's actions uses this one rule (@sec-interventions). The solver is run once per training layout, before training or when the layout is first used. Training never calls it on a layout outside the training pool, and the evaluation of a policy never calls it.

== Types of layout <sec-kinds>

Layouts that require cooperation differ in what the agents must do to solve them. The study names eight types of layout, each shown by one hand-written $5 times 5$ layout (@fig-kinds-layouts). These layouts are used in RQ2. They all have the same cooperation graph in the sense of the certification article @molinghen_certifying_2026: one edge from the helper to the helped agent (two on mutual dependence, the only one with two lasers). That graph says who helps whom and when, not what each agent has to do before, during and after the help, which is what separates the types. To show it we draw a _cooperation sequence diagram_ of each layout, computed from the solver's shortest solution: the events of each agent in their order, and the steps at which one wrong move is fatal. The diagrams are in @app-kinds.

#let kind-cell(file, name, steps, what) = align(center)[
  #image("/figures/hand-written/" + file + ".png", width: 74%)
  #v(-5pt)
  #text(size: 8.4pt)[*#name*, #steps steps]
  #v(-6pt)
  #text(size: 7.8pt, what)
]
#figure(
  grid(
    columns: (1fr,) * 4, column-gutter: 8pt, row-gutter: 9pt,
    kind-cell("0-reference", "Reference", 4)[one agent blocks the beam, the other crosses],
    kind-cell("1-temptation", "Temptation", 4)[the helper starts next to an exit and must not leave first],
    kind-cell("2-exposure", "Exposure", 12)[the helper keeps blocking while its teammate walks inside the beam],
    kind-cell("3-detour", "Detour", 5)[the helper walks away from the exit next to it to block],
    kind-cell("4-hazard", "Hazard", 5)[the helped agent starts next to the beam and must wait],
    kind-cell("5-late-help", "Late help", 8)[the helper first walks to a beam that is far from it],
    kind-cell("6-mutual-dependence", "Mutual dependence", 4)[two lasers: each agent blocks a beam for the other],
    kind-cell("7-crossed-exit", "Crossed exit", 6)[the helper blocks on its teammate's side],
  ),
  caption: [The eight hand-written layouts, one per type, at the start of an episode, with the length of the shortest joint solution and what the agents must do. Agent 0 is red and agent 1 yellow; an agent blocks a beam of its own colour and dies in a beam of the other colour; outlined squares are exits, black tiles are walls.],
) <fig-kinds-layouts>

A generated layout is not given one of these eight types: it is described by properties that the solver computes (@tab-properties).



= Interventions <sec-interventions>

An intervention changes training and nothing else. It uses only the training layout and what the solver computed for it. Two reward terms use nothing from the solver, the cooperation bonus and PBRS: they are the controls of the group, what a reward for crossing gives without a solver. Evaluation is the same for every method: greedy policy, environment reward, true start state, the time limit of the layout and no solver (@sec-setup).

The interventions fall in four groups, by the part of training they change (@tab-interventions): the reward, the state in which an episode starts, the moment it ends, and the data the learner trains on. There are twelve: five on the reward, two on the start state, one on the end of the episode and four on the data. Most interventions have one number that sets how strong they are, for example how much a reward term pays. We call it the _strength_ of the intervention; the values are in @tab-params.

#figure(
  table(
    columns: (auto, 1.7fr, auto, 1fr),
    align: (left, left, left, left),
    table.header([Intervention], [What it does in training], [Uses from the solver], [Origin]),
    table.cell(colspan: 4)[*Reward*],
    [#Ts shaping],
    [pays every step that brings the team closer to joint success],
    [#Ts],
    [this study; form of @ng_policy_1999],
    [Crossings potential],
    [pays the step in which the required crossing is made, and takes the pay back if the crossing is to make again],
    [crossings left],
    [this study],
    [Cooperation bonus],
    [pays once, the first time an agent stands in a beam that a teammate blocks],
    [nothing],
    [this study],
    [Step penalty], [costs a little at every step until the required crossing is made], [crossings left], [this study],
    [PBRS],
    [pays the first time each agent stands in each beam: the helper when it blocks, the helped agent when it crosses],
    [nothing],
    [the LLE library],
    table.hline(stroke: 0.4pt),
    table.cell(colspan: 4)[*Start state*],
    [Jump-start], [the solver plays a random number of first steps], [#Ts and the plan], [after @uchendu_jump_2023],
    [Reverse curriculum],
    [episodes start near joint success, then further and further from it],
    [#Ts and the plan],
    [after @florensa_reverse_2017],
    table.hline(stroke: 0.4pt),
    table.cell(colspan: 4)[*Termination*],
    [Dead-end termination], [ends an episode once joint success is impossible], [dead ends], [this study],
    table.hline(stroke: 0.4pt),
    table.cell(colspan: 4)[*Data*],
    [Demonstration replay],
    [the solver's transitions enter the replay memory at a fixed rate],
    [the plan],
    [after @lee_improved_2019],
    [Imitation loss],
    [a loss on the solver's actions is added to the learner's own],
    [the plan],
    [after @lee_improved_2019],
    [DQfD],
    [the solver's transitions are kept apart, with a margin loss and a pre-training],
    [the plan],
    [@hester_deep_2018],
    [Imitation only],
    [the learner copies the solver's actions and does nothing else: the control of the group],
    [the plan],
    [imitation, without reinforcement learning],
    bottomrule,
  ),
  caption: [The interventions, by group. All act in training only. "Origin" is where the intervention comes from: "this study" means we defined it here and know no earlier paper that does the same; "after" means the idea is that paper's, with the solver in the place of its teacher or demonstration.],
) <tab-interventions>

== Reward <sec-reward>

Five interventions add a term to the reward of each training step. @tab-reward-example puts the five side by side on one layout, and @app-reward-terms says for each term on which steps it pays, charges or does nothing.

Two of the terms are potentials: they add
$ F(s, s') = Phi(s') - Phi(s), $ <eq-shaping>
where $s$ is the state before the step and $s'$ the state after it. Potential-based shaping multiplies $Phi(s')$ by the learner's discount $gamma$ @ng_policy_1999; we use 1, so that a step that changes nothing adds nothing. With $gamma$ below 1 and a negative potential such a step is paid, and when the solution is long a learner earns more by waiting than by solving (@app-level6-problems). On a step in which an agent dies, $F = 0$. Neither term is policy-invariant in the sense of #cite(<ng_policy_1999>, form: "prose"): the discount of the term is not the learner's, dropping the term on a death changes the return of dying, and the time limit ends an episode with a potential that is not zero, a known cause of a changed optimal policy when episodes end @grzes_reward_2017. We call them shaping terms, not potential-based shaping that keeps the optimal policy.

#defn[#Ts shaping][@eq-shaping with $Phi(s) = -c min(#Ts (s), H)$, $H = 25$ the time limit and $c$ the strength. A dead end gets the finite value $-c H$.]

Each step that brings the team closer to joint success is paid $+c$, a step away is charged $-c$, and a step into a dead end is charged many times the pay of a good step. It is the only term that says something at every step.

#defn[Crossings potential][@eq-shaping with $Phi(s) = -c thin n(s)$, where $n(s)$ is the number of required crossings left and $c$ the strength.]

The crossing is paid when it is made, and the pay is taken back if the helped agent steps back or if a dead end follows. Every other step adds nothing.

#defn[Cooperation bonus][A bonus $b$ paid once per laser and per episode, on the first step in which an agent stands in a beam of another colour that a teammate blocks. $b$ is the strength. It is not a potential.]

It pays for the same event as the crossings potential, but once and for all: nothing is taken back, and a second crossing is not paid. That a teammate blocks the beam is read from the state, so it uses nothing from the solver.

#defn[Step penalty][At every step the reward is lowered by $p thin n(s')$, with $n$ the required crossings left in the state after the step and $p$ the strength. It is not a potential.]

It never pays. Every step costs the same until the crossing is made, whatever the agents do, and in a dead end the cost goes on until the time limit.

#defn[PBRS][The potential-based reward shaping that the LLE library provides: $+c$ the first time each agent stands on a tile of each beam in an episode, the beam of its own colour included, with discount 1. $c$ is the strength. An agent that dies in a beam is not paid. The observation is not changed here, whereas the library's version can add to it which beams each agent has entered. It is written as a potential but does not keep the optimal policy: the potential depends on the history of the episode and does not return to zero.]

In this paper PBRS always means this one term, not potential-based shaping in general. It pays for entering a beam, not for a crossing: once for the helper that blocks, once for the helped agent that crosses. Nothing is taken back, and it uses nothing from the solver.

*The five terms on one layout.* @tab-reward-example gives what each term adds to the reward at each step of three episodes on the late-help layout (@fig-kinds-layouts), where the helper has to walk to its beam and blocks it four steps before the crossing. The first episode is the shortest solution. In the second the helped agent crosses, steps back, and crosses again. In the third the helper exits alone before the crossing, which is a dead end.

#let example = json("/figures/reward-example/table.json")


#figure(
  table(
    columns: (auto, 1fr, auto, auto, auto, auto, auto, auto, auto),
    align: (left, left, right, right, right, right, right, right, right),
    table.header([Step], [What happens], [#Ts, $n$], [Env.], [#Ts shaping], [Crossings], [Bonus], [Penalty], [PBRS]),
    ..example
      .episodes
      .enumerate()
      .map(((i, e)) => (
        ..if i > 0 { (table.hline(stroke: 0.4pt),) } else { () },
        table.cell(colspan: 9)[#emph(e.title)#if (
            i == 0
          ) [ (at the start #Ts $=$ #example.start.T and $n =$ #example.start.n)]],
        ..e
          .rows
          .map(r => (
            [#r.step],
            [#r.what],
            [#r.T, #r.n],
            [#r.env],
            [#r.tstar],
            [#r.stages],
            [#r.help_bonus],
            [#r.step_penalty],
            [#r.pbrs],
          ))
          .flatten(),
      ))
      .flatten(),
    bottomrule,
  ),
  caption: [What each reward intervention adds to the environment reward ("Env."), step by step, on the late-help layout. #Ts and $n$ are given after each step. The values are not computed by hand: each episode is played in the training environment of each method, and the term is the difference with the reward of the plain environment. No two columns pay on the same steps: #Ts shaping at every step; the crossings potential at each crossing, taken back in between; the bonus at the first crossing only; the penalty at every step where the crossing is still to make; PBRS when the helper blocks and at the first crossing.],
) <tab-reward-example>

With one laser, three of the terms meet at the crossing, and what separates them is small: without a step back, the crossings potential and the bonus pay on the same single step, and PBRS on that step too. They differ more with several lasers, where only the crossings potential and the step penalty know which crossings are required.

*The two rewards: the environment reward and joint exit only.* The term of a reward intervention can be added to either of two rewards. The _environment reward_ of @sec-background pays each exit and the joint exit, and charges a death. _Joint exit only_ pays $+1$ on the step of joint success and nothing else: an agent that exits alone is not paid and a death is not charged. So the two rewards differ in two ways, the pay of a lone exit and the charge of a death, and a difference between them can come from either.

== Start state

In both start-state interventions the solver plays the first $h$ steps of its plan from the true start state $s_0$, and the learner acts from the state reached. The solver's steps are not seen by the learner, not stored and not paid. The learner then has the full time limit.

#defn[Jump-start][$h$ is drawn uniformly in ${0, dots, #Ts (s_0) - 1}$ for each training episode, so at least one step is left to the learner and the true start remains possible. The distribution does not change during training.]

#defn[Reverse curriculum][$h = "round"((#Ts (s_0) - 1)(1 - t slash L))$, and $h = 0$ for $t >= L$, where $t$ is the number of training steps so far and $L$ the length of the curriculum. Training first starts one step before joint success and moves back to the true start, which it reaches at $t = L$. The strength is $L$, given as a share of the run.]

== Termination

#defn[Dead-end termination][A training episode ends as soon as it enters a state from which joint success is no longer possible while both agents are alive (infinite #Ts). The step that enters the dead end is the last of its episode, and its reward is exactly $0$: the learner receives neither what the environment pays on that step (the $+1$ of an exit) nor any term an intervention adds or charges on it (shaping, bonus, step penalty). Nothing is charged for the dead end either: there is no penalty. What the learner loses is what the rest of the episode could have paid, since the episode ends there. A step on which an agent dies is not changed: it keeps the reward of the environment, $-1$ for the death.]

Dead-end termination changes two things at once. It stops spending training steps on an episode that can no longer succeed, and it takes back what the environment pays on the step that makes success impossible, so it also changes the reward.

The cut step has to pay nothing: if it keeps the $+1$ of the exit, an episode can be one step long and still be paid, and the learner repeats it. In one seed of a first version, in which the step kept its reward, the layouts of @app-deadend were solved during 0.21 of the run, against 0.38 once the step paid nothing and 0.11 for the plain learner. So a large part of the gain in that seed came with the change of reward, and the ten seeds reported here do not separate the two parts.

== Data <sec-data>

The solver's solutions of the training layouts can be given to the learner as data. Four interventions do it. In all four the data are the solver's solutions, played from the true start states; they differ in how much the learner still learns by itself (@tab-demonstrations). The fourth, an _imitation loss_ for IPPO and MAPPO, is defined in @app-reward-terms and not run.

#defn[Demonstration replay][On the learners with a replay memory (DQN, VDN, QMIX). The solver plays the training layouts one after another, as an endless stream that does not count as training steps, and one transition of this stream enters the replay memory every $k$ environment steps; $k$ is the strength. There is no separate memory and no fixed share: demonstrations leave the memory like any other transition, and they carry the training reward of the method. The loss is the learner's own; there is no margin loss and no pre-training.]

#defn[DQfD][The published way to learn from demonstrations with a replay memory @hester_deep_2018, on VDN and QMIX. The solver's transitions are kept in a buffer of their own for the whole run and make a fixed share of every batch; a margin loss makes the solver's action worth more than the others; and the learner is first trained on the demonstrations alone, before its first environment step. This pre-training is not counted in the steps of the run. Its settings are in @app-settings.]

#defn[Imitation only][The learner is trained to take the solver's action in the states of the solver's solutions, and on nothing else. It gets no reward and makes no environment step; it gets as many updates as the plain learner makes in its run. It is the control of the group: what copying the solver gives without reinforcement learning.]

None of the four is a new method. Demonstration replay and the imitation loss follow #cite(<lee_improved_2019>, form: "prose"): a centralized exact solution gives demonstrations to a decentralized learner in training only. DQfD is used as published, with the solver in the place of its demonstrator.

== Combinations

Any set of interventions can act in the same run. How several reward terms are scaled to one another is in @app-reward-terms; no run of this paper needs it. Two things cannot be combined: the two start-state interventions, which both decide where an episode starts, and imitation only with anything, since it makes no environment step.

= Experimental setup <sec-setup>

This section gives the layouts, the learners, the methods, the design of each question and the way results are compared. The settings of the runs shown in @sec-results are in @app-settings.

== Layouts <sec-setup-splits>

The layouts of RQ1 are those of @sec-background. A run trains on 500 of them and is tested on 500 others.

- *The 500 test layouts* are the same for every run. They are used for nothing else: no setting of a learner is chosen on them.
- *The training layouts* change with the seed. 5,000 generated layouts, none of which is a test layout, are cut in ten pools of 500, one per seed. The pool of a seed is the same for every learner and every method, so two methods of the same seed train on the same layouts.
- *500 validation layouts*, different from all of these, are the layouts on which the choices are made: the settings of the learners, and every choice that RQ2 and RQ3 draw from the runs of RQ1.

*What a seed changes*: the 500 training layouts, the starting weights of the networks, the random exploration, and the order in which the layouts are drawn in training.

No two layouts of different sets are the same up to a rotation, a mirror or the exchange of the two agents. This was checked on the 6,000 layouts, each under its 16 forms. The only repeated layouts are five pairs inside the 5,000 training layouts.

The other experiments have their own layouts: six hand-written layouts for dead-end termination (@fig-deadend-layouts), generated layouts and the eight hand-written layouts of @fig-kinds-layouts for the short runs of RQ2, and larger generated layouts for RQ4.

== Learners and their settings <sec-setup-tuning>

The settings of each learner are chosen once, on the plain learner on the environment reward, before any intervention is run, and every learner gets the same budget. First, 20 settings drawn from the same ranges are each tried in one run of the RQ1 design and scored by joint success on the validation layouts. One run says little about a setting: three seeds of the plain VDN of the first runs give 0.21, 0.15 and 0.07. So the three best settings are run on two more seeds, and the setting with the best mean over its three seeds is kept: 26 runs a learner, 130 in all. On IPPO and MAPPO the best setting gives the plain learner 0.01 and 0.09 (mean of the three seeds). These two learners are reported as learners whose plain version does not learn in this budget, and RQ1 is run on DQN, VDN and QMIX. The settings kept give the plain learner 0.52 on DQN, 0.44 on VDN and 0.25 on QMIX, the mean of the three seeds. The setting kept is used in every run of that learner in RQ1, on both rewards (@tab-settings-tuned).

The short runs of RQ2 last 50,000 steps, for which these settings are too slow; they have settings of their own, chosen in the same way (@app-settings).

No setting of a learner depends on the method added to it, so every method is compared on the same learner. The tuning runs have seeds of their own, as #cite(<eimer_hyperparameters_2023>, form: "prose") recommend, because settings can overfit the seeds they are chosen on. They trained on the first pool of 500 training layouts, which is also the pool of seed 0 of RQ1, and one of the 130 runs, on IPPO, was cut before its end.

== Methods <sec-setup-methods>

A method is what is added to a learner in a run. *The plain learner* has nothing added and is the baseline of every comparison. *The interventions* (@sec-interventions) are added to it one at a time. Eleven of the twelve are evaluated, since the imitation loss is made for IPPO and MAPPO. *Dead-end termination* is added to the plain learner only, so the other interventions are measured without it.

*The two rewards.* In RQ1 and RQ2 the plain learner and each of the five reward interventions are run on both rewards (@sec-reward), so that an intervention is compared with the plain learner on its own reward. The start-state interventions and those on the data do not change the reward; they are run on the environment reward, and in the short runs of RQ2 on joint exit only too.

*Strengths.* Each intervention has one strength, set by hand, the same on every learner and on both rewards (@tab-params). No other value is tried (@sec-limitations).

== RQ1: design <sec-setup-rq1>

Every run trains on the 500 layouts of its seed for 2,000,000 environment steps and is evaluated on the 500 test layouts. There are 10 seeds. On each of DQN, VDN and QMIX the methods are: the plain learner on both rewards; the plain learner with dead-end termination; the five reward interventions, each on both rewards; jump-start and the reverse curriculum; demonstration replay; and imitation only. That is 17 methods on each learner. DQfD is added on VDN and QMIX, which makes 53 runs a seed.

Each run is measured on fit, on generalization and on learning speed (@sec-setup-metrics). At the end of a run, the result of the greedy policy is also kept layout by layout, on its 500 training layouts, on the 500 validation layouts and on the 500 test layouts: RQ2 and RQ3 use it.

== RQ2: design <sec-setup-rq2>

RQ2 asks on which layouts each intervention helps or hurts, and on which reward. A layout is described by properties computed without any training, by the solver and by random play (@tab-properties). The question is answered in two ways.

#figure(
  table(
    columns: 3,
    align: (left, left, left),
    table.header([Property], [What it is], [Range]),
    [Length of the solution], [the fewest joint steps from the start to joint success, #Ts of the start], [3 to 20],
    [Way to the beam], [the fewest steps before the helper stands in its beam], [1 to 11],
    [Early exit], [the fewest steps before the helper can exit alone, which is a dead end], [1 to 10],
    [Temptation], [how many steps before joint success the helper could already have exited alone], [0 to 19],
    [Delay], [the fewest steps, over all the shortest solutions, that come after the last step an agent spends inside the blocked beam], [1 to 10],
    [Waiting], [the fewest steps of a shortest solution in which an agent that has not exited keeps its tile], [0 to 7],
    [Dead ends], [the number of reachable dead ends], [2 to 36],
    [Dead ends in random play], [the share of episodes that enter a dead end when both agents act at random], [0.00 to 0.96],
    [Deaths in random play], [the share of episodes in which an agent dies when both agents act at random], [0.11 to 1.00],
    bottomrule,
  ),
  caption: [The properties of a layout, all computed from the layout without training: the first seven by the solver, the last two by random play. Range: lowest and highest value over 600 of the training layouts (200 for random play, 300 episodes a layout).],
) <tab-properties>

@app-properties reads each property off one layout, step by step, and shows how much the generated layouts differ.

*On the layouts of RQ1.* Every run of RQ1 gives, for each layout, whether its final policy solves it. For an intervention and a layout, the _gain_ is the share of the runs that solve the layout with the intervention minus the same share for the plain learner on the same reward. The gain is read against one property at a time. The properties go together, so a logistic model also says how the gain changes with a property when the others are fixed, with intervals and no test (@app-rq2-model).

The same results say whether the best intervention depends on the layout: the intervention that the properties predict to be the best for a layout is compared with the best single one, given to every layout. The choice is made on some seeds and validation layouts and scored on the others. This is described, not tested.

*Learning one layout.* How fast a layout is learned cannot be read from runs that train on 500 layouts at once. So short runs train on one layout only, for 50,000 environment steps, with DQN, VDN and QMIX. They use 60 generated training layouts, chosen so that the properties vary as independently of one another as possible (@app-properties), with two seeds each, and the eight hand-written layouts of @fig-kinds-layouts, with ten. The hand-written layouts are cases that the generator does not produce: a helper that starts in its beam, a helped agent that walks several steps inside the beam, two lasers. Ten methods are run on each layout, each on both rewards: the plain learner, without and with dead-end termination, the five reward interventions, jump-start, the reverse curriculum, and demonstration replay. That is 7,200 runs on the generated layouts and 4,800 on the hand-written ones.

Every 1,000 steps the greedy policy plays the layout once, without solver or intervention. Policy and environment are deterministic, so the layout is solved or not at that evaluation. The score of a run is the _share of the run during which the layout is solved_, the share of its evaluations that solve it: 1 when the layout is solved from the first evaluation on, 0 when it never is. A method that learns faster, or loses the solution less often, has a larger share. On the generated layouts a linear model says how the gain in this score changes with each property (@app-rq2-model).

== RQ3: design <sec-setup-rq3>

*A first indication* comes from the runs of RQ1. For each learner we count the validation layouts that at least one single intervention solves. Several runs together solve more layouts than one run even when they use the same intervention, so the same number of runs of the best single intervention, with different seeds, is counted too.

*The combinations.* A pilot of three combinations, on the three learners with three seeds, decides which get ten seeds: those whose generalization on the validation layouts is above that of the best single intervention on the same seeds. The three pair interventions that did well alone in the first seven seeds of RQ1, on the validation layouts: the reverse curriculum with the crossings potential on joint exit only; the reverse curriculum with demonstration replay; and the crossings potential on joint exit only with demonstration replay. Each has one reward term at most, so nothing is scaled.

*One intervention per layout.* One network is trained on all the layouts of its seed, but each training layout has one intervention only: the reverse curriculum or the crossings potential on joint exit only, chosen before the run from the properties of the layout (@app-per-layout). So three ways of using the same two interventions are compared: the best one alone, both on every layout, and one per layout. This method was added after the test layouts were opened for RQ1 and RQ3. Its rule, its number of runs and its two comparisons were fixed before any of its results, and its scores are on the validation layouts, which also gave the rule. #later[Its scores on the test layouts need a second opening: to decide, and to say here.]

== RQ4: design <sec-setup-rq4>

RQ4 takes the design of RQ1, with fewer methods and fewer seeds, to layouts made by the same generator at a larger size: $7 times 7$ grids with three agents and two lasers, certified to require cooperation. With three agents a layout can require cooperation in several ways, so the layouts are sorted by the kind that they require, over every solution within the time limit:

- *chain*: an agent that is helped helps another one in turn;
- *two helpers*: one agent must be helped by the two others;
- *one helper*: one agent must help the two others;
- *mutual*: two agents must help each other.

A layout is kept only if it requires exactly one of the four, and only if it is not a rotated or mirrored copy of another one, the agents exchanged or not. Each kind has 3,000 layouts and is studied apart: a run trains on 500 layouts of one kind and is evaluated on 500 others of the same kind, with the training layouts of its seed, as in RQ1. Nothing is chosen on these layouts. The methods are the plain learner on the environment reward and the four interventions with the best generalization in RQ1, each on the reward where it does best, chosen on the validation layouts. They are the crossings potential and the step penalty on joint exit only, the reverse curriculum, and the cooperation bonus on the environment reward. On the four kinds and DQN, VDN and QMIX with five seeds, that is 300 runs. The time limit is 25 steps and the learners keep the settings of the $5 times 5$ layouts: they are not chosen again at this size. With three agents the solver computes #Ts for every placement of the agents on the free cells, before training.

*The test.* For each of the four kinds, each of the four interventions is compared with the plain learner on the environment reward, also the two that are on joint exit only: it is the only plain learner run here, and the better one on the $5 times 5$ layouts. The test and the rule are those of RQ1 (@sec-setup-stats), with 15 pairs of learner and seed a comparison, and the 16 comparisons are one family. An intervention "still helps on a kind" only if its test on that kind passes. Five seeds are few: a comparison that is not separated may still hide an effect. The kinds are not tested against one another. This test was fixed on 29 December 2026, after the runs were started and before any of them had finished or any of their scores was read.

=== A case study: level 6 of LLE <sec-setup-level6>

Next to these pools we train on one layout taken from earlier work: level 6 of the LLE article @molinghen_laser_2024, a $13 times 12$ grid with four agents and three lasers, without its gems (@fig-level6). Its shortest joint solution has 21 steps, with six crossings of a blocked beam, and its time limit is 78 steps. The runs are nine methods on DQN, VDN and QMIX with five seeds, 1,000,000 steps each: the plain learner, the five reward interventions, jump-start and the reverse curriculum on the environment reward, and #Ts shaping on joint exit only too. The learners use the settings of an earlier experiment on this level @molinghen_challenges_2026[section 3.4], where no learner gets the four agents out. The design of the $5 times 5$ layouts did not carry over as it was: #Ts is computed in another way, and the strength of the step penalty and the discount of the two potentials were changed after the first seed (@app-level6-problems).

Every 10,000 steps the greedy policy plays the level once, and passes or not. The results are described and not tested. They say how one layout is learned, not generalization, and since the size, the agents and the lasers change at once, not which of the three makes it harder.

== Metrics and evaluation <sec-setup-metrics>

*Joint success* is the primary metric. A policy is evaluated greedily, with the environment reward, from the true start state, with the time limit of the layout and no solver, one episode per layout. Ties between actions go to the lowest action index.

In RQ1 a run is evaluated every 50,000 steps on its 500 training layouts and on the 500 validation layouts. The _run score_ is the mean over the last five evaluations (1.80 to 2.00 million steps). _Fit_ is the run score on the training layouts. _Generalization_ is the run score on layouts never trained on: the validation layouts during the study, the test layouts for the numbers reported, computed once from the saved networks. _Learning speed_ is the number of steps before a run reaches a fixed level of joint success on the validation layouts; we give it for two levels, 0.3 and 0.5, which were chosen after the runs of RQ1. The _gap_ is fit minus generalization, on the test layouts when a number is reported. Every run has the same number of steps, and in the first runs the curves still rise at 2,000,000 steps, so a higher generalization can come from a learner that is only faster. We therefore also report _generalization at equal fit_: the generalization of a method at the first evaluation where its fit reaches the final fit of the plain learner, for the same learner, reward and seed, so on the same training layouts. The plain learner is read by the same rule, and a run that never reaches that fit has none. Learning speed and generalization at equal fit are described, not tested.

*Longer runs.* To see whether the plain learner catches up, it is also trained for 6,000,000 steps, three times longer, and so are the crossings potential on both rewards and the reverse curriculum, on the three learners with the first three seeds of RQ1: 36 runs, each a run of RQ1 continued with the same schedules. If an intervention is only faster, its difference with the plain learner goes towards 0 when the plain learner has reached the same fit. With nine pairs of learner and seed this is described and not tested, and it was decided after the results of RQ1. #later[Planned, not started: seeds 3 to 9, 84 more runs, for a test. It was fixed on 31 December 2026, after seed 0 of the longer runs had been read and before any run of seeds 3 to 9. On these seven seeds only, each of the three interventions is compared with the plain learner on the environment reward, on joint success at 6,000,000 steps (mean of the last five evaluations) on the validation layouts, with the paired test and the rule of RQ1: 21 pairs, one family of 3 comparisons, margin 0.03. Seeds 0 to 2 stay described. The three interventions were chosen on the same validation layouts, at 2,000,000 steps.]

== Statistics and "better" <sec-setup-stats>

For a pair of learner and method we report the mean with a 95% bootstrap interval over seeds @agarwal_deep_2021; the figures of the final scores show every seed. A run is never dropped for a bad score. _Tested_ always means compared by the rule below; _described_ means given as numbers, with intervals where possible, without that rule.

A comparison of method A with method B uses a permutation test on the difference of mean run scores, exact when the number of arrangements allows it and with 200,000 random permutations otherwise. A is *better* than B only if both hold:
+ the $p$-value, corrected for the number of tests of its family (Holm), is below 0.05;
+ the interquartile mean (IQM) of A is at least 0.03 above that of B.
The first condition says the difference is unlikely to come from the seeds; the second that it is large enough to matter. Otherwise the result is "not separated", which does not mean "equal". It covers two cases, and we say when it is the second: the $p$-value is not below 0.05, or it is, but the difference is under the margin, a small difference that the seeds alone do not explain. The margins are set by hand: 0.03 of joint success is 15 of the 500 layouts, and 0.1 of a short run is a tenth of it. Both were fixed in November 2026, before the runs reported here. A test is made only when all seeds of both methods are finished; until then it counts in its family as not passed, so that reading the figures seed by seed does not make any test easier. Choices of test, seed count and reporting follow #cite(<colas_how_2018>, form: "prose"), #cite(<colas_hitchhikers_2019>, form: "prose"), #cite(<patterson_empirical_2024>, form: "prose") and #cite(<gorsane_towards_2022>, form: "prose")#[;] results over few seeds vary a lot @henderson_deep_2018, and comparisons are reported with intervals @jordan_evaluating_2020.

In RQ1 two methods of the same learner and seed train on the same 500 layouts. The difference between two methods is therefore taken run by run, for each learner and each seed, and the test permutes the sign of these differences. The learners are taken together: a method that runs on the three learners has 30 differences, and DQfD 20. Since the runs are paired, the second condition is read on the mean of these differences: it must be at least 0.03. With ten differences a test on each learner alone could not pass the correction, so for each learner we report the mean difference with its 95% bootstrap interval, as a number and not as a test. The three learners of a seed train on the same 500 layouts, so their differences may not be independent. As a check, made after the results, the comparisons of RQ1 are made again with one value per seed, the mean of its learners. RQ3 and RQ4 use the same paired test.

The baseline of a comparison is the plain learner on the same reward as the method: the plain learner on joint exit only for an intervention on joint exit only.

#figure(
  text(size: 8.8pt, table(
    columns: 3,
    align: (left, left, right),
    table.header([Family], [Comparisons], [Tests]),
    [Dead-end termination], [termination against plain, on each of six layouts and five learners], [30],
    [RQ1], [each method against plain on its reward (imitation only against plain on the environment reward)], [16],
    [The two rewards], [plain and each reward intervention, joint exit only against environment reward], [6],
    [RQ2, hand-written layouts], [each of nine methods against plain on its reward, on each of eight layouts and two rewards], [144],
    [RQ3], [the combination that passes the pilot against the best single intervention], [1],
    [RQ3, one per layout], [against the best single intervention, and against the combination], [2],
    [RQ4], [each of four interventions against plain on the environment reward, on each of four kinds], [16],
    bottomrule,
  )),
  caption: [The comparisons that are decided by the rule. Each family is corrected for multiple tests on its own. RQ1, the two rewards, RQ3 and RQ4 are paired by learner and seed, with the learners together, on joint success on unseen layouts; the two others are on the share of the run during which the layout is solved. Everything else is described with intervals.],
) <tab-families>



An intervention "is better on unseen layouts" only if its test against plain passes, the learners taken together. This is a statement about the scores after 2,000,000 steps: it does not say whether the intervention generalizes better or only learns faster, which we read, without a test, from the scores at equal fit and from the longer runs (@sec-setup-metrics). For one learner we say what the interval of its difference shows. An intervention "does better on joint exit only" only if its test in the family of the two rewards passes. "Putting interventions together helps" only if the best way of doing it is better than the best single intervention; an intervention "hurts" only if plain is better than it. Fit, the gap and learning speed are reported as numbers with intervals.

On the hand-written layouts of RQ2 the runs of a method and of the plain learner are pooled over the learners and the seeds, 30 runs a side, the labels are permuted within each learner only (100,000 random permutations), and the margin is 0.1, a tenth of a run. The dead-end termination experiment uses the same margin, on each learner.

The order of the experiments and the compute they took are in @app-settings.

= Results <sec-results>

The runs of RQ1, RQ3 and the short runs of RQ2 use the settings chosen in @sec-setup-tuning. The dead-end termination experiment uses settings set by hand, and level 6 those of an earlier experiment (@app-settings). The larger layouts of RQ4 have no result yet; the figures planned for them are drawn with invented values in @app-examples.

== Dead-end termination <sec-results-deadend>

A first experiment shows what dead-end termination changes where dead ends are easy to reach: six hand-written layouts, one per run, the five learners and ten seeds, with settings set by hand (@app-deadend). The layout is solved during 0.32 of the run with termination, against 0.08 for the plain learner. By the rule of @sec-setup-stats termination is better than the plain learner in 13 of the 30 pairs of layout and learner, and worse in none.

== RQ1 <sec-results-rq1>

The scores and the tests are on the 500 test layouts, opened once, after every run of RQ1 and RQ3 was finished (@fig-rq1-final, @tab-rq1). The 22 verdicts are the same as on the validation layouts, where the scores are 0.01 to 0.03 higher. What is read along training stays on the validation layouts, because only the last five networks of a run are kept. The two tables of tests, the learning curves and three more readings are in @app-rq1.

#let rq1-tests = csv("/results/rq1/tests.csv", row-type: dictionary)
#let signed(v) = { let x = calc.round(float(v), digits: 2); if x < 0 { sym.minus } else { "+" }; str(calc.abs(x)) + if calc.fract(calc.abs(x) * 10) == 0 and calc.fract(calc.abs(x)) != 0 { "0" } else if calc.fract(x) == 0 { ".00" } }
#let test-rows(family) = for r in rq1-tests.filter(r => r.family == family).sorted(key: r => -float(r.diff_mean)) {
  let p = float(r.p_holm)
  (
    r.method.replace("T* shaping", "T\u{2217} shaping") + if family == "interventions" and r.reward == "joint exit only" { ", joint exit only" },
    ..("DQN", "VDN", "QMIX").map(l => if r.at(l + "_diff") == "" [not run] else { signed(r.at(l + "_diff")) }),
    [#signed(r.diff_mean) (#signed(r.diff_low) to #signed(r.diff_high))],
    if p < 0.001 [< 0.001] else { str(calc.round(p, digits: if p < 0.1 { 3 } else { 2 })) },
    r.verdict,
  )
}


#let rq1-baseline = csv("/results/rq1/baseline.csv", row-type: dictionary).filter(r => not (r.method == "plain" and r.reward == "environment reward"))
#let plain-number(v) = signed(v).slice(1)
#let with-interval(mean, low, high) = if mean == "" [not run] else [#signed(mean) \ #text(size: 6.8pt)[#signed(low) to #signed(high)]]


#let verdict-of(r) = { let t = rq1-tests.find(t => t.family == "interventions" and t.method == r.method and t.reward == r.reward); if t == none [baseline] else { t.verdict } }
#figure(
  text(size: 8.2pt, table(
    columns: (1fr,) + (auto,) * 7,
    align: (left, right, right, right, right, right, right, left),
    inset: (x: 4pt, y: 2.8pt),
    table.header([Method], [Success], [DQN], [VDN], [QMIX], box[Together (95% interval)], [Gap], [Tested]),
    ..rq1-baseline.map(r => (
      r.method.replace("T* shaping", "T\u{2217} shaping") + if r.reward == "joint exit only" { ", j.e.o." },
      plain-number(r.joint),
      ..("DQN", "VDN", "QMIX").map(l => if r.at(l + "_diff") == "" [not run] else { signed(r.at(l + "_diff")) }),
      box[#signed(r.diff) (#signed(r.diff_low) to #signed(r.diff_high))], plain-number(r.gap), box(verdict-of(r)),
    )).flatten(),
    bottomrule,
  )),
  caption: [RQ1 on the test layouts, ten seeds; j.e.o.: on joint exit only. _Success_ is the mean of the three learners, and _gap_ joint success on the training layouts minus on the test layouts; the plain learner on the environment reward has 0.43 and 0.29. The four columns of differences are with this plain learner, whatever the reward of the method: made after the tests, described. _Tested_ is the verdict of the rule of @sec-setup-stats against the plain learner on the _same_ reward, the learners together. DQfD is run on VDN and QMIX. Intervals for each learner and $p$-values are in @tab-rq1-tests and @tab-rq1-baseline.],
) <tab-rq1>

#figure(
  image("/results/rq1/final.png", width: 100%),
  caption: [RQ1, mean of ten seeds. Joint success at the end of training (mean of the last five networks) for each method and learner: on the 500 test layouts (bars; dots are the seeds) and on the 500 layouts the run trains on (black marks). The dotted line is the plain learner on the environment reward.],
) <fig-rq1-final>

*Against the plain learner.* On the environment reward the plain learner ends at 0.54 on DQN, 0.42 on VDN and 0.33 on QMIX. By the rule of @sec-setup-stats, the learners taken together, twelve of the sixteen methods are better than the plain learner on their reward: the five reward terms on both rewards, jump-start and the reverse curriculum. Demonstration replay, DQfD and dead-end termination are not separated from it, and imitation only is worse. This count depends on the baseline. Five of the twelve are on joint exit only, where the plain learner barely learns (0.11).

*Against one baseline.* @tab-rq1 compares every method with the plain learner on the environment reward, the better of the two plain learners (0.43). This comparison was made after the tests, so it is given with intervals and without verdicts. Nine of the twelve methods stay above this baseline: the five reward terms on the environment reward, jump-start, the reverse curriculum, and the crossings potential and the step penalty on joint exit only. On joint exit only, the intervals of #Ts shaping (+0.05) and of the cooperation bonus (+0.06) contain 0, and PBRS is below the baseline (−0.14). The highest means are the crossings potential on joint exit only and the reverse curriculum (0.63 each). The reverse curriculum is above the plain learner in each of the 30 pairs of learner and seed.

*Learner by learner.* The effect depends on the learner (@tab-rq1). On QMIX, whose plain learner is the lowest (0.33), the nine methods gain between 0.16 and 0.35. On VDN they gain between 0.08 and 0.21, and the interval of #Ts shaping contains 0. On DQN, whose plain learner is the highest (0.54), the gains are small: 0.10 for the reverse curriculum, 0.06 for the crossings potential on joint exit only, 0.05 on the environment reward, 0.04 for jump-start. There #Ts shaping gains nothing, and PBRS loses 0.06 (interval −0.08 to −0.03), although both are better with the learners together. Demonstration replay gains 0.06 on DQN and loses 0.21 on VDN. So the size of a gain follows how much the plain learner leaves to gain.

*The plain learner is still improving.* Part of these gains is a matter of time. On the validation layouts, the plain learner on the environment reward gains 0.02 on DQN, 0.05 on VDN and 0.08 on QMIX between the last five evaluations and the five before them, 250,000 steps earlier. The crossings potential on joint exit only gains 0.01 or less in the same time on each learner, and the reverse curriculum 0.00 on DQN and QMIX and 0.02 on VDN. The two learners on which the gains are large are thus those whose plain version is furthest from finished. The gains on DQN, at most 0.10, are the least exposed to this, though the plain DQN still rises a little too.

*The two rewards.* The plain learner on joint exit only learns little: it ends at 0.11, and at 0.04 or below in 17 of its 30 runs. "Better than the plain learner" therefore says less on this reward: PBRS on joint exit only is better than its baseline and still below the plain learner on the environment reward (0.29 against 0.43). Which reward is better depends on the term. The crossings potential and the step penalty do better on joint exit only; for the step penalty the result is at the limit of the rule ($p = 0.048$ after correction, difference +0.04); the plain learner, #Ts shaping, the cooperation bonus and PBRS do worse.

*The gap stays.* At the end of training the plain learner solves 0.72 of its training layouts and 0.43 of the test layouts, a gap of 0.29. The reverse curriculum has a gap of 0.28 and the crossings potential on joint exit only of 0.30, but both solve more than 0.9 of their training layouts. Among the nine methods the gap goes from 0.24, for jump-start, which fits less (0.80), to 0.38 for #Ts shaping and PBRS. So no intervention closes the gap: what they raise first is the number of training layouts solved, and the new layouts follow. Imitation only solves all its training layouts and 0.20 of the test layouts, a gap of 0.80.

#figure(
  image("/results/rq1/equal-fit.png", width: 100%),
  caption: [RQ1, the three learners together. Joint success on the validation layouts minus that of the plain learner on the same reward: at the end of training (open marks) and at equal fit (filled marks), with 95% bootstrap intervals over the pairs of learner and seed. In brackets, the number of runs that reach the final fit of the plain learner, when not all do; the filled mark is the mean of those runs. The scales of the two panels differ.],
) <fig-rq1-equal-fit>

*Better, or only faster.* This paragraph is on the validation layouts. @fig-rq1-path follows each method along training. The cooperation bonus, the crossings potential and the step penalty, on the environment reward, go along nearly the same line as the plain learner, and end further on it. The reverse curriculum and jump-start are above that line on the three learners: for the same number of training layouts solved, they solve more new ones. #Ts shaping is below it. At equal fit most of the gains therefore go away (@fig-rq1-equal-fit). On the environment reward the reverse curriculum keeps a gain of 0.08 over the plain learner (interval 0.06 to 0.11; it was 0.20 at the end of training), and so does jump-start (0.08, 0.06 to 0.11), but only 22 of its 30 runs reach the fit of the plain learner. The crossings potential, the cooperation bonus, the step penalty and PBRS are within 0.02 of the plain learner: with the fit it reaches at the end, they generalize about as well as it does. They get there sooner, after a median of 975,000 to 1,400,000 steps against 1,900,000, so these four are faster learners more than better ones. #Ts shaping, dead-end termination and the methods that learn from demonstrations are below the plain learner at equal fit, imitation only by 0.27. On joint exit only the five terms stay above it, the crossings potential the most (0.11), but the fit compared is low there, 0.27 on average.

*With and without the solver.* The cooperation bonus uses no solver and pays the same crossing as the crossings potential. On the environment reward the two are close: 0.56 and 0.58 on the test layouts, a difference of 0.01 (interval −0.01 to +0.04), and #Ts shaping, which uses the solver on every step, is at 0.54. So on this reward the solver's terms bring no clear gain over a bonus that needs no solver. The solver is behind the two highest means, the crossings potential on joint exit only and the reverse curriculum. @tab-rq1-solver puts numbers on this. When both are paid on joint exit only, the crossings potential is above the bonus by 0.14, in all of the 30 pairs. The two pay the same crossing, but the solver is not the only difference: the potential also takes its pay back when a crossing is undone, and the bonus does not. The best method without a solver is the bonus on the environment reward (0.56). The crossings potential on joint exit only and the reverse curriculum are both 0.07 above it, in 28 and 26 of the 30 pairs. So what the solver adds here, over the best of the two controls, is about 0.07 after 2,000,000 steps. These comparisons were chosen after the results: they have intervals and are not tests. No exploration method without a solver is run, so a stronger control could make the difference smaller.

#let rq1-solver = csv("/results/rq1/solver.csv", row-type: dictionary)
#figure(
  text(size: 8.6pt, table(
    columns: (1fr, 1fr) + (auto,) * 5,
    align: (left, left, right, right, right, right, right),
    table.header([With the solver], [Without], [DQN], [VDN], [QMIX], box[Together (95% interval)], [Pairs above]),
    ..rq1-solver.map(r => (
      r.method + if r.reward == "joint exit only" { ", joint exit only" },
      r.against + if r.against_reward == "joint exit only" { ", joint exit only" },
      ..("DQN", "VDN", "QMIX").map(l => signed(r.at(l))),
      box[#signed(r.diff) (#signed(r.diff_low) to #signed(r.diff_high))],
      box[#r.above of #r.pairs],
    )).flatten(),
    bottomrule,
  )),
  caption: [RQ1, interventions that use the solver against the cooperation bonus, which does not: difference of joint success on the test layouts after 2,000,000 steps, paired by learner and seed. On the environment reward unless said otherwise. Chosen after the results: described, not tested.],
) <tab-rq1-solver>

*The interventions on the data fail in some runs.* Demonstration replay ends at 0.12 or below in eight of its 30 runs (six on VDN, two on QMIX), and DQfD at 0.00 in two of its ten on VDN, while replay on DQN is at 0.56 to 0.62 in the ten seeds. Two checks outside the study point to the settings of the learner (@app-rq1). The verdict "not separated" on demonstration replay is therefore a verdict on replay with these settings.















== RQ2 <sec-results-rq2>

*On the layouts of RQ1.* @fig-rq2-gain-test shows the gain of three interventions, the mean of the learners, without a model. The crossings potential on joint exit only gains 0.66 on layouts whose solution has 4 steps or fewer, and 0.12 when it has 11 or more. The reverse curriculum gains about 0.2 up to 9 steps, then less. #Ts shaping gains about 0.1 everywhere except on the longest solutions. These gains are taken over two different baselines, the plain learner on each reward. In joint success itself, the crossings potential on joint exit only and the reverse curriculum are alike at every length: 0.86 and 0.87 on the shortest solutions, 0.12 and 0.10 on the longest. On the longest solutions no intervention gains much: a layout with a long solution stays hard for a policy that has not trained on it, whatever the intervention.

The models of @app-rq2-model, which hold the other properties fixed, find few effects: of their 376 products of a method with a property, 67 have an interval that leaves 0 on the test layouts, where about 19 would by chance. The clearest is again the length of the solution.

*Choosing the intervention by the layout.* This choice is made and scored on the validation layouts. Giving each layout the intervention that its properties predict to be the best does no better than giving every layout the best single one: the difference is #sym.minus;0.004 on DQN, +0.008 on VDN and #sym.minus;0.002 on QMIX, the mean of the ten seeds, each scored with a choice made on the nine others and on other layouts.

#figure(
  image("/results/rq2-properties/gain.png", width: 88%),
  caption: [RQ2 on the test layouts: the gain of three interventions (rows) over the plain learner on the same reward, against three properties of the layout (columns). One dot per layout, the mean of DQN, VDN and QMIX and of ten seeds; the line is the mean gain of the layouts of each value, with its 95% bootstrap interval over layouts, and the rare values at the two ends are put together. The interventions and the properties were chosen before the test layouts were opened.],
) <fig-rq2-gain-test>

*Learning one hand-written layout.* The short runs on the eight hand-written layouts are tested (@fig-rq2-gain; the learning curves, and each learner alone, are in @app-results). Of the 144 comparisons with the plain learner on the same reward, 64 are better, 2 are worse and 78 are not separated.

_Which interventions._ Demonstration replay is better than the plain learner on seven of the eight layouts on each reward, all but hazard. Jump-start is better on six layouts on each reward; #Ts shaping and the reverse curriculum are better on five on the environment reward and on seven on joint exit only. The plain learner with dead-end termination is not separated from the plain learner on any layout, on either reward.

_On which reward._ The crossings potential, the step penalty and the cooperation bonus are better than the plain learner on no layout on the environment reward, and on seven, four and three layouts on joint exit only. Part of this comes from the baseline, which solves its layout during 0.34 of the run on the environment reward and 0.27 on joint exit only. But the three terms also solve more on joint exit only in absolute value: 0.56 of the run against 0.43, 0.45 against 0.35, and 0.44 against 0.39. PBRS is better nowhere, and goes the other way: 0.26 against 0.41. The two rewards are not tested against each other here.

_On which layouts._ The largest gains are on late help and crossed exit, two of the layouts that the plain learner solves least: demonstration replay adds 0.59 to 0.75 of the run there. On hazard almost nothing helps: only jump-start and the reverse curriculum are better, on the environment reward, by 0.13 and 0.16. The two comparisons that are worse are both PBRS on hazard, by 0.11 on the environment reward and 0.30 on joint exit only.

#figure(
  image("/results/rq2-short-runs/gain.png", width: 100%),
  caption: [RQ2, hand-written layouts, DQN, VDN and QMIX together, ten seeds: the share of the run during which the layout is solved, method minus the plain learner on the same reward (blue: more, red: less). Rows are methods, columns layouts; the first row of each part is the plain learner's own share. Bold with a star: better or worse than the plain learner by the rule of @sec-setup-stats; grey: not separated.],
) <fig-rq2-gain>

*Learning one generated layout.* On the 60 generated layouts, each trained on alone with two seeds, one property counts more than the others: the length of the solver's shortest solution (@tab-rq2-length). The plain learner on the environment reward solves its layout during 0.48 of the run when the solution has at most 5 steps, and during 0.03 when it has 12 or more. The interventions fall into two groups. #Ts shaping, jump-start, the reverse curriculum and demonstration replay still solve the long layouts during 0.24 to 0.54 of the run on the environment reward, and 0.39 to 0.56 on joint exit only. The crossings potential, the cooperation bonus, the step penalty, PBRS and dead-end termination fall with the plain learner, to 0.04 or less on both rewards.

The linear models of @app-rq2-model say the same on both rewards and on each learner taken alone. Choosing the method of each layout from its properties does no better here either: 0.638 of the run solved, against 0.639 for the best single method on every layout, both chosen on the 59 other layouts.

#let length-table = csv("/results/rq2-generated-layouts/length.csv")
#let length-names = (
  plain: [Plain], dead_end_stop: [Plain, dead-end termination], tstar: [#Ts shaping], stages: [Crossings potential], help_bonus: [Cooperation bonus],
  step_penalty: [Step penalty], pbrs: [PBRS], jump_start: [Jump-start], reverse: [Reverse curriculum], demos: [Demonstration replay],
)
#let length-cells(method, reward) = {
  let row = length-table.find(r => r.at(0) == method and r.at(1) == reward)
  range(2, 6).map(i => {
    let digits = str(calc.round(float(row.at(i)) * 100))
    [0.#("0" * (2 - digits.len()))#digits]
  })
}
#figure(
  text(size: 8.6pt, table(
    columns: (1fr,) + (auto,) * 8,
    align: (left,) + (right,) * 8,
    inset: (x: 4pt, y: 3.2pt),
    table.header(
      [], table.cell(colspan: 4, align: center)[Environment reward], table.cell(colspan: 4, align: center)[Joint exit only],
      [Steps of the solution], ..([5 or fewer], [6 to 8], [9 to 11], [12 or more]) * 2,
    ),
    ..length-names.pairs().map(((k, name)) => (name, ..length-cells(k, "environment reward"), ..length-cells(k, "joint exit only"))).flatten(),
    bottomrule,
  )),
  caption: [RQ2, the 60 generated layouts: share of the run during which the layout is solved, by length of the solver's shortest solution (13, 15, 18 and 14 layouts). Mean of the layouts, of DQN, VDN and QMIX, and of two seeds.],
) <tab-rq2-length>





== RQ3 <sec-results-rq3>

*The count* (validation layouts). In one seed of RQ1, 0.92 of the layouts are solved by at least one of fourteen interventions (all those of RQ1 but imitation only and DQfD), on each of the three learners; the best single one solves 0.68 of them on DQN, 0.69 on VDN and 0.74 on QMIX. (A run solves a layout here when at least three of its last five networks do.) But ten runs of the best single intervention, one per seed, also solve 0.94, 0.94 and 0.95 together, and the ten best interventions, each on another seed, 0.93, 0.92 and 0.93. So the count gives no sign that the interventions complement one another.

*The pilot* (validation layouts). On its three seeds, the reverse curriculum with the crossings potential on joint exit only reaches 0.667, the mean of the three learners, against 0.653 for the best single intervention, the crossings potential on joint exit only: it passes and gets the ten seeds. The two combinations with demonstration replay do not pass: 0.49 with the reverse curriculum and 0.46 with the crossings potential. Like replay alone, they end at 0.04 or below in some runs: two of three seeds of VDN with the reverse curriculum, and one seed of VDN and one of QMIX with the crossings potential.

*Ten seeds.* On the test layouts the combination reaches 0.66, against 0.63 for the crossings potential on joint exit only and 0.63 for the reverse curriculum (@fig-rq3-final). Its difference from the best single intervention is +0.023 (95% interval +0.011 to +0.035; $p = 0.001$, 30 pairs; +0.015 on the validation layouts): it is unlikely to come from the seeds alone, but it is below the margin of 0.03, so by the rule of @sec-setup-stats the two are not separated. The difference is +0.029 on DQN, +0.013 on VDN and +0.027 on QMIX. On DQN and VDN the reverse curriculum is the better of the two alone, and against it the combination is at #sym.minus;0.002 and +0.008: there, putting them together adds nothing clear. The three seeds of the pilot are among the ten; on the seven others the mean difference is +0.022.

#figure(
  image("/results/rq3/final.png", width: 88%),
  caption: [RQ3, ten seeds: joint success on the test layouts at the end of training, for the plain learner, the two interventions of the combination, each alone, and both together. Dots are seeds; the number is the mean.],
) <fig-rq3-final>

*One intervention per layout.* It does worse than the interventions it is made of. Its mean joint success on the validation layouts is 0.44, against 0.66 for the best single intervention, a difference of -0.22 (95% interval -0.28 to -0.16), and 0.67 for the combination, a difference of -0.23 (-0.29 to -0.18). Both tests say worse ($p < 0.001$ after correction, 30 pairs). The loss is large on DQN and VDN and small on QMIX. When, in a second version, the solution pays the same total on every layout, joint success is 0.49, still 0.16 below the best single intervention: the difference of total explains about half of the loss on VDN and none of it on DQN. The scores of each learner, and what the networks expect on each kind of layout, are in @app-per-layout.

== RQ4 <sec-results-rq4>

The runs on the larger generated layouts are in progress and give no result yet; @fig-example-rq4 is the figure planned for them (@app-examples).

=== Level 6 <sec-results-level6>

The plain learner never passes an evaluation: it gets at most two of the four agents out (@tab-level6, @fig-level6-exit). #Ts shaping and the crossings potential end by solving the level on the three learners. Jump-start and the reverse curriculum depend on the learner, in opposite ways; the cooperation bonus and the step penalty never pass an evaluation.

#figure(
  table(
    columns: 4,
    align: (left, center, center, center),
    table.header([Method], [DQN], [VDN], [QMIX]),
    [#Ts shaping, joint exit only], [67 (5)], [64 (5)], [70 (5)],
    [#Ts shaping], [41 (5)], [62 (5)], [61 (5)],
    [Crossings potential], [57 (5)], [63 (5)], [56 (4)],
    [Reverse curriculum], [12 (1)], [60 (5)], [59 (5)],
    [Jump-start], [65 (5)], [26 (4)], [1 (0)],
    [PBRS], [7 (1)], [43 (3)], [14 (1)],
    [Plain], [0 (0)], [0 (0)], [0 (0)],
    [Cooperation bonus], [0 (0)], [0 (0)], [0 (0)],
    [Step penalty], [0 (0)], [0 (0)], [0 (0)],
    bottomrule,
  ),
  caption: [Level 6: evaluations passed of 100, mean of five seeds; in brackets, the seeds of five that pass at least nine of their last ten evaluations. The reward terms are on the environment reward unless said otherwise.],
) <tab-level6>



= Discussion <sec-discussion>

*What is established.* Three things are tested on layouts never seen in training or on layouts trained on alone; the runs of RQ4 are not finished.

- _After the same number of steps, most interventions solve more unseen layouts than the plain learner_ (@sec-results-rq1). This holds for the three learners together and for 2,000,000 steps, and mostly for the learners whose plain version is weak and still improving.
- _The two best interventions add little to one another_ (@sec-results-rq3). Together they are above the better one by less than the margin of the rule. One per layout does worse, but the two groups of layouts then pay different rewards and nothing in the observation tells them apart, so this is a result about mixing two rewards in one network as much as about choosing an intervention per layout. It is not a result about changing the reward during a run, and it holds for these two interventions and this rule of choice.
- _On one layout, the effect depends on the layout and on the reward_ (@sec-results-rq2). Dead-end termination helps on six layouts built so that a dead end is easy to reach (@sec-results-deadend), and is not separated from the plain learner on the eight others or on unseen layouts.

*When the solver is needed.* A gain over the plain learner is not by itself a gain from the solver: on the environment reward the cooperation bonus, which uses none, does about as well as the crossings potential and #Ts shaping. The solver is behind the results that no control reaches: the two highest means of RQ1, the crossings potential on joint exit only and the reverse curriculum, and, in the short runs, the four interventions that still solve the layouts whose solution is long. In RQ1 the two highest means are 0.07 above the best control (@tab-rq1-solver). These are comparisons of numbers, chosen after the results: the interventions are not tested against one another, and the only controls without a solver are two reward terms.

*Two groups on one layout.* The four interventions that are better on most layouts give the learner the way to the solution, through the solver's plan or through #Ts. The terms that only pay or charge around the crossing help, when they do, on joint exit only. One reading fits this: the environment reward pays an agent that exits alone, and a term that pays the crossing helps once that pay is gone. At the end of the run, exactly one agent is out in 0.37 of the runs of the plain learner on the environment reward, against 0.07 on joint exit only. This is a reading and not a test. Joint exit only also stops charging a death, and no run separates the two changes. PBRS, which also pays around the beam, does not follow the reading.

The 60 generated layouts split the interventions in the same way, and fit the same reading: a term that acts around the crossing says nothing of the steps before and after it, and a long solution has more of them.

*One layout is not generalization.* A learner that solves the layout it trains on may have learned one plan by heart: demonstration replay solves its layout at the end of 0.95 of its runs, which says little about a layout never seen. The two experiments do not agree: PBRS is better than the plain learner on unseen layouts and on none of the eight single layouts. Demonstration replay is the other way round, best on single layouts and not separated from the plain learner on unseen ones, but this one is not evidence: replay fails in eight of its 30 runs of RQ1, probably because of the settings of the learner, and gains on DQN, where it never fails (@sec-results-rq1). The settings of the learners and the length of the runs differ between the two experiments, so the pool of layouts is not the only possible cause for PBRS either.

*Better or faster.* At equal fit, on the environment reward, the gain of the reward terms is gone, and the gap between the training layouts and new ones stays near 0.3 or above for them all (@sec-results-rq1). The plain learner is not finished at 2,000,000 steps, so longer runs could bring it closer. #later[Such runs are in progress (@sec-setup-metrics).] One reading is that these terms help the learner to solve its training layouts sooner, and that what carries over to a new layout then depends mostly on how many of them it solves. The reverse curriculum and jump-start keep part of their gain: these are the two interventions that change the state in which the learner starts, so it learns from more varied states. Another reading is that their fit, measured from the true start, says less than they have learned, since much of their training starts later in the solution. No run tests either reading.

*A larger layout.* On level 6 two of the three reward terms computed from the solver, #Ts shaping and the crossings potential, end by solving the level on the three learners. The third, the step penalty, never does, nor does the cooperation bonus. It is one layout, with settings from other work and five seeds. It gave the study one rule, the discount of the two potentials (@sec-reward).



#later[To write with the results: the answer to each of the four questions.]

= Limitations <sec-limitations>

*One environment.* Every layout is a layout of LLE: a grid, lasers, and one way of requiring cooperation. Whether the interventions carry over to another task that requires cooperation is not tested.

*The solver lists states.* On a $5 times 5$ layout with two agents it lists a few hundred states. For three agents on a $7 times 7$ layout it stores one value per placement of the agents, and for level 6, 363 million. A larger task needs another kind of solver, and the interventions need what this one gives: #Ts for every state met in training.

*Three learners.* The four questions are answered on DQN, VDN and QMIX, which all learn action values. The plain IPPO and MAPPO learn almost nothing on the layouts of RQ1 with the settings tried (@sec-setup-tuning), so nothing is said about interventions on policy-gradient learners outside the experiment on dead-end termination, and the imitation loss is not evaluated.

*One plan per layout.* The solver gives one shortest solution. Layouts with several shortest solutions, and what a learner gains from seeing more than one, are not explored.

*Generalization inside one generator.* The test layouts come from the same generator as the training layouts, with the same size, number of agents and number of lasers. RQ4 changes the size for training and for evaluation together; no run trains on one size and is evaluated on another.

*A fixed number of steps.* Every method gets the same number of environment steps. The claims are about that number: a method that is ahead may only be faster, and longer runs would say whether the plain learner catches up.

*Settings and strengths.* The settings of a learner are chosen on its plain version, so an intervention that beats the plain learner beats a tuned baseline, while "it hurts" and the order between two interventions are weaker claims. The tuning is small: 20 settings with one seed each, then two more seeds for the three best, so another search could keep another setting, and the plain learner could be somewhat better or worse with it. The strength of each intervention is one value set by hand, and no other value is tried.

*Few controls without a solver.* Exploration methods that use no solver, and imitation with an expert queried during training, are not run. The two reward terms that use no solver are the only controls of this kind.

*One greedy episode per layout.* A policy is evaluated by its greedy actions, once per layout. A learner whose policy is random by design, such as IPPO and MAPPO, may do better when its actions are sampled.

= Conclusion <sec-conclusion>

A solver that certifies that a layout requires cooperation also knows how to solve it. This paper asks what that knowledge is worth in training, when the trained policy must act without it. After the same number of steps, the reward terms, jump-start and the reverse curriculum solve more unseen layouts than the plain learner on the same reward, and imitation of the solver alone solves fewer. Most of this is speed: only the two interventions on the start state keep a clear gain at equal fit on the environment reward, and no intervention closes the gap between training layouts and new ones. The solver is not needed for all of it: the two best interventions, which use it, are 0.07 above the best reward term that does not. Putting the two best together adds 0.02. On layouts whose solution is long, only the interventions that give the way to the solution still work when that layout is trained on alone. Whether these results hold on larger generated layouts is what the remaining runs are to say. #later[To rewrite with the results.]

#heading(numbering: none)[Code and data]

The code of the solvers, the interventions, the training and the tests, the 5,500 generated training and validation layouts, the 500 test layouts, the hand-written layouts, and the tables from which every number and figure of @sec-results is made are in one repository, #link("https://github.com/hugocharels/solver-guided-learning"). The runs were made with an earlier version of this code, with version 2.13.0 of LLE, version 4.4.0 of multi-agent-rlenv, and the marl library at commit `1022bfaa`. #later[To do before submission: make the repository public, and add the layouts and the code of RQ4.]

#bibliography("refs.bib", style: "apa", title: "References")

#counter(heading).update(0)
#set heading(numbering: "A.1", supplement: [Appendix])
#set figure(placement: none)

= Settings of the runs shown <app-settings>

The results of @sec-results were obtained with the settings below. Those of RQ1 were chosen by the search of @sec-setup-tuning (@tab-settings-tuned), and those of the short runs of RQ2 by a search of their own (@tab-settings-short-tuned); the other settings of these three learners are those of @tab-settings-short-value. Those of the dead-end termination experiment were set by hand, and those of level 6 come from an earlier experiment (@sec-setup-level6). Apart from @tab-settings-tuned and @tab-settings-short-tuned, the tables are read from the configuration files of the runs.

#figure(
  table(
    columns: 5,
    align: (left, left, right, right, right),
    table.header([Setting], [Range of the search], [DQN], [VDN], [QMIX]),
    [Learning rate], [$10^(-5)$ to $10^(-3)$], [$1.93 times 10^(-4)$], [$7.04 times 10^(-5)$], [$1.7 times 10^(-4)$],
    [Target update rate], [$10^(-3)$ to $10^(-1)$], [0.0488], [0.0323], [0.0344],
    [Batch size], [32, 64, 128], [64], [128], [32],
    [Replay memory], [50,000, 200,000], [200,000], [50,000], [50,000],
    [Fall of the random actions, share of the run], [0.025, 0.075, 0.25], [0.25], [0.25], [0.25],
    [Discount], [0.95, 0.99], [0.99], [0.99], [0.99],
    [Size of the mixer], [32, 64, 128], [none], [none], [128],
    bottomrule,
  ),
  caption: [RQ1: the settings searched, their ranges and the values kept for each learner. A range between two numbers is drawn log-uniformly; the other settings are drawn from the values listed.],
) <tab-settings-tuned>

#figure(
  table(
    columns: 5,
    align: (left, left, right, right, right),
    table.header([Setting], [Range of the search], [DQN], [VDN], [QMIX]),
    [Learning rate], [$10^(-4)$ to $3 times 10^(-3)$], [$1.81 times 10^(-3)$], [$1.93 times 10^(-3)$], [$1.17 times 10^(-3)$],
    [Target update rate], [$10^(-3)$ to $10^(-1)$], [0.0174], [0.0121], [0.0408],
    [Batch size], [32, 64, 128], [64], [128], [64],
    [Replay memory], [10,000, 50,000], [10,000], [50,000], [10,000],
    [Fall of the random actions, share of the run], [0.1, 0.25, 0.5], [0.5], [0.25], [0.25],
    [Discount], [0.95, 0.99], [0.95], [0.99], [0.99],
    [Size of the mixer], [32, 64, 128], [none], [none], [128],
    bottomrule,
  ),
  caption: [Short runs of RQ2: the settings searched, their ranges and the values kept for each learner.],
) <tab-settings-short-tuned>

#let settings = json("/figures/settings.json")
#let settings-table(key, caption) = figure(
  table(
    columns: settings.at(key).learners.len() + 1,
    align: left,
    table.header([Setting], ..settings.at(key).learners.map(l => [#l])),
    ..settings.at(key).rows.flatten().map(x => [#x]),
    bottomrule,
  ),
  caption: caption,
)

#figure(
  table(
    columns: 5,
    align: (left, right, right, right, left),
    table.header([Runs], [Steps], [Evaluated every], [Time limit], [Observation]),
    ..settings.runs.flatten().map(x => [#x]),
    bottomrule,
  ),
  caption: [The runs shown in the results. Seeds: 0 to 9 for the hand-written layouts of RQ2 and for dead-end termination, 0 to 4 for level 6.],
) <tab-settings-runs>

#settings-table("short-value", [DQN, VDN and QMIX on the $5 times 5$ layouts: the settings set by hand. The dead-end termination experiment uses them as they are, but its runs last 100,000 steps, so the random actions fall over 10,000 steps. RQ1 and the short runs of RQ2 replace the settings of @tab-settings-tuned and @tab-settings-short-tuned.]) <tab-settings-short-value>

#settings-table("short-ppo", [IPPO and MAPPO on the $5 times 5$ layouts: the dead-end termination experiment.]) <tab-settings-short-ppo>

#settings-table("level6-value", [DQN, VDN and QMIX on level 6. The hidden layers come after three convolutions on the observation.]) <tab-settings-level6>



== The settings of the short runs

The short runs on one layout (@sec-setup-rq2) have settings of their own, because settings chosen on 2,000,000 steps can learn too slowly for a run of 50,000. These runs are scored by the _share of the run during which the layout is solved_: the share of the run's evaluations at which the greedy policy solves the layout it trains on. On ten validation layouts and three seeds, this share is 0.00 for the plain VDN with the setting kept above and 0.18 with settings set by hand. They are chosen in the same way for DQN, VDN and QMIX, on short runs of the plain learner on the environment reward: 20 settings of each learner, one of them the hand-set one, each on ten validation layouts with one seed; then the three best and the hand-set one on two more seeds. The score is the share of the run during which the layout is solved, and the rule is fixed before the runs: a learner keeps the hand-set setting unless another one is above it by at least 0.1 on the mean of the three seeds. All three learners change: over the three seeds the layout is solved during 0.36 of the run on DQN, 0.40 on VDN and 0.29 on QMIX, against 0.18, 0.15 and 0.17 with the hand-set setting (@tab-settings-short-tuned).

== The strengths of the interventions

PBRS keeps the value of the LLE library. DQfD has no strength but three settings: the solver's transitions are a quarter of every batch; its margin loss has margin 0.8 and weight 1; and its pre-training lasts a quarter of the updates of the run, at most 100,000. #Ts shaping and the crossings potential are computed with discount 1 (@sec-reward).

#figure(
  table(
    columns: 3,
    align: (left, left, left),
    table.header([Intervention], [Strength], [Value]),
    [#Ts shaping], [$c$, what a step closer pays], [0.2],
    [Crossings potential], [$c$, what the crossing pays], [0.5],
    [Cooperation bonus], [$b$, the bonus], [0.5],
    [Step penalty], [$p$, the cost of a step], [0.015],
    [PBRS], [$c$, what entering a beam pays], [1],
    [Reverse curriculum], [$L$, as a share of the run], [0.5],
    [Demonstration replay], [$k$, environment steps per demonstration transition], [4],
    [Imitation loss (not run)], [weight of the loss], [1],
    bottomrule,
  ),
  caption: [The strength of each intervention, set by hand. Jump-start, dead-end termination, DQfD and imitation only have no strength. On level 6 the strength of the step penalty is changed (@sec-setup-level6).],
) <tab-params>

== Order of the study and compute <sec-setup-order>

The runs are made in rounds: one round is one seed of one experiment, so that every figure can be drawn after the first seed and completed seed by seed. In order: the settings of the learners; the dead-end termination experiment; RQ1; RQ2, from the runs of RQ1 and from its short runs; RQ3, first as a count from the runs of RQ1 and a pilot, then one intervention per layout; and the larger layouts of RQ4. Every choice between these steps is made on the validation layouts; the test layouts are used for the numbers reported only. Earlier exploratory runs, with settings set by hand, shaped the list of interventions and this design; they are not used as evidence.

*Compute.* The runs are made on a shared workstation with eight GPUs, of which we use at most five. A run is one process, and five to nine runs share a GPU. The settings of the learners take 130 runs of 2,000,000 steps, RQ1 530, RQ3 108 and RQ4 300; 36 runs of RQ1 are made three times longer; the settings of the short runs take 840 runs of 50,000 steps, and the short runs of RQ2 are 12,000. On four GPUs, with 20 runs at a time, a seed of RQ1 (53 runs) takes 13 to 15 hours, so the ten seeds take about six days. A run of RQ4 takes 4.4 to 5.1 hours with six on a GPU, about 1.3 times a run on $5 times 5$ layouts. The 4,800 short runs on the hand-written layouts took 17 hours on five GPUs, 35 at a time. The GPUs are NVIDIA GeForce GTX 1080 Ti with 11 GB of memory, and the machine has two Intel Xeon E5-2640 v4 processors (40 threads in all).

= The interventions: details <app-reward-terms>

== The reward terms, step by step

The episodes and the step numbers are those of @tab-reward-example, whose states are in @fig-reward-example.

*#Ts shaping.* The term added at a step from state $s$ to state $s'$ is $c (T - T')$, with $T = min(#Ts (s), H)$ and $T' = min(#Ts (s'), H)$. It is the only term that says something at every step, and it looks at one thing: whether the step brought the team closer to joint success. Which agent moved, and whether a beam is involved, does not matter.

- *A step closer* ($T' = T - 1$) is paid $+c$. Every step of the shortest solution is one, the steps in which an agent only waits for the other included (steps 1 to 8 of the first episode).
- *A step that changes nothing* ($T' = T$) adds nothing.
- *A step away* ($T' = T + 1$) is charged $-c$: the helped agent that steps back out of the beam (step 8 of the second episode).
- *A step into a dead end* ($T' = H$) adds $c (T - H)$, a negative amount many times the pay of a good step: the helper that exits alone (step 7 of the third episode). The environment pays this step, and of the other terms only the step penalty charges it.
- *On the step of a death* it adds nothing.

It needs #Ts for every state of the layout.

*Crossings potential.* The term added at a step is $c (n - n')$, with $n$ the crossings left before the step and $n'$ after it. It looks at one thing: whether the required crossing is made.

- *The crossing* ($n = 1$, $n' = 0$) is paid $+c$ (step 7).
- *The crossing undone* ($n = 0$, $n' = 1$) is charged $-c$: when the helped agent steps back to the side it came from, the crossing is to make again, $n$ is 1 again and the pay is taken back (step 8 of the second episode). The same happens if the team enters a dead end after the crossing.
- *The crossing made again* is paid $+c$ again (step 9 of the second episode). Over an episode the crossing is therefore paid once, however many times it is made.
- *Every other step* ($n' = n$) adds nothing.
- It does *not* pay the helper for stepping into its beam (step 3), and it does *not* charge a dead end entered before the crossing (step 7 of the third episode).
- *On the step of a death* it adds nothing.

It needs $n$ for every state of the layout.

*Cooperation bonus.* It pays for the same event as the crossings potential, but once and for all.

- *The first crossing* of the episode is paid $+b$ (step 7).
- *Nothing is ever taken back*: not when the helped agent steps back (step 8 of the second episode), and not when a dead end follows.
- *A second crossing* in the same episode is not paid (step 9 of the second episode).
- It does *not* pay the helper for stepping into its own beam (step 3): an agent in a beam of its own colour is not helped by anyone.
- It never charges anything.

It uses no table from the solver: that a teammate blocks the beam is read from the state. On the layouts of this study the certificate is what makes every such crossing required. When a start-state intervention is on, a crossing made during the solver's steps is not paid.

*Step penalty.* It never pays. It does not look at what the step does, only at whether the crossing is still to make.

- *Every step before the crossing* ($n' = 1$) costs $-p$, whatever the agents do: a step of the shortest solution costs the same as a wasted step (steps 1 to 6).
- *From the step of the crossing on* ($n' = 0$) it costs nothing (steps 7 and 8).
- *If the crossing is to make again*, the cost comes back (step 8 of the second episode).
- *In a dead end* the cost goes on at every step until the time limit (third episode), and the step of a death costs $-p$ too.

It needs $n$ for every state of the layout.

*PBRS.* The name is the library's. In this paper PBRS always means this one term, and not potential-based shaping in general, of which #Ts shaping and the crossings potential are two other forms.

It pays for entering a beam, not for a crossing. With two agents and one laser it can pay twice in an episode.

- *The helper steps into its own beam* for the first time: $+c$ (step 3). This is the step that blocks the beam, and no other term pays it.
- *The helped agent enters the blocked beam* for the first time, the crossing: $+c$ (step 7).
- *Later entries* of the same agent in the same beam are not paid: the helper that moves along its beam (steps 4 to 6), the second crossing (step 9 of the second episode).
- *An agent that starts the episode in a beam* is not paid for it: on the temptation layout the helper starts in its beam, and only the crossing is paid.
- *Nothing is ever taken back*, and it never charges anything.
- It pays the helper for walking through its own beam also when no teammate needs the beam blocked.

It uses nothing from the solver.

*What separates them.* With one laser, three of the terms meet at the crossing, and what separates them is small. In an episode without a step back, the crossings potential and the bonus pay on the same step. PBRS pays on that step too, and once more when the helper steps into its beam; on a layout where the helper starts in its beam, such as temptation, PBRS and the bonus pay on the same single step. The terms differ more with several lasers: the crossings potential and the step penalty count only the crossings that the solver finds required, while the bonus and PBRS pay for every beam.

#let state(file, label) = align(center)[#image("/figures/reward-example/" + file + ".png", width: 100%) #v(
    -4pt,
  ) #text(size: 8pt, label)]
#figure(
  grid(
    columns: 5,
    column-gutter: 8pt,
    row-gutter: 10pt,
    grid.cell(colspan: 5, align(left, text(size: 8.6pt, style: "italic")[The shortest solution])),
    state("solution-0", [start]), ..range(1, 9).map(i => state("solution-" + str(i), [after step #i])), [],
    grid.cell(colspan: 5, align(left, text(
      size: 8.6pt,
      style: "italic",
    )[The helped agent steps back: steps 1 to 7 as above, then])),
    ..range(8, 11).map(i => state("back-" + str(i), [after step #i])), [], [],
    grid.cell(colspan: 5, align(left, text(
      size: 8.6pt,
      style: "italic",
    )[The helper leaves alone: steps 1 to 6 as above, then])),
    ..range(7, 9).map(i => state("alone-" + str(i), [after step #i])),
  ),
  caption: [The states of the three episodes of @tab-reward-example, on the late-help layout. The red agent is the helper: the beam is red, and it is blocked from the helper's tile on. The yellow agent is the helped agent: its exit is on the other side of the beam. In the first episode the helper steps into its beam (step 3) and moves along it, the yellow agent crosses behind it (step 7) and both exit (step 8). In the second the yellow agent steps back after the crossing (step 8), crosses again (step 9) and both exit (step 10). In the third the helper exits before the crossing (step 7): the beam is no longer blocked and the yellow agent cannot cross it any more.],
) <fig-reward-example>

== Formulas and comparison

*Formulas of @tab-reward-example.* Write $T$ and $n$ for #Ts and the crossings left before a step, and $T'$ and $n'$ for their values after it, with #Ts replaced by $H$ in a dead end. The term added at a step is:

#figure(
  table(
    columns: 3,
    align: (left, left, left),
    table.header([Term], [Added at a step], [Strength]),
    [#Ts shaping], [$c (T - T')$], [$c = #example.strengths.tstar$],
    [Crossings potential], [$c (n - n')$], [$c = #example.strengths.stages$],
    [Cooperation bonus],
    [$b$ on the step of the first crossing of the episode, 0 otherwise],
    [$b = #example.strengths.help_bonus$],

    [Step penalty], [$-p thin n'$], [$p = #example.strengths.step_penalty$],
    [PBRS],
    [$c$ for each agent that stands in the beam for the first time in the episode, 0 otherwise],
    [$c = #example.strengths.pbrs$],

    bottomrule,
  ),
  caption: [The formula of each reward term, with the strengths used in @tab-reward-example. The time limit is $H = #example.strengths.H$. The environment pays $+1$ for each agent that exits and $+1$ more when both have exited.],
) <tab-reward-formulas>

@tab-reward-events gives the same comparison in words, by kind of step.

#figure(
  table(
    columns: (1.5fr, 1fr, 1fr, 1fr, 1fr, 1fr),
    align: (left, left, left, left, left, left),
    table.header([Step], [#Ts shaping], [Crossings potential], [Cooperation bonus], [Step penalty], [PBRS]),
    [A step closer to joint success, no beam involved],
    [pays],
    [nothing],
    [nothing],
    [charges, before the crossing],
    [nothing],

    [The helper steps into its own beam],
    [pays if the step is closer, like any step],
    [nothing],
    [nothing],
    [charges],
    [pays, the first time],

    [The crossing],
    [pays, like any step closer],
    [pays],
    [pays, the first time],
    [stops charging],
    [pays, the first time],

    [The helped agent steps back, the crossing is to make again],
    [charges],
    [takes its pay back],
    [nothing],
    [charges again],
    [nothing],

    [The crossing made a second time], [pays], [pays again], [nothing], [stops charging], [nothing],
    [The helper exits alone before the crossing (dead end)],
    [charges heavily],
    [nothing],
    [nothing],
    [charges, until the time limit],
    [nothing],

    [Uses the solver], [#Ts], [crossings left], [no], [crossings left], [no],
    bottomrule,
  ),
  caption: [What each reward term does on each kind of step.],
) <tab-reward-events>

== The interventions on the data

#defn[Imitation loss][On IPPO and MAPPO, which have no replay memory. The solver plays the same endless stream, and the actor gets a cross-entropy loss on the solver's actions, added to the PPO loss with a constant weight, which is the strength.]

Demonstration replay and the imitation loss are the same idea on two families of learners: the solver's solutions are added to a learner that still learns from its own play. They are not the same method, so we name them separately and never report them under one name. DQfD gives the solutions more weight than demonstration replay does, with its own buffer, its margin loss and its pre-training. Imitation only removes the learner's own play.

#figure(
  table(
    columns: 5,
    align: (left, left, left, left, left),
    table.header([], [Demonstration replay], [Imitation loss], [DQfD], [Imitation only]),
    [Learners], [DQN, VDN, QMIX], [IPPO, MAPPO], [VDN, QMIX], [all five],
    [Plays in the environment], [yes], [yes], [yes], [no],
    [Uses the reward], [yes], [yes], [yes], [no],
    [The solver's episodes are],
    [mixed into the replay memory like any transition],
    [the target of a loss added to the learner's],
    [kept apart for the whole run, a fixed share of each batch, with a margin loss],
    [the only thing the learner is trained on],

    [Before the first step], [nothing], [nothing], [training on the demonstrations alone], [nothing],
    [Strength], [environment steps per demonstration transition], [weight of the loss], [none], [none],
    bottomrule,
  ),
  caption: [The four interventions that give the solver's solutions to the learner as data.],
) <tab-demonstrations>

== Several reward terms together

When several reward terms are on, they are added, and each is first scaled so that no term hides the others. For each layout and each term, we compute what the term pays in total along the solver's shortest solution with a strength of 1, and divide by the size of that total. Each term then pays 1 in total along that solution (the step penalty costs 1), whatever the layout. A weight per term can make one count more than another: a term of weight 2 pays 2. The weights are 1 here. For example, on the late-help layout of @tab-reward-example, #Ts shaping with strength 1 pays 8 along the solution, so it is divided by 8; PBRS pays 2 and is divided by 2; the cooperation bonus pays 1 and is left as it is. A term that pays nothing along the solution is not scaled.

With demonstration replay, the stream starts from the true start state whatever the start rule, carries the reward of the combination, and never meets a dead end, since the solver does not enter one. The imitation loss has no reward, so the reward terms do not enter it.

= The layouts: types and properties <app-layouts>

== Types of layout and their diagrams <app-kinds>

The eight layouts of @fig-kinds-layouts all have the same cooperation graph in the sense of the certification article @molinghen_certifying_2026: one edge from the helper to the helped agent (two on mutual dependence). That graph says who helps whom and when, not what each agent has to do before, during and after the help, which is what separates the types. We therefore draw next to each layout a _cooperation sequence diagram_, computed from the solver's shortest solution. Like a sequence diagram of software engineering, it has one lifeline per agent, and on it the events of that agent in their order: the step at which it _blocks_ (it first stands in the beam of its colour), _crosses_ (it enters the blocked beam) and is _out_ (it reaches an exit). Two signs link the events of the two agents: an arrow, the block must come _before_ the crossing; and a band, the helper must _hold_ its place in the beam until the other agent has left it. Above a lifeline the diagram carries what the solution alone does not show: a bracket over the steps during which one wrong move of that agent kills an agent (marked with a cross) or makes the level impossible, a dead end (marked with a barred circle). The events are placed in their order and not on a scale of steps, so two layouts that differ only in the number of steps between two events have the same diagram; a duration is written where it is longer than one step. The cooperation graph of the certification article is what remains when the lifeline of each agent is merged into one vertex.

The diagram is not specific to LLE. In general terms an agent _provides_ a condition that another agent _uses_, either for as long as it keeps it (a blocked beam) or once and for all (a switch, an object handed over), and each agent _finishes_; the constraints are on the order of these events, so time can be continuous. #later[The general definition, and the types of layout as predicates on the events and constraints of this diagram: to write.]

#let kinds = (
  "reference",
  "temptation",
  "exposure",
  "detour",
  "hazard",
  "late_help",
  "mutual_dependence",
  "crossed_exit",
)
#figure(
  placement: auto,
  pad(x: -1.6cm)[
    #grid(
      columns: 2, column-gutter: 14pt, row-gutter: 8pt,
      ..kinds
        .enumerate()
        .map(((i, name)) => [
          #text(size: 8.6pt, weight: "bold", name.replace("_", " "))         #grid(
            columns: (25%, 1fr),
            column-gutter: 5pt,
            align: horizon,
            image("/figures/hand-written/" + str(i) + "-" + name.replace("_", "-") + ".png", width: 100%),
            image("/figures/hand-written-diagrams/" + str(i) + "-" + name.replace("_", "-") + ".png", width: 100%),
          )
        ]),
    )
    #v(4pt)
    #image("/figures/hand-written-diagrams/legend.png", width: 100%)
  ],
  caption: [The eight layouts of RQ2 at the start of an episode, as LLE draws them, one per type of layout, each with its cooperation sequence diagram. In the layouts, agent 0 is red and agent 1 yellow; an agent blocks a beam of its own colour and dies in a beam of the other colour; outlined squares are exits, black tiles are walls, and each beam starts from its source tile. In the diagrams, time goes from left to right and the events are in their order, not on a scale; two events one above the other happen on the same step. The diagrams come from the solver's shortest solution. The text form of the layouts, as LLE reads it, is in `sgl/envs/kinds/`.],
) <fig-kinds-diagrams>

#figure(
  table(
    columns: 3,
    align: (left, right, left),
    table.header([Type], [Shortest joint solution], [What the agents must do]),
    [Reference], [4 steps], [one agent blocks the beam and the other crosses; nothing else],
    [Temptation], [4 steps], [the helper starts next to an exit and must not leave before its teammate has crossed],
    [Exposure], [12 steps], [the helper must keep blocking while its teammate walks several steps inside the beam],
    [Detour], [5 steps], [the helper must walk away from the exit next to it to block the beam],
    [Hazard], [5 steps], [the helped agent starts next to the beam and must wait until it is blocked],
    [Late help], [8 steps], [the helper must first walk to a beam that is far from it],
    [Mutual dependence], [4 steps], [two lasers: each agent blocks a beam for the other],
    [Crossed exit], [6 steps], [the helper must block on its teammate's side],
    bottomrule,
  ),
  caption: [The types of layout and the length of the shortest joint solution of each layout, from the solver.],
) <tab-strata>


== The properties of a layout <app-properties>

@fig-layout-example shows one generated layout, the solver's shortest solution step by step, and the properties of the layout. The red agent is the helper: the beam is red, and the yellow agent must cross it to reach an exit.
- Both agents are out after 5 steps: the _length of the solution_ is 5.
- The helper stands in its beam after step 2: the _way to the beam_ is 2.
- The yellow agent enters the blocked beam at step 3, the crossing. Two steps come after it, steps 4 and 5: the _delay_ is 2. No other solution of 5 steps has fewer steps after the crossing: the delay is the fewest over all the shortest solutions, not the value of the one shown.
- At the start the helper is one step from an exit. If it takes it, the yellow agent can never cross: the _early exit_ is 1.
- The _temptation_ is the difference between the first and the last of these, $5 - 1 = 4$: during 4 of the 5 steps of the solution, the helper could already have left.
In general,
$ "temptation" = max(0, "length of the solution" - "early exit"), $
so it is 0 on a layout where the helper cannot leave before the team is done. It counts the steps up to the end of the solution, those after the crossing included, when the helper is free to leave. The hand-written layout called temptation (@fig-kinds-layouts) is built around this property: its helper starts in its beam, one step from an exit.

#let properties-table = csv("/figures/layout-properties.csv")
#let example-layout = properties-table.find(r => r.at(0) == "generated" and r.at(1) == "151")
#figure(
  [
    #grid(
      columns: 6,
      column-gutter: 6pt,
      ..range(6).map(i => align(center)[
        #image("/figures/layout-example/step-" + str(i) + ".png", width: 100%)
        #v(-4pt)
        #text(size: 8pt, if i == 0 [start] else [after step #i])
      ]),
    )
    #v(4pt)
    #table(
      columns: 9,
      align: center,
      table.header(..range(2, 11).map(i => [#properties-table.first().at(i)])),
      ..range(2, 11).map(i => [#calc.round(float(example-layout.at(i)), digits: 2)]),
      bottomrule,
    )
  ],
  caption: [One generated layout, the solver's shortest solution, and the properties of the layout. The helper is red, like the beam. It steps into its beam (step 2) and moves along it; the yellow agent crosses behind it (step 3) and exits (step 4); the helper exits last (step 5). Outlined squares are exits and black tiles are walls.],
) <fig-layout-example>

The generated layouts differ a lot from one another (@fig-layout-properties): the shortest solution has 3 to 20 steps, and random play enters a dead end in none of its episodes on some layouts and in almost all of them on others. On most layouts random play ends with a death (median 0.93 of the episodes).

#figure(
  image("/figures/layout-properties.png", width: 100%),
  caption: [Four properties of the generated layouts. Each chart counts layouts: the height of a bar is the number of layouts that have the value under it. The first two are computed by the solver on 600 training layouts; the last two come from 300 episodes of random play on each of 200 of them.],
) <fig-layout-properties>

*The 60 layouts of the short runs* are chosen among the 5,000 training layouts, from their properties only. Each property except temptation is turned into its rank among the 5,000, and we keep the D-optimal set for a linear model of these ranks: 60 layouts that spread over each property and on which the properties go together as little as possible. Among the 60, the largest correlation between two of these ranks is 0.70 in absolute value (early exit and dead ends in random play, 0.80 among all the training layouts), and every other pair is at 0.54 or less.

*The hand-written layouts* lie inside the ranges of the generated ones on the four properties of @fig-layout-properties (@tab-hand-written).

#let hand-written = csv("/figures/layout-properties.csv").filter(r => r.at(0) == "hand-written")
#figure(
  table(
    columns: 5,
    align: (left, right, right, right, right),
    table.header([Layout], [Length of the solution], [Temptation], [Dead ends in random play], [Deaths in random play]),
    ..hand-written.map(r => ([#r.at(1)], [#r.at(2)], [#r.at(5)], [#calc.round(float(r.at(9)), digits: 2)], [#calc.round(float(r.at(10)), digits: 2)])).flatten(),
    bottomrule,
  ),
  caption: [The eight hand-written layouts on the four properties of @fig-layout-properties. A layout is named after what it was built to show, not after its highest value: the detour layout has a higher temptation than the temptation layout, because its solution is one step longer.],
) <tab-hand-written>



= Dead-end termination: the experiment <app-deadend>

== Design <sec-setup-deadend>

A first experiment, before the questions, shows what dead-end termination changes. Six hand-written $5 times 5$ layouts with one laser where a dead end is easy to reach (@fig-deadend-layouts): the exits are behind the beam and the helper starts near one of them, so with random actions 59% to 89% of the episodes enter a dead end, against about 10% on the reference layout of @fig-kinds-layouts. The five learners are those of the certification article @molinghen_certifying_2026: DQN, VDN and QMIX (@sec-background), and

- *IPPO* is independent PPO: one actor and one critic per agent, each on the agent's own observation @dewitt_independent_2020.
- *MAPPO* on the $5 times 5$ layouts is PPO with one actor and one critic per agent, whose values are summed into a team value by a VDN mixer and trained on the team reward, as in the certification article @molinghen_certifying_2026. It is not the variant whose critic sees the global state @yu_surprising_2022.

Each run trains one learner on one layout for 100,000 steps, without and with dead-end termination: 60 pairs of layout, learner and method, with ten seeds.

#figure(
  grid(
    columns: 6,
    column-gutter: 6pt,
    ..("0-beside-exit", "1-between-exits", "2-three-exits", "3-exit-on-path", "4-hold-the-beam", "5-door").map(name => align(center)[
      #image("/figures/dead-end-study/" + name + ".png", width: 100%)
      #text(size: 8pt, name.slice(2).replace("-", " "))
    ]),
  ),
  caption: [The six layouts of the dead-end termination experiment. Beside exit: the helper starts one step from an exit, and the solution has 7 steps. Between exits: it starts between the two exits. Three exits: three of its four moves end the layout. Exit on path: an exit lies on its straight way to the beam. Hold the beam: it starts in the beam, next to an exit, and must wait. Door: the beam closes the only door of a wall.],
) <fig-deadend-layouts>

Two things are measured: the steps a plain episode plays after it has entered a dead end, which are those termination removes, and the share of the run during which the layout is solved (@sec-setup-rq2). The same comparison on ordinary layouts is part of RQ1.

*Why the cut step pays nothing.* The most common dead end is the helper that leaves through its exit before the other agent has crossed, and the environment pays an agent $+1$ for an exit. If the cut step keeps that reward, an episode can be one step long, pay $+1$ and end; the learner then repeats it and never plays a second step, so it never meets the higher return of joint success. We saw this in a first version of the experiment of @sec-setup-deadend, in which the cut step kept its reward: in its one seed several learners settled on episodes of one or two steps, and the layouts were solved during 0.21 of the run, against 0.38 once the cut step paid nothing and 0.11 for the plain learner. So a large part of the gain in that seed came with the change of reward, not with the end of the episode alone. The ten seeds do not separate the two parts. The definition was changed after that seed; the ten seeds reported here all use the definition of @sec-interventions.

== Results <app-deadend-results>

Over the 30 pairs of layout and learner and the ten seeds, the layout is solved during 0.32 of the run with dead-end termination, against 0.08 for the plain learner (@fig-deadend-learning, @fig-deadend-curves). The mean is higher with termination in 24 pairs and lower in none; in the six others neither version ever solves the layout. By the rule of @sec-setup-stats termination is better than the plain learner in 13 pairs and worse in none. These runs use settings set by hand, not those of @sec-setup-tuning.

#figure(
  image("/results/dead-end-study/learning.png", width: 100%),
  caption: [Dead-end termination, ten seeds per bar. Share of the run during which the layout is solved, for each layout and learner: the plain learner (filled bars) and the plain learner with termination (hatched bars). Dots are seeds; the number above a pair of bars is the change of the mean, with a star when termination is better by the rule of @sec-setup-stats.],
) <fig-deadend-learning>

#figure(
  image("/results/dead-end-study/curves.png", width: 92%),
  caption: [Dead-end termination: the learning curves of the plain learner and of the plain learner with termination, for each layout and learner. Share of the ten seeds that solve the training layout at each evaluation, every 1,000 steps.],
) <fig-deadend-curves>

= RQ1: tests, curves and checks <app-rq1>

#figure(
  text(size: 8.6pt, table(
    columns: 7,
    align: (left, right, right, right, right, right, left),
    table.header([Method], [DQN], [VDN], [QMIX], [Together (95% interval)], [$p$], [Verdict]),
    table.cell(colspan: 7)[_Against the plain learner on the same reward_],
    ..test-rows("interventions"),
    table.hline(stroke: 0.4pt),
    table.cell(colspan: 7)[_Joint exit only against the environment reward_],
    ..test-rows("rewards"),
    bottomrule,
  )),
  caption: [RQ1, the tests, on the test layouts: difference of joint success at the end of training, for each learner (mean of ten pairs, not tested) and for the learners together (30 pairs, 20 for DQfD). $p$ is corrected within each of the two families; the verdict follows the rule of @sec-setup-stats.],
) <tab-rq1-tests>

#figure(
  text(size: 8pt, table(
    columns: 7,
    align: (left, right, right, right, right, right, right),
    inset: (x: 4pt, y: 3pt),
    table.header([Method], [Success], [DQN], [VDN], [QMIX], [Together], [Gap]),
    ..rq1-baseline.map(r => (
      r.method.replace("T* shaping", "T\u{2217} shaping") + if r.reward == "joint exit only" { ", joint exit only" },
      plain-number(r.joint), 
      ..("DQN", "VDN", "QMIX").map(l => with-interval(r.at(l + "_diff"), r.at(l + "_low"), r.at(l + "_high"))),
      with-interval(r.diff, r.diff_low, r.diff_high), plain-number(r.gap),
    )).flatten(),
    bottomrule,
  )),
  caption: [RQ1, one baseline: joint success on the test layouts minus that of the plain learner on the _environment_ reward, whatever the reward of the method, with its 95% bootstrap interval below, for each learner and together. Success is the mean of the three learners. Made after the tests of @tab-rq1-tests: described, not tested. The gap is joint success on the training layouts minus joint success on the test layouts; it is 0.29 for the plain learner. DQfD is compared on VDN and QMIX.],
) <tab-rq1-baseline>

*A check on the seeds.* With one value per seed in place of one per learner and seed, 15 of the 16 verdicts against the plain learner on the same reward are the same. The other is dead-end termination, not separated above and better here (+0.07, corrected $p = 0.03$): its gain is all on QMIX (+0.24), with none on DQN and VDN. We keep the verdict of the test fixed before the results.

*Learning speed.* On the environment reward the median run of the plain learner first solves half of the validation layouts after 1,900,000 steps, and 13 of its 30 runs never do. The reverse curriculum gets there after 800,000 steps and jump-start after 850,000 (medians); the crossings potential on joint exit only after 600,000.

*How the evaluation episodes end.* The usual failure of the plain learner is the one this paper starts from: in 0.37 of the validation layouts one agent exits and leaves the other in (@fig-app-rq1-outcomes). Every intervention on the environment reward lowers this share, #Ts shaping the most (0.16), but #Ts shaping runs out of time more often instead (0.22 against 0.13). On joint exit only the plain learner mostly runs out of time with nobody out (0.49). Imitation only is the method that dies most, in 0.37 of the layouts.

#figure(
  image("/results/rq1/curves.png", width: 100%),
  caption: [RQ1, mean of ten seeds. Joint success on the validation layouts against training steps, for each learner (rows) and group of interventions (columns, each with its own legend). The spread over the seeds is in @fig-rq1-final. The grey line is the plain learner on the reward of the panel.],
) <fig-rq1-curves>

#figure(
  image("/results/rq1/fit-path.png", width: 100%),
  caption: [RQ1, mean of ten seeds. Each line follows one method along training: joint success on its training layouts against joint success on the validation layouts, each averaged over five evaluations; the dot is the end of training. A method that goes further along the line of the plain learner is only faster; a method above that line generalizes better for the same number of training layouts solved. The thin grey line is where the two are equal. The methods are on the environment reward unless said otherwise.],
) <fig-rq1-path>

*The interventions on the data.* Demonstration replay ends at 0.12 or below in eight of its 30 runs (VDN in six seeds, QMIX in two; in four of them at 0.00 on its own training layouts too), and DQfD on VDN at 0.00 in two seeds of ten, while replay on DQN is at 0.56 to 0.62 in the ten seeds. Two checks outside the study, on the validation layouts and with two seeds each, point to the settings of the learner. In the first, each learner has a second setting, the best of the tuning that was not kept: demonstration replay is then above the plain learner on the three learners in both seeds, VDN included (0.60 and 0.64 against 0.53 and 0.50; the plain VDN of the study has 0.37 and 0.56 in these two seeds). So are the crossings potential, jump-start and the reverse curriculum, and #Ts shaping in all but one case (VDN in one seed, 0.48 against 0.50). In the second, replay on QMIX learns once the norm of the gradient is clipped at 10 (0.64 and 0.63). Replay on VDN does not, but it learns with VDN's settings and the learning rate of DQN (0.60 and 0.47), and not with the batch size, the target update rate or the memory of DQN alone. Why the learning rate kept for VDN ($7.04 times 10^(-5)$) makes replay fail is not known. The layouts of a seed may play a part too: the two seeds in which replay fails on QMIX are the two in which DQfD fails on VDN. We did not look into it. The verdict "not separated" on demonstration replay is therefore a verdict on replay with these settings.

*Equal fit.* The figures at equal fit are read on single evaluations; averaging each curve over five evaluations changes no difference by more than 0.02.

= RQ2: the models of the gain <app-rq2-model>

*The layouts of RQ1.* The properties go together (rank correlation over the 600 layouts: temptation and length of the solution 0.70, delay and length of the solution 0.62), and a gain cannot be larger than what the plain learner leaves unsolved. For each intervention and each learner we fit one logistic model of whether a layout is solved, with three kinds of terms: the method (the intervention, or the plain learner on the same reward), the properties, and the product of the method with each property. A product term says whether the intervention gains more where the property is high. Temptation is left out of the model, since it is the difference of two properties that are in it. The terms are reported with 95% bootstrap intervals over seeds and layouts, and not tested. The model is built on the validation layouts and reported once on the test layouts; for fit it is fitted on the training layouts, where a layout is in the pool of one seed. This part needs no run of its own.

*Results.* The models were built on the validation layouts and are reported on the test layouts, with the ten seeds of RQ1 (@fig-rq2-effects). Of the 376 products of a method with a property, 67 have an interval that leaves 0 on the test layouts, and 43 on the validation layouts; about 19 would by chance if no property mattered. Of these 43, 33 leave 0 on the same side on the test layouts, and none on the other side. Two effects hold on the three learners on both sets of layouts: on the environment reward, PBRS gains more on layouts with a long way to the beam and on layouts with a long delay. On joint exit only, the crossings potential, the cooperation bonus, the step penalty and PBRS gain less on layouts with a long solution, on the three learners; on the validation layouts the first three did on VDN and QMIX only. The plain learner on this reward solves few layouts on DQN and QMIX, so the models say little for these two. #later[To fit on the training layouts.]

#page(margin: 1.3cm)[
#figure(
  image("/results/rq2-properties/effects.png", width: 100%),
  caption: [RQ2 on the test layouts, ten seeds of RQ1: how much the gain of each method over the plain learner on the same reward changes, in log-odds, when a property of the layout is one standard deviation higher, the others fixed. One panel per property, one mark per learner, with its 95% bootstrap interval over seeds and layouts. Not tested. Hollow: the method or the plain learner solves under 10% or over 90% of the layouts, so the mark says little, and its interval may leave the panel.],
) <fig-rq2-effects>
]

*The 60 generated layouts.* On the generated layouts the gain of an intervention on a layout is its share of the run solved (@sec-setup-rq2) minus that of the plain learner on the same reward, the mean of the two seeds. For each intervention, reward and learner, and for the mean of the three learners, we fit the linear model for which the layouts were chosen: the gain against the ranks of the eight properties, standardized. A coefficient is the change of the gain when a property is one standard deviation higher, the others fixed, with its 95% interval. The coefficients are not tested. To say how many intervals would leave 0 by chance, the properties are dealt again at random among the layouts, 2,000 times, and the intervals are counted each time.

The linear models agree with @tab-rq2-length (@fig-rq2-generated). For #Ts shaping, jump-start, the reverse curriculum and demonstration replay, the gain over the plain learner is larger where the solution is longer, on both rewards and on each of the three learners taken alone. In all, 37 of the 144 products of a method and a property have an interval that leaves 0, against 7 on average when the properties are dealt at random (19 or more in 5% of the draws). The effects of the other properties are smaller, and some come from the plain learner: a gain is small where the plain learner already solves the layout. With two seeds a layout, they are not read one by one.

#figure(
  image("/results/rq2-generated-layouts/properties.png", width: 100%),
  caption: [RQ2, the 60 generated layouts, mean of the learners: how the gain of each method over the plain learner on the same reward changes when a property of the layout is one standard deviation higher, the others fixed. Blue: more, red: less. The first row of each part is the share of the run solved by the plain learner itself. Bold: the 95% interval leaves 0. "Random": in random play. Not tested. The share of the run solved by each learner alone is in @fig-app-rq2-generated.],
) <fig-rq2-generated>

= RQ3: one intervention per layout <app-per-layout>

== Design

One network is trained on all the layouts of its seed, but each training layout has one intervention only, chosen from its properties before the run. The choice is between the two interventions of the combination that passed the pilot, the reverse curriculum and the crossings potential on joint exit only, which are also the two best single interventions of RQ1 on the validation layouts. So three ways of using the same two interventions are compared: the best one alone, both on every layout, and one per layout. The rule comes from the runs of RQ1 on the validation layouts: for each learner and each of the two interventions, a logistic model predicts the joint success on a layout from its eight properties (@tab-properties, temptation left out), and a training layout gets the intervention with the highest prediction, mean of the three learners. The rule is the same for every learner. It gives the reverse curriculum to 1,702 of the 5,000 training layouts and the crossings potential to 3,298: 75% of the layouts whose solution has 4 steps get the reverse curriculum, 24% of those with 8 steps, and 3% of those with 11 or more. If every intervention of RQ1 could be chosen, 28 layouts would get another one. The network is therefore trained on two rewards, each layout having always the same one. The runs are those of RQ1: DQN, VDN and QMIX, ten seeds, 30 runs.

This method was added after the test layouts were opened for RQ1 and RQ3. Its rule and its number of runs were fixed before its first run, from the training and the validation layouts only, and its two comparisons before any of its results. Its scores in this paper are on the validation layouts, which also gave the rule.

*The same total on every layout.* In this method the solver's solution pays 3 on a layout of the reverse curriculum, the environment reward, and 1.5 on a layout of the crossings potential: 1 at joint exit and 0.5 at the crossing. Nothing in the observation says which reward a layout has. After the results of the 30 runs, we made 30 more to see whether this difference explains them: the same runs, with the reward of the layouts of the reverse curriculum halved on every step, so that the solution pays 1.5 on every layout. Because this version was added after a result, it is described with intervals and not tested.

== Results

*Scores.* It does worse than the interventions it is made of (@fig-rq3-per-layout). Its mean joint success on the validation layouts is 0.44, against 0.66 for the best single intervention, a difference of -0.22 (95% interval -0.28 to -0.16), and 0.67 for the combination, a difference of -0.23 (-0.29 to -0.18). Both tests say worse ($p < 0.001$ after correction, 30 pairs). The plain learner on the environment reward is also at 0.44. The loss depends on the learner: -0.30 on DQN, -0.29 on VDN and -0.06 on QMIX against the best single intervention. On DQN, two of the ten seeds end below 0.01. On VDN the training layouts are learned, 0.89 against 0.95 for the best single intervention, and the loss is on new layouts, 0.36 against 0.66.

#figure(
  image("/results/rq3/per-layout.png", width: 100%),
  caption: [RQ3, ten seeds, on the validation layouts and not the test layouts: joint success at the end of training of one intervention per layout, and of its version where the solution pays the same total on every layout, next to the methods of @fig-rq3-final. Dots are seeds; the number is the mean.],
) <fig-rq3-per-layout>

*What the networks expect.* On VDN the value of a start state, the sum of the two agents' best action values, shows what a network expects to earn on a layout. With one intervention per layout, the last networks of the ten seeds expect 2.79 on the training layouts of the reverse curriculum, whose solution pays 3, and 1.41 on those of the crossings potential, whose solution pays 1.5. They have learned which reward each training layout has. On the validation layouts they expect 1.67, between the two. With either intervention alone, the value on the validation layouts is close to the one on the training layouts (2.72 for the reverse curriculum, 1.39 for the crossings potential). On the validation layouts, 0.52 of the episodes of one intervention per layout end at the time limit, against 0.32 and 0.29 for the two interventions alone.

*The same total on every layout.* When the solution pays 1.5 on every layout, joint success is 0.49: 0.32 on DQN, 0.51 on VDN and 0.65 on QMIX. Against the first version the difference is +0.05 (95% interval -0.02 to +0.12). It comes from VDN, +0.15 (+0.12 to +0.18), where every seed gains; on DQN it is -0.01 (-0.19 to +0.19), and five of the ten seeds end below 0.25. The version stays 0.16 below the best single intervention (-0.23 to -0.11). So the difference of total explains about half of the loss on VDN and none of it on DQN. The two groups of layouts still differ in when the reward is paid, in what an agent earns by exiting alone, and in the states where the episodes start; these runs do not say which of them matters.

= Level 6: the solver, the runs and what did not carry over <app-level6-problems>

*The level.* The level of LLE has four gems, each paying $+1$ when collected; we remove them, as the other layouts of this study have none: a gem rewards something other than joint success and adds steps to an episode.

#figure(
  image("/figures/level-6.png", width: 55%),
  caption: [Level 6 of LLE, without its gems, at the start of an episode: four agents (top), three lasers, and the four exits at the bottom right.],
) <fig-level6>

*The solver on level 6.* The solver of the $5 times 5$ layouts lists the states that can be reached from the start, by playing every joint action (@sec-background). On level 6 that search is too long. Instead, #Ts is computed once for every placement of the four agents on the free cells, about $3.6 times 10^8$ states, one byte each, backwards from the states where all agents are on an exit: a state is one step further than its nearest successor, and the minimum over joint moves is taken one agent at a time. The rule of LLE that an agent cannot move into a cell another agent stands on is checked separately on the states where two agents are side by side. During training #Ts is read from this array. On every reachable state of the eight layouts of RQ2 and of 40 generated layouts it gives the same #Ts as the exhaustive solver, dead ends and deaths included. It differs in three ways. Joint success is searched within the time limit of the level, so a dead end is a state with no solution that short. The solver's action is the first joint move, in a fixed order, that brings joint success one step closer. The crossings left are counted on the solution these actions give, not as the fewest over all shortest solutions. Building the array for level 6 took 17 minutes on a desktop computer, once for all the runs. As a check on level 6, 912 plans read from the array, from states met in random play, were played in LLE: each reached joint success in exactly #Ts steps.

*Runs.* The learners do not use the settings of RQ1 here: they use those of an earlier experiment on level 6 @molinghen_challenges_2026[section 3.4], where no learner gets the four agents out: runs of 1,000,000 steps, networks of three convolutions followed by two layers of 256 and 128 shared by the agents, a discount of 0.95 and random actions falling over the first 200,000 steps. Two things differ from that experiment: the gems are removed, and the observation is the perspective observation of the rest of this study. The strengths of the interventions are those of RQ1, with one change. The two potentials have discount 1 as everywhere in this study (@sec-reward); the choice comes from this layout, where with the learner's discount ($gamma = 0.95$, $T$ near 20) a step that changes nothing was paid as much as a step of progress adds, and doing nothing for a whole episode paid more than the solution (@tab-level6-problems). The step penalty is scaled to the layout: with the strength of RQ1 an episode in which nothing is done would cost 7.0 here (six crossings left during 78 steps), seven times a death, and the learner would do best to die at once; its strength is set so that such an episode costs what it does on a $5 times 5$ layout, 0.375 (a strength of 0.0008).

IPPO and MAPPO are not in the case study: with the settings that the earlier experiment selected for them on this level, they almost never got an agent out in training in the one seed that was started.

*What did not carry over.*
The design of @sec-setup-level6 is not the one we started from. We first ran level 6 as we run a $5 times 5$ layout, and four things failed (@tab-level6-problems). We report them because each is a way in which a design fixed on small layouts breaks on a larger one.

#figure(
  table(
    columns: (0.8fr, 1.2fr, 1fr),
    align: (left, left, left),
    table.header([What was kept from $5 times 5$], [What happened on level 6], [What we changed]),
    [The solver called for each new state],
    [The interventions that need #Ts or the crossings left at every step ran four to ten times slower than the others.],
    [#Ts computed once for every state, before training.],

    [The learner settings (and the gems of the level)],
    [In one unfinished seed on DQN, VDN and QMIX, only demonstration replay and jump-start solved training episodes; the plain learner and every reward intervention solved none.],
    [The settings of the earlier experiment on the level; the gems removed. Both at once, so their effects are not separated.],

    [The learner's discount in #Ts shaping and the crossings potential],
    [With $gamma = 0.95$ and $T$ near 20, waiting was paid as much as progress. The runs learned to stay alive and did worse than the plain learner.],
    [Discount 1 in the two potentials.],

    [The strength of the step penalty],
    [An episode in which nothing is done cost seven times a death. The runs died within 4 to 15 steps.],
    [The strength divided so that such an episode costs what it does on $5 times 5$.],
  ),
  caption: [What failed when level 6 was run with the design of the $5 times 5$ layouts, and what was changed. The second row is an indication from one unfinished seed.],
) <tab-level6-problems>

= Results per learner <app-results>

The figures of the short runs in @sec-results-rq2 take DQN, VDN and QMIX together. Their learning curves are in @fig-rq2-curves, and the same runs follow for each learner alone, without a test. For level 6 and for dead-end termination, the figures of @sec-results-level6 and @app-deadend already show each learner; @fig-app-rq1-outcomes shows how the evaluation episodes of RQ1 end, @fig-rq1-fit its fit against its generalization at the end of training, @fig-app-rq2-solved has the layouts of RQ2 solved at the end of the run, @fig-app-level6-joint joint success on level 6, and the three figures that follow them the learning curves of each learner in RQ2.

#page(margin: 1.3cm)[
#figure(
  image("/results/rq2-short-runs/curves-mean.png", width: 100%),
  caption: [RQ2, hand-written layouts: learning curves, mean of DQN, VDN and QMIX, ten seeds: share of the seeds that solve the training layout, every 1,000 steps, each point the mean of five evaluations. One row per layout. Left, the reward terms; right, the start-state interventions and demonstration replay; each on the environment reward and on joint exit only. The two thick lines of a panel are the plain learner (grey) and the plain learner with dead-end termination (green) on the reward of that column.],
) <fig-rq2-curves>
]

#figure(
  image("/results/rq1/outcomes.png", width: 100%),
  caption: [RQ1: how the episodes of the last evaluation end on the 500 validation layouts, for each learner, mean of ten seeds. DQfD is not run on DQN.],
) <fig-app-rq1-outcomes>

#figure(
  image("/results/rq1/fit-vs-generalization.png", width: 100%),
  caption: [RQ1, mean of ten seeds. Fit against generalization at the end of training, one mark per method and one panel per learner; squares are on joint exit only. Under the grey line a method solves more of its training layouts than of the test layouts.],
) <fig-rq1-fit>

#page(margin: 1.3cm)[
#figure(
  image("/results/rq2-short-runs/solved.png", width: 100%, height: 88%, fit: "contain"),
  caption: [RQ2, hand-written layouts, one row per learner: share of the seeds whose last evaluation, at 50,000 steps, solves the layout. Left: on the environment reward. Middle: on joint exit only. Right: joint exit only minus environment reward. With ten seeds, every share is a multiple of 0.1.],
) <fig-app-rq2-solved>
]

#figure(
  image("/results/level-6/mean-exit.png", width: 100%),
  caption: [Level 6: share of the four agents that are out at the end of the greedy evaluation, against training steps, mean of five seeds; band from the lowest to the highest seed. Each point of a seed is the mean of its last five evaluations. One row per learner; left, the reward terms, some of them also on joint exit only; right, the start-state interventions.],
) <fig-level6-exit>

#figure(
  image("/results/level-6/mean-joint.png", width: 100%),
  caption: [Level 6: joint success of the greedy evaluation against training steps, for each learner, mean of five seeds (each seed averaged over its last five evaluations); band from the lowest to the highest seed.],
) <fig-app-level6-joint>

#page(margin: 1.3cm)[
  #for learner in ("DQN", "VDN", "QMIX") [
    #figure(
      image("/results/rq2-short-runs/curves-" + learner + ".png", width: 100%),
      caption: [RQ2, hand-written layouts: learning curves of #learner. Share of the ten seeds that solve the training layout, every 1,000 steps, each point the mean of five evaluations. One row per layout; left, the reward terms, right, the start-state interventions and demonstration replay, each on the environment reward and on joint exit only; the thick lines are the plain learner (grey) and the plain learner with dead-end termination (green).],
    )
  ]
]

#page(margin: 1.3cm)[
#figure(
  image("/results/rq2-generated-layouts/speed.png", width: 100%, height: 88%, fit: "contain"),
  caption: [RQ2, the 60 generated layouts, one row per learner and their mean: share of the run during which the layout is solved, two seeds a layout. Box: quartiles over the layouts; line: median; diamond: mean.],
) <fig-app-rq2-generated>
]

= Planned figures, drawn with invented values <app-examples>

No figure of this appendix shows a result. Each one shows the form of a figure that the runs of @sec-setup are to fill, drawn with random values, and says so in red on the picture and in its caption.


#figure(
  image("/figures/examples/rq4-scale.png", width: 62%),
  caption: [#invented The gain of each intervention over the plain learner on the $5 times 5$ layouts with two agents, against its gain on the $7 times 7$ layouts with three agents. One dot per intervention and learner; squares are on joint exit only.],
) <fig-example-rq4>
