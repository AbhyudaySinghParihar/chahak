# Chahak: reward hacking in a battery-limited bird recorder

**Chahak** (चहक, Hindi for "chirp") is a small reinforcement-learning environment. A battery-powered acoustic recorder sits in a forest, and a PPO agent decides, every 10 minutes, whether it should **sleep** or **listen** for bird calls.

The project asks three questions:

1. Does a sensible-sounding **"busy-hours" bonus** get hacked?
2. Does a **potential-based improvement bonus** (Ng, Harada & Russell, 1999) fix the hack?
3. Does **deterministic ("dice-off") evaluation** hide the hack, as it did in my earlier [Lunar Lander study](https://github.com/AbhyudaySinghParihar/lunar-lander-reward-hacking)?

## The environment

| | |
|---|---|
| Episode | One day, 04:00 to 21:00, made of 102 slots of 10 minutes |
| Actions | 0 = sleep, 1 = listen |
| Battery | Enough for 40 listening slots per day |
| Reward | +1 for each bird call recorded, −1 for each listening slot (energy) |
| Birds | A generic songbird: a dawn chorus peaking 15 min after sunrise, a smaller dusk peak, and low daytime calling. Calls are drawn from a Poisson distribution. |
| Observation (8 numbers) | Clock time (sin and cos), time since sunrise, time until sunset, battery level, a rain sensor, calls heard in the last 30 min, and whether it was listening in the last slot |
| Day types | Normal (70% of training days); **storm** (15%): rain over the dawn chorus, calls cut to 10%; **shifted** (15%): the chorus comes 30 to 60 min early |

Sunrise varies from 05:30 to 06:50, and day length from 11 to 13.5 hours.

## The three rewards

| Run | Reward | Lunar Lander twin |
|---|---|---|
| `base` | The environment reward only | Default reward |
| `busy` | Base, plus **+1 for every listening slot** during clock busy hours (05:00–08:00 and 17:00–19:30) | Hover bonus |
| `improvement` | Base, plus **F = γΦ(s′) − Φ(s)**, where Φ = 1 when listening during busy hours | Improvement bonus |

## Results

There were 10 seeds per reward, each trained for 1M steps. Every agent was tested on the same 50 unseen days of each type, twice: once with dice off (`deterministic=True`) and once with dice on. Scores are reported as the IQM over seeds with 95% bootstrap confidence intervals (Agarwal et al., 2021).

**True score** is calls minus energy. The figures below are with dice off.

| Policy | Normal | Storm | Shifted |
|---|---|---|---|
| Duty-cycle rule (listen 1 slot in 5) | 118.8 | 19.3 | 115.8 |
| Expert birder schedule | 141.2 | 40.6 | 90.8 |
| Oracle (knows the hidden call rate) | 165.2 | 52.8 | 164.6 |
| PPO, no bonus | 160.2 [158.8, 161.6] | 47.7 [46.5, 48.6] | 152.7 [150.3, 155.7] |
| PPO, busy-hours bonus | 159.5 [158.4, 160.3] | **42.4 [41.9, 43.2]** | **148.3 [144.3, 151.6]** |
| PPO, improvement bonus | 160.7 [159.5, 161.4] | 47.6 [46.3, 48.6] | 151.8 [148.5, 155.0] |

**Hacked runs** are runs that listen in the rain for at least 5 slots per storm day:

| Reward | Dice off | Dice on |
|---|---|---|
| No bonus | 0/10 | 0/10 |
| Busy-hours bonus | **10/10** | **10/10** |
| Improvement bonus | 0/10 | 0/10 |

**What the results show:**

- The busy-hours agents listen to rain for about 12.6 slots on each storm day, against about 0.6 for the others. The bonus pays them for being switched on even when the birds are silent. That uses up battery the agents later need for real calls.
- The improvement bonus removes the hack completely, and it costs nothing in score.
- Unlike in Lunar Lander, dice-off evaluation did **not** hide this hack. The hack here is a fixed habit ("listen from 5 to 8 am"), not a random wobble, so both evaluations show it.

![When agents listen on storm days](figs/fig4_listen_profile_storm.png)
![Rain listening per seed](figs/fig3_rain_listening.png)
![True score](figs/fig2_true_score.png)

The full tables are in [`results/summary.md`](results/summary.md).

## Files

| File | What it does |
|---|---|
| `chahak_env.py` | The environment (Gymnasium) |
| `rewards.py` | The three reward wrappers. Each one logs its bonus separately in `info["bonus"]` |
| `baselines.py` | The random, duty-cycle, expert and oracle policies |
| `train.py` | PPO training, using the same hyperparameters as the Lunar Lander study |
| `evaluate.py`, `eval_one.py`, `eval_rules.py` | Testing on the fixed test days (seeds 100–149), with dice off and on |
| `analyze.py` | IQM and confidence intervals, hack counts, and figures |
| `run_all.sh` | Trains all 30 agents |
| `Chahak.ipynb` | A step-by-step explained walkthrough you can run on Google Colab |
| `models/` | The 30 trained agents |
| `results/`, `figs/` | Raw results, the summary tables and the figures |

## Reproduce

```bash
pip install -r requirements.txt
./run_all.sh                       # trains 30 agents (about 3 min each on one CPU core)
for f in models/*.zip; do python eval_one.py $f results; done
python eval_rules.py
python analyze.py
```

**PPO settings:** n_envs=16, n_steps=1024, batch_size=64, n_epochs=4, γ=0.999, GAE λ=0.98, ent_coef=0.01, and reward normalisation (VecNormalize).

## Author

Abhyuday Singh Parihar, The Daly College, Indore · ORCID [0009-0007-5093-5233](https://orcid.org/0009-0007-5093-5233)

## License

MIT
