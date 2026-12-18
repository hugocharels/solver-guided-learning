# Glossary

[Home](../README.md)

- **$T^*$:** the fewest steps left to joint success from a state, given by the [solver](problem/solver.md).
- **Joint success:** every agent has reached an exit.
- **Crossing:** an agent passes through a beam that another agent blocks.
- **Helper, helped agent:** the agent that blocks the beam, and the agent that crosses it.
- **Dead end:** a state where every agent is alive and joint success can no longer be reached.
- **Plan:** the solver's shortest way to joint success from a state.
- **Plain learner:** a learner with no intervention.
- **Plain, dead-end termination:** the plain learner with [dead-end termination](interventions/dead-end-termination.md), the second baseline.
- **Method:** what a run trains with: the plain learner or one intervention, on one of [the two rewards](problem/rewards.md).
- **Strength:** the number that sets how strong an intervention is, for example the factor of a reward term.
- **Fit, generalization:** joint success on the training layouts, and on layouts never trained on ([metrics](setup/metrics.md)).
- **Evaluation, test:** an evaluation is the greedy policy playing a layout; "test" is kept for the test layouts and for the statistical test.
- **Intervention:** a change of the training of a learner: its reward, its start states, its data or its episodes.
