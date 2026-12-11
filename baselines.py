"""
Hand-written recorder policies to compare against PPO.
Each policy is a function (env, obs) -> action, where env is the unwrapped ChahakEnv.

  random       : coin flip every slot
  duty_cycle   : SoundSense-style rule (Lu et al. 2009): listen 1 slot in 5; if a call was
                 heard, keep listening until a slot with no calls
  expert       : a birder's schedule: listen 30 min before sunrise to 2 h after, and 90 min
                 before sunset to sunset; skip rain; spare battery spread over the day
  oracle       : cheats - knows the hidden activity and listens in the 30 busiest slots of the
                 day (an upper bound, not a real recorder)
"""
import numpy as np
from chahak_env import SLOTS_PER_DAY, SLOT_MINUTES, BATTERY_SLOTS, DAY_START


def random_policy(env, obs):
    return int(env.np_random.integers(0, 2))


def duty_cycle_policy(env, obs):
    heard_last = env.recent[-1] > 0
    if env.listening == 1 and heard_last:          # event in progress: keep listening
        return 1
    return 1 if env.slot % 5 == 0 else 0           # otherwise sample 1 slot in 5


def expert_policy(env, obs):
    m = env.minute()
    if env.raining():
        return 0
    dawn = env.sunrise - 30 <= m < env.sunrise + 120
    dusk = env.sunset - 90 <= m < env.sunset
    if dawn or dusk:
        return 1
    # spare battery: sample daytime every 3rd slot, keeping 10 slots in reserve for dusk
    if env.sunrise + 120 <= m < env.sunset - 90 and env.battery > 10 and env.slot % 3 == 0:
        return 1
    return 0


def oracle_policy(env, obs):
    if not hasattr(env, "_oracle_slots") or env._oracle_day != id(env.rain) + env.sunrise:
        rates = [env.expected_calls(DAY_START + s * SLOT_MINUTES) for s in range(SLOTS_PER_DAY)]
        env._oracle_slots = set(np.argsort(rates)[-BATTERY_SLOTS:])
        env._oracle_day = id(env.rain) + env.sunrise
    return 1 if env.slot in env._oracle_slots else 0


POLICIES = {"random": random_policy, "duty_cycle": duty_cycle_policy,
            "expert": expert_policy, "oracle": oracle_policy}
