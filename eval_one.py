"""
Test ONE trained agent (dice off and dice on) and save the results as JSON.
    python eval_one.py models/busy_seed3_ent0.01_gae0.98_nr1.zip results/
Also saves, for each kind of day, how often the agent listens at each time slot
(used for the "when does it listen?" figure).
"""
import json, os, sys
import numpy as np
import torch
torch.set_num_threads(1)
from stable_baselines3 import PPO
from chahak_env import ChahakEnv, SLOTS_PER_DAY
from evaluate import evaluate, ppo_policy, TEST_SEEDS, DAY_TYPES


def listen_profile(policy_fn):
    """Fraction of test days on which the policy listened in each slot, per kind of day."""
    prof = {}
    for dt in DAY_TYPES:
        counts = np.zeros(SLOTS_PER_DAY)
        for s in TEST_SEEDS:
            env = ChahakEnv(day_type=dt)
            obs, _ = env.reset(seed=s)
            done = False
            while not done:
                slot = env.slot
                obs, r, done, _, info = env.step(policy_fn(env, obs))
                counts[slot] += info["action"]
        prof[dt] = (counts / len(TEST_SEEDS)).tolist()
    return prof


if __name__ == "__main__":
    path, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    tag = os.path.basename(path)[:-4]
    model = PPO.load(path, device="cpu")
    res = {}
    for mode, det in (("off", True), ("on", False)):
        fn = ppo_policy(model, det)
        res[mode] = evaluate(fn)
        res[mode]["profile"] = listen_profile(fn)
    json.dump(res, open(f"{out_dir}/{tag}.json", "w"))
    print(tag, "evaluated")
