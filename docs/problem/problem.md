# Problem

[Home](../../README.md)

| Note | In one line |
| --- | --- |
| [The environment (LLE)](environment.md) | The Laser Learning Environment: a grid world where agents of a colour block the laser of their colour, and die in a laser of another colour. |
| [Required cooperation](required-cooperation.md) | A layout requires cooperation when joint success is impossible unless one agent blocks a beam for the other. |
| [The two rewards](rewards.md) | Every method is trained on one of two rewards. |
| [The solver](solver.md) | Gives, for a state of a layout, $T^*$: the fewest steps left to joint success, or that joint success can no longer be reached. |
| [Related work](related-work.md) | What exists already: a privileged teacher for decentralized agents, demonstrations, start-state curricula, shaping, and generalization to unseen layouts. |
| [The layouts](layouts.md) | 5x5 grids with two agents and one laser, generated and certified to require cooperation, split into training, validation and test layouts. |
