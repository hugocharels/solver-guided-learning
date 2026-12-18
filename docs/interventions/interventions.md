# Interventions

[Home](../../README.md)

| Note | In one line |
| --- | --- |
| [$T^*$ shaping](tstar-shaping.md) | Adds $c(T - T')$ to the reward of each step, where $T$ and $T'$ are the solver's steps left to joint success before and after the step. |
| [Crossings potential](crossings-potential.md) | Adds $c(n - n')$ to the reward of each step, where $n$ and $n'$ are the crossings left on the solver's solution before and after the step. |
| [Cooperation bonus](cooperation-bonus.md) | Pays a bonus when an agent crosses a beam that another agent blocks. |
| [Step penalty](step-penalty.md) | Charges a small amount each step for each crossing still to make. |
| [PBRS](pbrs.md) | LLE's own potential-based reward shaping: pays the first time an agent steps into a beam. |
| [Jump-start](jump-start.md) | The solver plays the first steps of a training episode, then the learner takes over. |
| [Reverse curriculum](reverse-curriculum.md) | Training episodes start near the end of the solver's solution, and the start moves back towards the beginning as training goes on. |
| [Demonstration replay](demonstration-replay.md) | Transitions of the solver's solutions are put in the replay memory, with no extra loss. |
| [Imitation loss](imitation-loss.md) | A cross-entropy term on the solver's action is added to the PPO loss. |
| [DQfD](dqfd.md) | Deep Q-learning from Demonstrations: the solver's transitions stay in the replay memory for the whole run, with a margin loss and a pre-training phase. |
| [Imitation only](imitation-only.md) | The policy learns only to copy the solver's actions: no reward and no step in the environment. |
| [Dead-end termination](dead-end-termination.md) | A training episode stops as soon as joint success can no longer be reached, and that last step pays nothing. |
