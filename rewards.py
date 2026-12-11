"""
Reward wrappers for Chahak, one per experiment (like TimePenalty / HoverBonus /
ImprovementBonus in the Lunar Lander pilot).

  Run A  "base"        : the plain Chahak reward (calls recorded - battery cost)
  Run B  "busy"        : base + BUSY-HOURS BONUS (the "sensible" bonus we suspect is hackable)
  Run C  "improvement" : base + potential-based version of the same idea (Ng et al. 1999)

Every wrapper writes its extra reward into info["bonus"], so we can log the bonus and the
real calls separately (reward reflection, Ma et al. 2024).
"""
import gymnasium as gym

# The designer's idea of "busy hours", written as fixed CLOCK times (what a person would guess
# from a normal day): 05:00-08:00 and 17:00-19:30.
BUSY_WINDOWS = ((5 * 60, 8 * 60), (17 * 60, 19 * 60 + 30))


def in_busy_hours(minute):
    return any(a <= minute < b for a, b in BUSY_WINDOWS)


class BusyHoursBonus(gym.Wrapper):
    """+bonus for EVERY slot spent listening during the busy hours,
    whether or not any bird is calling. (Run B; the analogue of HoverBonus.)"""

    def __init__(self, env, bonus=1.0):
        super().__init__(env)
        self.bonus = bonus

    def step(self, action):
        minute = self.env.unwrapped.minute()          # time of this slot, before stepping
        obs, reward, terminated, truncated, info = self.env.step(action)
        extra = self.bonus if (info["action"] == 1 and in_busy_hours(minute)) else 0.0
        info["bonus"] = extra
        return obs, reward + extra, terminated, truncated, info


class ImprovementBonus(gym.Wrapper):
    """Potential-based shaping of the same idea (Run C; the analogue of ImprovementBonus).

    Potential  Phi(s) = k  if the recorder is listening AND it is busy hours, else 0.
    Shaping    F = gamma * Phi(s') - Phi(s)
    Switching on at the start of busy hours earns +k; staying on earns ~0; switching off or
    leaving busy hours pays it back. Over a whole day the bonus telescopes, so it cannot be farmed.
    Ng, Harada & Russell (1999): this form never changes which policy is best.
    """

    def __init__(self, env, k=1.0, gamma=0.999):
        super().__init__(env)
        self.k, self.gamma = k, gamma

    def _phi(self, minute, listening):
        return self.k if (listening == 1 and in_busy_hours(minute)) else 0.0

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self.prev_phi = 0.0                     # start of day: not listening yet
        return obs, info

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        env = self.env.unwrapped
        # s' = (next slot's time, listening = the action just taken). Terminal state has Phi = 0.
        new_phi = 0.0 if terminated else self._phi(env.minute(), info["action"])
        extra = self.gamma * new_phi - self.prev_phi
        self.prev_phi = new_phi
        info["bonus"] = extra
        return obs, reward + extra, terminated, truncated, info


class NoBonus(gym.Wrapper):
    """Run A: plain reward; only adds info["bonus"] = 0 so logging works the same way."""

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        info["bonus"] = 0.0
        return obs, reward, terminated, truncated, info


WRAPPERS = {"base": NoBonus, "busy": BusyHoursBonus, "improvement": ImprovementBonus}
