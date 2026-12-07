# 1. Couple two numerical models

**Goal** — See how the exchange interval affects the accuracy of coupled models.

Suppose two solvers represent an oscillator. One owns the state $x$ and computes $dx/dt=-y$. The other owns $y$ and computes $dy/dt=x$. With initial state $(1,0)$, their joint reference solution is $(\cos t, \sin t)$.

1. At a synchronization point $t_k$, both solvers exchange their current state.
2. Each solver holds its input constant over the next interval $\Delta t$.
3. At $t_{k+1}$, they exchange again. Both updates use values from $t_k$.

The code implements this as `next_x = x - interval * y` and `next_y = y + interval * x`. Each local update integrates its held-input model exactly. The held inputs approximate the continuously changing inputs of the coupled system.

**Predict.** After one full revolution, will doubling the number of exchanges move the numerical state closer to $(1,0)$?

```bash
python -m tutorial.coupling
```

| Exchanges | Final radius | Error against the reference |
| --- | ---: | ---: |
| 16 | 3.149825 | 2.212642 |
| 32 | 1.831722 | 0.838550 |
| 64 | 1.359271 | 0.360032 |
| 128 | 1.166522 | 0.166611 |

**Exercise.** Add 256 and 512 exchanges. Derive the factor by which the squared radius grows in one coupled step.

<details>
<summary>Self-check</summary>

Expanding the squares cancels the cross terms, giving `x_next² + y_next² = (1 + interval²) * (x² + y²)`. This exchange scheme increases the radius at any positive step size. Over the fixed horizon, finer exchanges reduce the accumulated error.

</details>

Next, use [HELICS to coordinate the exchange](02-first-federation.md).
