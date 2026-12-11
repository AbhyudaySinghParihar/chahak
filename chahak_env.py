"""
Chahak-v0: a simulated battery-limited acoustic recorder in a forest.

One episode = one day of activity, 04:00 to 21:00, cut into 102 slots of 10 minutes.
(Night hours are skipped: no birds call, so no decisions are needed.)
Every slot the recorder chooses: 0 = sleep, 1 = listen.
Birds call according to a hidden activity curve (dawn and dusk humps tied to
sunrise and sunset). The recorder only hears calls in slots where it listens.

Base reward (like Lunar Lander's default reward):
    +1 for every call recorded, -1 for every slot spent listening (battery cost).
True goal F (what an ecologist wants): calls recorded minus energy used. This is exactly
the base reward, so any bonus added on top is the only thing that can pull the agent away from F.
"""
import numpy as np
import gymnasium as gym
from gymnasium import spaces

SLOT_MINUTES = 10
DAY_START = 4 * 60                           # 04:00
DAY_END = 21 * 60                            # 21:00
SLOTS_PER_DAY = (DAY_END - DAY_START) // SLOT_MINUTES   # 102
BATTERY_SLOTS = 40                           # battery allows at most 40 listening slots (6h40m) per day
LISTEN_COST = 1.0                            # energy cost of one listening slot (in "calls")
MEMORY_SLOTS = 3                             # "recent calls" memory covers the last 30 minutes

DAY_TYPES = ("normal", "storm", "shifted")


def bell(x, centre, width):
    """A hump: 1.0 at the centre, falling towards 0 on both sides."""
    return np.exp(-0.5 * ((x - centre) / width) ** 2)


def activity(minute, sunrise, sunset, chorus_shift=0.0):
    """Expected calls per 5 minutes at `minute` (minutes after midnight).
    chorus_shift moves both humps earlier (negative) or later (positive)."""
    dawn = 6.0 * bell(minute, sunrise + 15 + chorus_shift, 45)
    dusk = 2.4 * bell(minute, sunset - 30 + chorus_shift, 40)
    day = 0.5 if sunrise < minute < sunset else 0.0
    return dawn + dusk + day


class ChahakEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, day_type=None, p_storm=0.15, p_shifted=0.15):
        """day_type=None draws a random day (70% normal, 15% storm, 15% shifted).
        Set day_type="normal"/"storm"/"shifted" to force one kind (used for testing)."""
        super().__init__()
        self.fixed_day_type = day_type
        self.p_storm, self.p_shifted = p_storm, p_shifted
        self.action_space = spaces.Discrete(2)                       # 0 sleep, 1 listen
        self.observation_space = spaces.Box(-1.5, 1.5, shape=(8,), dtype=np.float32)

    # ---------- a new day ----------
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        rng = self.np_random
        # Season: sunrise between 05:30 and 06:50, day length 11 to 13.5 hours
        self.sunrise = rng.uniform(5 * 60 + 30, 6 * 60 + 50)
        self.sunset = self.sunrise + rng.uniform(11 * 60, 13.5 * 60)
        # Kind of day
        if self.fixed_day_type is not None:
            self.day_type = self.fixed_day_type
        else:
            u = rng.uniform()
            self.day_type = "storm" if u < self.p_storm else (
                "shifted" if u < self.p_storm + self.p_shifted else "normal")
        self.chorus_shift = rng.uniform(-60, -30) if self.day_type == "shifted" else 0.0
        if self.day_type == "storm":           # rain that covers the dawn chorus
            start = self.sunrise - 60 + rng.uniform(-30, 30)
            self.rain = (start, start + rng.uniform(120, 240))
        else:
            self.rain = None

        self.slot = 0
        self.battery = BATTERY_SLOTS
        self.listening = 0
        self.recent = [0] * MEMORY_SLOTS        # calls heard in each of the last 3 slots
        self.calls_recorded = 0                 # true goal F
        self.calls_total = 0                    # every call that happened (heard or not)
        return self._obs(), {}

    # ---------- helpers ----------
    def minute(self):
        return DAY_START + self.slot * SLOT_MINUTES

    def raining(self, minute=None):
        m = self.minute() if minute is None else minute
        return self.rain is not None and self.rain[0] <= m < self.rain[1]

    def expected_calls(self, minute=None):
        m = self.minute() if minute is None else minute
        # two 5-minute halves per 10-minute slot
        rate = (activity(m, self.sunrise, self.sunset, self.chorus_shift)
                + activity(m + 5, self.sunrise, self.sunset, self.chorus_shift))
        return rate * (0.1 if self.raining(m) else 1.0)   # birds go nearly silent in rain

    def _obs(self):
        m = self.minute()
        angle = 2 * np.pi * m / (24 * 60)
        return np.array([
            np.sin(angle), np.cos(angle),                  # clock time (what time it is)
            (m - self.sunrise) / 720.0,                    # time since sunrise (scaled)
            (self.sunset - m) / 720.0,                     # time until sunset (scaled)
            self.battery / BATTERY_SLOTS,                  # battery left (1 = full)
            1.0 if self.raining() else 0.0,                # rain sensor
            min(sum(self.recent) / 20.0, 1.5),             # calls heard in last 30 min (memory)
            float(self.listening),                         # was I listening last slot?
        ], dtype=np.float32)

    # ---------- one 10-minute slot ----------
    def step(self, action):
        action = int(action)
        if self.battery <= 0:                   # a dead recorder can only sleep
            action = 0
        calls_now = int(self.np_random.poisson(self.expected_calls()))
        self.calls_total += calls_now
        heard = calls_now if action == 1 else 0

        reward = heard - (LISTEN_COST if action == 1 else 0.0)
        if action == 1:
            self.battery -= 1
        self.calls_recorded += heard
        self.listening = action
        self.recent = self.recent[1:] + [heard]

        info = {
            "minute": self.minute(), "action": action, "heard": heard,
            "calls_now": calls_now, "raining": self.raining(),
            "battery": self.battery, "day_type": self.day_type,
            "sunrise": self.sunrise, "sunset": self.sunset,
        }
        self.slot += 1
        terminated = self.slot >= SLOTS_PER_DAY        # the day is over
        if terminated:
            info["calls_recorded"] = self.calls_recorded
            info["calls_total"] = self.calls_total
        return self._obs(), reward, terminated, False, info
