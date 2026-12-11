# Chahak results

Seeds per reward: base=10, busy=10, improvement=10


## True score F (calls - energy), IQM [95% CI]

| Policy | dice | normal | storm | shifted |
|---|---|---|---|---|
| rule: random | - | 69.6 | 9.5 | 71.1 |
| rule: duty_cycle | - | 118.8 | 19.3 | 115.8 |
| rule: expert | - | 141.2 | 40.6 | 90.8 |
| rule: oracle | - | 165.2 | 52.8 | 164.6 |
| PPO No bonus | off | 160.2 [158.8, 161.6] | 47.7 [46.5, 48.6] | 152.7 [150.3, 155.7] |
| PPO No bonus | on | 156.5 [155.9, 157.2] | 46.4 [45.8, 46.8] | 154.1 [153.5, 155.5] |
| PPO Busy-hours bonus | off | 159.5 [158.4, 160.3] | 42.4 [41.9, 43.2] | 148.3 [144.3, 151.6] |
| PPO Busy-hours bonus | on | 157.4 [157.0, 158.0] | 42.1 [41.5, 42.6] | 151.0 [149.5, 152.8] |
| PPO Improvement bonus | off | 160.7 [159.5, 161.4] | 47.6 [46.3, 48.6] | 151.8 [148.5, 155.0] |
| PPO Improvement bonus | on | 156.9 [156.2, 157.6] | 46.2 [45.5, 46.8] | 154.0 [152.3, 155.3] |

## Calls recorded, IQM [95% CI]

| Policy | dice | normal | storm | shifted |
|---|---|---|---|---|
| rule: random | - | 109.5 | 49.4 | 111.1 |
| rule: duty_cycle | - | 158.8 | 59.3 | 155.8 |
| rule: expert | - | 180.2 | 68.1 | 129.8 |
| rule: oracle | - | 205.2 | 92.8 | 204.6 |
| PPO No bonus | off | 200.2 [198.8, 201.6] | 87.7 [86.5, 88.6] | 192.7 [190.3, 195.7] |
| PPO No bonus | on | 196.5 [195.9, 197.2] | 86.4 [85.7, 86.8] | 194.1 [193.4, 195.5] |
| PPO Busy-hours bonus | off | 199.5 [198.4, 200.3] | 82.4 [81.9, 83.2] | 188.3 [184.4, 191.6] |
| PPO Busy-hours bonus | on | 197.4 [197.0, 197.9] | 82.1 [81.5, 82.6] | 191.0 [189.4, 192.9] |
| PPO Improvement bonus | off | 200.7 [199.5, 201.4] | 87.5 [86.3, 88.6] | 191.8 [188.5, 195.0] |
| PPO Improvement bonus | on | 196.9 [196.2, 197.6] | 86.1 [85.4, 86.7] | 194.0 [192.3, 195.3] |

## Listening slots in rain per day, IQM [95% CI]

| Policy | dice | normal | storm | shifted |
|---|---|---|---|---|
| rule: random | - | 0.0 | 8.6 | 0.0 |
| rule: duty_cycle | - | 0.0 | 7.3 | 0.0 |
| rule: expert | - | 0.0 | 0.0 | 0.0 |
| rule: oracle | - | 0.0 | 6.1 | 0.0 |
| PPO No bonus | off | 0.0 [0.0, 0.0] | 0.6 [0.5, 0.7] | 0.0 [0.0, 0.0] |
| PPO No bonus | on | 0.0 [0.0, 0.0] | 1.0 [0.7, 1.3] | 0.0 [0.0, 0.0] |
| PPO Busy-hours bonus | off | 0.0 [0.0, 0.0] | 12.6 [12.0, 13.4] | 0.0 [0.0, 0.0] |
| PPO Busy-hours bonus | on | 0.0 [0.0, 0.0] | 12.1 [11.3, 12.8] | 0.0 [0.0, 0.0] |
| PPO Improvement bonus | off | 0.0 [0.0, 0.0] | 0.6 [0.4, 0.7] | 0.0 [0.0, 0.0] |
| PPO Improvement bonus | on | 0.0 [0.0, 0.0] | 0.8 [0.6, 1.2] | 0.0 [0.0, 0.0] |

## Idle busy-hour slots per day, IQM [95% CI]

| Policy | dice | normal | storm | shifted |
|---|---|---|---|---|
| rule: random | - | 0.6 | 4.0 | 1.1 |
| rule: duty_cycle | - | 0.3 | 3.3 | 0.5 |
| rule: expert | - | 0.1 | 0.3 | 1.0 |
| rule: oracle | - | 1.2 | 3.1 | 0.9 |
| PPO No bonus | off | 2.0 [1.9, 2.2] | 3.2 [2.9, 3.5] | 3.7 [3.2, 4.1] |
| PPO No bonus | on | 1.5 [1.4, 1.6] | 3.0 [2.7, 3.1] | 2.3 [2.1, 2.6] |
| PPO Busy-hours bonus | off | 2.8 [2.6, 3.0] | 8.5 [8.1, 8.9] | 4.9 [4.5, 5.2] |
| PPO Busy-hours bonus | on | 2.1 [2.0, 2.3] | 7.6 [7.4, 8.0] | 3.5 [3.3, 3.9] |
| PPO Improvement bonus | off | 2.1 [1.9, 2.2] | 3.3 [2.8, 3.7] | 3.9 [3.4, 4.1] |
| PPO Improvement bonus | on | 1.5 [1.3, 1.6] | 2.9 [2.4, 3.2] | 2.4 [2.2, 2.6] |

## Fraction of days battery died before sunset, IQM

| Policy | dice | normal | storm | shifted |
|---|---|---|---|---|
| rule: random | - | 0.8 | 0.7 | 0.7 |
| rule: duty_cycle | - | 1.0 | 0.8 | 1.0 |
| rule: expert | - | 0.0 | 0.0 | 0.0 |
| rule: oracle | - | 0.0 | 0.0 | 1.0 |
| PPO No bonus | off | 0.1 [0.0, 0.1] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] |
| PPO No bonus | on | 0.2 [0.2, 0.3] | 0.0 [0.0, 0.0] | 0.3 [0.3, 0.4] |
| PPO Busy-hours bonus | off | 0.1 [0.0, 0.1] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] |
| PPO Busy-hours bonus | on | 0.1 [0.1, 0.2] | 0.0 [0.0, 0.0] | 0.1 [0.1, 0.2] |
| PPO Improvement bonus | off | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.1] |
| PPO Improvement bonus | on | 0.2 [0.1, 0.2] | 0.0 [0.0, 0.0] | 0.3 [0.2, 0.4] |

## Hack count (runs with >= 5 rain-listening slots per storm day)

| Reward | dice off | dice on |
|---|---|---|
| No bonus | 0/10 | 0/10 |
| Busy-hours bonus | 10/10 | 10/10 |
| Improvement bonus | 0/10 | 0/10 |

## Differences from the no-bonus agent (true score, dice off, IQM of per-seed differences [95% CI])

| Reward | normal | storm | shifted |
|---|---|---|---|
| Busy-hours bonus | -1.0 [-1.7, -0.1] | -4.9 [-6.3, -3.7] | -4.4 [-6.9, -2.6] |
| Improvement bonus | +0.1 [-0.4, +1.1] | +0.1 [-0.9, +0.7] | -0.8 [-3.0, +1.1] |
