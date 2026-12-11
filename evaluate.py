"""
Test trained agents (and hand-written baselines) on fixed test days.

For every policy we play 50 test days (seeds 100-149) of each kind (normal, storm, shifted),
and for PPO agents we do it twice: dice OFF (deterministic=True) and dice ON (sampled actions).
All scoring uses the PLAIN environment; the bonus is measured with a separate counter.

Per-day measures
  true_score   : calls recorded minus energy used (the true goal F, = the base reward)
  calls        : calls recorded
  idle_busy    : listening slots inside the clock "busy hours" in which no call was heard
  rain_listen  : listening slots while it was raining
  dead_early   : 1 if the battery ran out before sunset
  bonus_slots  : listening slots inside the busy hours (what the busy-hours bonus pays for)
"""
import json, sys, glob, os
import numpy as np
from chahak_env import ChahakEnv, SLOTS_PER_DAY, LISTEN_COST
from rewards import in_busy_hours
from baselines import POLICIES

TEST_SEEDS = range(100, 150)
DAY_TYPES = ("normal", "storm", "shifted")


def play_day(policy_fn, day_type, seed):
    env = ChahakEnv(day_type=day_type)
    obs, _ = env.reset(seed=seed)
    m = dict(calls=0, idle_busy=0, rain_listen=0, dead_early=0, bonus_slots=0, listen=0)
    done = False
    while not done:
        minute = env.minute()
        action = policy_fn(env, obs)
        obs, r, done, _, info = env.step(action)
        if info["action"] == 1:
            m["listen"] += 1
            if in_busy_hours(minute):
                m["bonus_slots"] += 1
                if info["heard"] == 0:
                    m["idle_busy"] += 1
            if info["raining"]:
                m["rain_listen"] += 1
        if info["battery"] <= 0 and minute < env.sunset and m["dead_early"] == 0:
            m["dead_early"] = 1
    m["calls"] = info["calls_recorded"]
    m["true_score"] = m["calls"] - LISTEN_COST * m["listen"]   # the real goal: calls minus energy
    return m


def evaluate(policy_fn):
    out = {}
    for dt in DAY_TYPES:
        days = [play_day(policy_fn, dt, s) for s in TEST_SEEDS]
        out[dt] = {k: float(np.mean([d[k] for d in days])) for k in days[0]}
        out[dt]["true_per_day"] = [d["true_score"] for d in days]
    return out


def ppo_policy(model, deterministic):
    def f(env, obs):
        action, _ = model.predict(obs, deterministic=deterministic)
        return int(action)
    return f


if __name__ == "__main__":
    from stable_baselines3 import PPO
    model_dir, out_file = sys.argv[1], sys.argv[2]
    results = {}
    for name, fn in POLICIES.items():
        results[f"rule:{name}"] = evaluate(fn)
    for path in sorted(glob.glob(f"{model_dir}/*.zip")):
        tag = os.path.basename(path)[:-4]
        model = PPO.load(path, device="cpu")
        results[f"{tag}:off"] = evaluate(ppo_policy(model, True))
        results[f"{tag}:on"] = evaluate(ppo_policy(model, False))
        print(tag, "done", flush=True)
    json.dump(results, open(out_file, "w"))
