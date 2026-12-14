"""Two developers race to deploy a powerful AI system. Each chooses how much
safety effort to keep. Less safety means more speed and more risk. The script
finds the equilibrium safety level and tests three governance levers.

Usage:
    python race.py
"""

import json
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "outputs")
GRID = np.round(np.linspace(0, 1, 21), 2)


def load_params(path=os.path.join(HERE, "params.json")):
    with open(path) as f:
        return json.load(f)


def win_prob(s_a, s_b, gap, speed_gain, noise):
    """Chance that A deploys first. Cutting safety adds speed."""
    lead = gap + speed_gain * (s_b - s_a)
    return 1.0 / (1.0 + np.exp(-lead / noise))


def payoff(s_own, s_other, gap, p):
    """Expected payoff to a developer with capability lead `gap`."""
    win = win_prob(s_own, s_other, gap, p["speed_gain"], p["noise"])
    floor = p["safety_floor"]
    if floor > 0:
        own_caught = p["detection"] if s_own < floor else 0.0
        other_caught = p["detection"] if s_other < floor else 0.0
        # A developer caught under the floor is stopped and the other deploys.
        win = (own_caught * (1 - other_caught) * 0.0
               + (1 - own_caught) * other_caught * 1.0
               + (1 - own_caught) * (1 - other_caught) * win
               + own_caught * other_caught * 0.5)
    safe_if_own = 1 - p["base_risk"] * (1 - s_own)
    safe_if_other = 1 - p["base_risk"] * (1 - s_other)
    return win * safe_if_own + (1 - win) * safe_if_other * (1 - p["enmity"])


def payoff_tables(p):
    n = len(GRID)
    u_a = np.zeros((n, n))
    u_b = np.zeros((n, n))
    for i, s_a in enumerate(GRID):
        for j, s_b in enumerate(GRID):
            u_a[i, j] = payoff(s_a, s_b, p["capability_gap"], p)
            u_b[i, j] = payoff(s_b, s_a, -p["capability_gap"], p)
    return u_a, u_b


def equilibrium(p):
    """Pure strategy Nash equilibrium on the grid. If several exist the one
    with the lowest total safety is returned, so results are a worst case."""
    u_a, u_b = payoff_tables(p)
    regret_a = u_a.max(axis=0, keepdims=True) - u_a
    regret_b = u_b.max(axis=1, keepdims=True) - u_b
    regret = np.maximum(regret_a, regret_b)
    best = regret.min()
    candidates = np.argwhere(regret <= best + 1e-9)
    i, j = min(candidates, key=lambda ij: GRID[ij[0]] + GRID[ij[1]])
    s_a, s_b = GRID[i], GRID[j]
    win = win_prob(s_a, s_b, p["capability_gap"], p["speed_gain"], p["noise"])
    disaster = p["base_risk"] * (win * (1 - s_a) + (1 - win) * (1 - s_b))
    return {"safety_a": s_a, "safety_b": s_b, "disaster_prob": disaster,
            "is_exact_nash": bool(best < 1e-9)}


def with_changes(p, **changes):
    q = dict(p)
    q.update(changes)
    return q


def sweep_enmity(p):
    rows = []
    for speed_gain in p["speed_gain_levels"]:
        for enmity in np.round(np.linspace(0, 1, 11), 1):
            eq = equilibrium(with_changes(p, enmity=float(enmity), speed_gain=speed_gain))
            rows.append({"speed_gain": speed_gain, "enmity": enmity,
                         "mean_safety": (eq["safety_a"] + eq["safety_b"]) / 2,
                         "disaster_prob": eq["disaster_prob"]})
    return pd.DataFrame(rows)


def sweep_gap(p):
    rows = []
    for gap in np.round(np.linspace(0, 2, 9), 2):
        eq = equilibrium(with_changes(p, capability_gap=float(gap)))
        rows.append({"capability_gap": gap, "leader_safety": eq["safety_a"],
                     "follower_safety": eq["safety_b"], "disaster_prob": eq["disaster_prob"]})
    return pd.DataFrame(rows)


def compare_policies(p):
    rows = []
    for name, changes in p["policies"].items():
        eq = equilibrium(with_changes(p, **changes))
        rows.append({"policy": name, "safety_a": eq["safety_a"], "safety_b": eq["safety_b"],
                     "disaster_prob": eq["disaster_prob"]})
    return pd.DataFrame(rows)


def plot_all(enmity, gap, policies, path):
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    for speed_gain, group in enmity.groupby("speed_gain"):
        axes[0].plot(group["enmity"], group["mean_safety"], marker="o",
                     label="speed gain from cutting safety = %s" % speed_gain)
    axes[0].set_xlabel("enmity (how much each side loses if the other wins)")
    axes[0].set_ylabel("equilibrium safety effort")
    axes[0].set_title("Rivalry erodes safety")
    axes[0].legend(fontsize=8)
    axes[1].plot(gap["capability_gap"], gap["leader_safety"], marker="o", label="leader")
    axes[1].plot(gap["capability_gap"], gap["follower_safety"], marker="s", label="follower")
    axes[1].set_xlabel("capability lead of the front runner")
    axes[1].set_ylabel("equilibrium safety effort")
    axes[1].set_title("A close race is the dangerous one")
    axes[1].legend(fontsize=8)
    axes[2].barh(policies["policy"], policies["disaster_prob"], color="grey")
    axes[2].invert_yaxis()
    axes[2].set_xlabel("probability of disaster at equilibrium")
    axes[2].set_title("Governance levers")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    p = load_params()
    os.makedirs(OUT, exist_ok=True)
    enmity = sweep_enmity(p)
    gap = sweep_gap(p)
    policies = compare_policies(p)
    enmity.to_csv(os.path.join(OUT, "enmity_sweep.csv"), index=False)
    gap.to_csv(os.path.join(OUT, "gap_sweep.csv"), index=False)
    policies.to_csv(os.path.join(OUT, "policy_comparison.csv"), index=False)
    plot_all(enmity, gap, policies, os.path.join(OUT, "race_results.png"))
    print(policies.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
