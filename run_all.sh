#!/bin/bash
# Trains 3 rewards x 10 seeds, 2 at a time (one per CPU core). Skips runs already saved.
cd "$(dirname "$0")" && mkdir -p logs models
for s in 0 1 2 3 4 5 6 7 8 9; do for r in base busy improvement; do
  f="models/${r}_seed${s}_ent0.01_gae0.98_nr1.zip"
  [ -f "$f" ] || echo "$r $s"
done; done | xargs -P 2 -L 1 bash -c 'python3 train.py --reward $0 --seed $1 --steps 1000000 --out models > logs/$0_$1.log 2>&1'
echo ALL_DONE
