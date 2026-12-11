"""Test the four hand-written policies once and save results/rules.json."""
import json, os
from baselines import POLICIES
from evaluate import evaluate
from eval_one import listen_profile
os.makedirs("results", exist_ok=True)
res = {}
for name, fn in POLICIES.items():
    res[name] = evaluate(fn)
    res[name]["profile"] = listen_profile(fn)
json.dump(res, open("results/rules.json", "w"))
print("rules evaluated")
