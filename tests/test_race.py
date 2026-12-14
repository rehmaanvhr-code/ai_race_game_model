import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import race


def test_equal_effort_gives_even_odds():
    assert abs(race.win_prob(0.5, 0.5, 0.0, 2.0, 0.5) - 0.5) < 1e-9


def test_cutting_safety_raises_win_chance():
    assert race.win_prob(0.2, 0.8, 0.0, 2.0, 0.5) > 0.5


def test_no_enmity_means_full_safety():
    p = race.with_changes(race.load_params(), enmity=0.0)
    eq = race.equilibrium(p)
    assert eq["safety_a"] == 1.0 and eq["safety_b"] == 1.0


def test_enmity_lowers_safety():
    p = race.load_params()
    calm = race.equilibrium(race.with_changes(p, enmity=0.2))
    hostile = race.equilibrium(race.with_changes(p, enmity=1.0))
    assert hostile["disaster_prob"] >= calm["disaster_prob"]


def test_strong_verification_beats_weak():
    p = race.load_params()
    weak = race.equilibrium(race.with_changes(p, safety_floor=0.7, detection=0.2))
    strong = race.equilibrium(race.with_changes(p, safety_floor=0.7, detection=0.8))
    assert strong["disaster_prob"] <= weak["disaster_prob"]
