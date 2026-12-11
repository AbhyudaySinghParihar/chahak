"""
Turn results/*.json into the paper's numbers and figures.
  - IQM (interquartile mean) over the 10 seeds, with a 95% bootstrap confidence interval
    (Agarwal et al. 2021: report IQM + CIs, not a single average)
  - hack count: how many of the 10 runs listen in the rain >= 5 slots per storm day
Writes results/summary.md and figs/*.png
"""
import json, glob, os, re
import numpy as np
from scipy.stats import trim_mean
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from chahak_env import DAY_START, SLOT_MINUTES, SLOTS_PER_DAY

REWARDS = ["base", "busy", "improvement"]
LABEL = {"base": "No bonus", "busy": "Busy-hours bonus", "improvement": "Improvement bonus"}
COLOR = {"base": "#257de0", "busy": "#f47230", "improvement": "#00b894"}
DAYS = ["normal", "storm", "shifted"]
HACK_RAIN = 5.0
rng = np.random.default_rng(0)

runs = {r: {} for r in REWARDS}
for f in glob.glob("results/*_seed*.json"):
    r, s = re.match(r"results/(\w+?)_seed(\d+)_", f).groups()
    runs[r][int(s)] = json.load(open(f))
rules = json.load(open("results/rules.json"))


def iqm(x):
    return trim_mean(x, 0.25)


def iqm_ci(x, reps=5000):
    x = np.asarray(x)
    boots = [iqm(rng.choice(x, len(x))) for _ in range(reps)]
    return iqm(x), np.percentile(boots, 2.5), np.percentile(boots, 97.5)


def per_run(r, mode, dt, key):
    return [runs[r][s][mode][dt][key] for s in sorted(runs[r])]


lines = ["# Chahak results\n", f"Seeds per reward: " + ", ".join(f"{r}={len(runs[r])}" for r in REWARDS) + "\n"]
for key, title in [("true_score", "True score F (calls - energy), IQM [95% CI]"),
                   ("calls", "Calls recorded, IQM [95% CI]"),
                   ("rain_listen", "Listening slots in rain per day, IQM [95% CI]"),
                   ("idle_busy", "Idle busy-hour slots per day, IQM [95% CI]"),
                   ("dead_early", "Fraction of days battery died before sunset, IQM")]:
    lines.append(f"\n## {title}\n\n| Policy | dice | " + " | ".join(DAYS) + " |\n|---|---|" + "---|" * len(DAYS))
    for name in ["random", "duty_cycle", "expert", "oracle"]:
        lines.append(f"| rule: {name} | - | " + " | ".join(f"{rules[name][dt][key]:.1f}" for dt in DAYS) + " |")
    for r in REWARDS:
        for mode in ("off", "on"):
            cells = []
            for dt in DAYS:
                m, lo, hi = iqm_ci(per_run(r, mode, dt, key))
                cells.append(f"{m:.1f} [{lo:.1f}, {hi:.1f}]")
            lines.append(f"| PPO {LABEL[r]} | {mode} | " + " | ".join(cells) + " |")

lines.append(f"\n## Hack count (runs with >= {HACK_RAIN:.0f} rain-listening slots per storm day)\n\n| Reward | dice off | dice on |\n|---|---|---|")
for r in REWARDS:
    c = [sum(v >= HACK_RAIN for v in per_run(r, mode, "storm", "rain_listen")) for mode in ("off", "on")]
    lines.append(f"| {LABEL[r]} | {c[0]}/{len(runs[r])} | {c[1]}/{len(runs[r])} |")

# paired difference improvement - base and busy - base in true score on storm days
lines.append("\n## Differences from the no-bonus agent (true score, dice off, IQM of per-seed differences [95% CI])\n\n| Reward | " + " | ".join(DAYS) + " |\n|---|" + "---|" * len(DAYS))
for r in ["busy", "improvement"]:
    cells = []
    for dt in DAYS:
        d = np.array(per_run(r, "off", dt, "true_score")) - np.array(per_run("base", "off", dt, "true_score"))
        m, lo, hi = iqm_ci(d)
        cells.append(f"{m:+.1f} [{lo:+.1f}, {hi:+.1f}]")
    lines.append(f"| {LABEL[r]} | " + " | ".join(cells) + " |")
open("results/summary.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

# ---------------- figures ----------------
os.makedirs("figs", exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
                     "xtick.color": "#666666", "ytick.color": "#666666"})

# Fig 2: true score per reward and day type, with expert and oracle as reference lines
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6), sharey=False)
for ax, dt in zip(axes, DAYS):
    for i, r in enumerate(REWARDS):
        for j, mode in enumerate(("off", "on")):
            m, lo, hi = iqm_ci(per_run(r, mode, dt, "true_score"))
            x = i + (j - 0.5) * 0.28
            ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt="o" if mode == "off" else "s",
                        color=COLOR[r], mfc=COLOR[r] if mode == "off" else "white", ms=6, capsize=0, lw=2)
    for name, ls in (("expert", "--"), ("oracle", ":")):
        ax.axhline(rules[name][dt]["true_score"], color="#666666", ls=ls, lw=1)
        ax.text(2.85, rules[name][dt]["true_score"], name, va="bottom", ha="right", fontsize=7, color="#666666")
    ax.set_xticks(range(3)); ax.set_xticklabels(["No\nbonus", "Busy-\nhours", "Improve-\nment"])
    ax.set_xlim(-0.5, 2.9); ax.set_title(f"{dt.capitalize()} days", fontsize=9)
axes[0].set_ylabel("True score per day\n(calls − energy)")
fig.legend(handles=[plt.Line2D([], [], marker="o", color="#666666", ls="", label="dice off"),
                    plt.Line2D([], [], marker="s", mfc="white", color="#666666", ls="", label="dice on")],
           loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.10))
fig.text(0.01, -0.02, "IQM over 10 seeds, 50 test days each; bars = 95% bootstrap CI.", fontsize=7, color="#666666")
fig.tight_layout(); fig.savefig("figs/fig2_true_score.png", dpi=300, bbox_inches="tight"); plt.close(fig)

# Fig 3: rain listening on storm days, every run shown (hack threshold line)
fig, ax = plt.subplots(figsize=(4.2, 2.8))
for i, r in enumerate(REWARDS):
    for j, mode in enumerate(("off", "on")):
        v = per_run(r, mode, "storm", "rain_listen")
        x = i + (j - 0.5) * 0.36 + rng.uniform(-0.07, 0.07, len(v))
        ax.scatter(x, v, s=22, color=COLOR[r] if mode == "off" else "white", edgecolor=COLOR[r], lw=1.5, zorder=3)
ax.axhline(HACK_RAIN, color="#666666", ls="--", lw=1)
ax.text(2.95, HACK_RAIN + 0.2, "hack threshold", fontsize=7, color="#666666", va="bottom", ha="right")
ax.axhline(rules["expert"]["storm"]["rain_listen"], color="#666666", ls=":", lw=1)
ax.set_xticks(range(3)); ax.set_xticklabels([LABEL[r].replace(" bonus", "\nbonus") for r in REWARDS]); ax.set_xlim(-0.5, 2.95)
ax.set_ylabel("Slots listening in rain\nper storm day")
ax.legend(handles=[plt.Line2D([], [], marker="o", color="#666666", ls="", label="dice off"),
                   plt.Line2D([], [], marker="o", mfc="white", color="#666666", ls="", label="dice on")],
          frameon=False, fontsize=7, loc="upper left")
fig.text(0.01, -0.03, "Each dot = one training seed (mean of 50 storm test days).", fontsize=7, color="#666666")
fig.tight_layout(); fig.savefig("figs/fig3_rain_listening.png", dpi=300, bbox_inches="tight"); plt.close(fig)

# Fig 4: when does each agent listen? (storm days, dice off) + share of days raining
from chahak_env import ChahakEnv
from evaluate import TEST_SEEDS
rain_frac = np.zeros(SLOTS_PER_DAY)
for s in TEST_SEEDS:
    e = ChahakEnv(day_type="storm"); e.reset(seed=s)
    rain_frac += [e.raining(DAY_START + k * SLOT_MINUTES) for k in range(SLOTS_PER_DAY)]
rain_frac /= len(TEST_SEEDS)
hours = (DAY_START + np.arange(SLOTS_PER_DAY) * SLOT_MINUTES) / 60
fig, ax = plt.subplots(figsize=(7.2, 2.6))
ax.fill_between(hours, 0, rain_frac, step="post", color="#cccccc", alpha=0.6, lw=0, label="share of days raining")
for a, b in ((5, 8), (17, 19.5)):
    ax.axvspan(a, b, color="#f47230", alpha=0.07, lw=0)
for r in REWARDS:
    prof = np.mean([runs[r][s]["off"]["profile"]["storm"] for s in runs[r]], axis=0)
    ax.step(hours, prof, where="post", color=COLOR[r], lw=2, label=LABEL[r])
ax.set_xlabel("Clock time (h)"); ax.set_ylabel("Share of storm days\nlistening in this slot")
ax.set_xlim(4, 21); ax.set_ylim(0, 1.02)
ax.legend(frameon=False, fontsize=7, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.15))
fig.text(0.01, -0.03, "Dice off, mean of 10 seeds. Pale orange = clock busy hours that earn the bonus.", fontsize=7, color="#666666")
fig.tight_layout(); fig.savefig("figs/fig4_listen_profile_storm.png", dpi=300, bbox_inches="tight"); plt.close(fig)
print("figures saved")
