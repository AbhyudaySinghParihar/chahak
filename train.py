"""
Train one PPO agent on Chahak.

    python train.py --reward busy --seed 3 --steps 1000000

Same PPO settings as the Lunar Lander pilot.
"""
import argparse, os, time
import torch
torch.set_num_threads(1)
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.vec_env import VecNormalize
from chahak_env import ChahakEnv
from rewards import WRAPPERS

p = argparse.ArgumentParser()
p.add_argument("--reward", choices=list(WRAPPERS), required=True)
p.add_argument("--seed", type=int, default=0)
p.add_argument("--steps", type=int, default=1_000_000)
p.add_argument("--ent", type=float, default=0.01)
p.add_argument("--gae", type=float, default=0.98)
p.add_argument("--normrew", type=int, default=1)
p.add_argument("--out", default="models")
a = p.parse_args()

env = make_vec_env(ChahakEnv, n_envs=16, seed=a.seed, wrapper_class=WRAPPERS[a.reward])
if a.normrew:   # scale rewards to a steady size so the critic can learn (observations untouched)
    env = VecNormalize(env, norm_obs=False, norm_reward=True, gamma=0.999)
model = PPO("MlpPolicy", env, n_steps=1024, batch_size=64, n_epochs=4,
            gamma=0.999, gae_lambda=a.gae, ent_coef=a.ent, seed=a.seed, verbose=0)
t0 = time.time()
model.learn(total_timesteps=a.steps)
os.makedirs(a.out, exist_ok=True)
name = f"{a.out}/{a.reward}_seed{a.seed}_ent{a.ent}_gae{a.gae}_nr{a.normrew}"
model.save(name + ".zip")
print(f"saved {name}.zip in {(time.time() - t0) / 60:.1f} min")
