import numpy as np
import pytest

from stepped_shaft_fatigue import (
    Steel,
    cycle_table,
    damage,
    fatigue_factor,
    fillet_kt,
    nominal_bending_stress,
    rainflow,
    turning_points,
)

STEEL = Steel(tensile_strength=700, strength_coefficient=1100, exponent=-0.09)


def test_rainflow_matches_the_astm_e1049_example():
    history = [-2, 1, -3, 5, -1, 3, -4, 4, -2]
    assert cycle_table(history) == {3: 0.5, 4: 1.5, 6: 0.5, 8: 1.0, 9: 0.5}


def test_rainflow_ignores_repeated_and_in_between_points():
    a = [0, 10, 0, 10, 0]
    b = [0, 5, 10, 10, 4, 0, 0, 10, 7, 0]
    assert cycle_table(a) == cycle_table(b)


def test_largest_range_is_always_counted():
    rng = np.random.default_rng(1)
    for _ in range(50):
        x = rng.normal(size=200)
        assert max(c[0] for c in rainflow(x)) == pytest.approx(np.ptp(x))
        assert sum(c[2] for c in rainflow(x)) == pytest.approx((turning_points(x).size - 1) / 2)


def test_kt_behaves_as_the_chart_does():
    values = [fillet_kt(60, 50, r) for r in (1, 2, 4, 8)]
    assert all(a > b for a, b in zip(values, values[1:]))
    assert all(v > 1 for v in values)
    # The two halves of the published fit meet at a step height of twice the radius.
    assert fillet_kt(60, 50, 2.5001) == pytest.approx(fillet_kt(60, 50, 2.4999), rel=0.01)


def test_kt_against_a_hand_calculation():
    # D = 60, d = 50, r = 5: h/r = 1 and 2h/D = 1/6.
    expected = 2.022 - 2.468 / 6 + 2.091 / 36 - 0.648 / 216
    assert fillet_kt(60, 50, 5) == pytest.approx(expected)


def test_notch_factor_lies_between_one_and_kt():
    assert 1 < fatigue_factor(1.8, 2, 700) < 1.8
    assert fatigue_factor(1.8, 1e6, 700) == pytest.approx(1.8, rel=1e-4)


def test_nominal_stress():
    assert nominal_bending_stress(1e6, 50) == pytest.approx(81.487, rel=1e-4)


def test_constant_amplitude_damage_equals_cycles_over_life():
    history = np.tile([200, -200], 500)
    cycles = sum(c[2] for c in rainflow(history))
    assert damage(history, STEEL) == pytest.approx(cycles / STEEL.life(200))


def test_life_follows_the_stress_life_line():
    n = STEEL.life(300)
    assert STEEL.strength_coefficient * (2 * n) ** STEEL.exponent == pytest.approx(300)
    assert STEEL.life(300, mean=100) < n
    assert STEEL.life(300, mean=-100) == n


def test_input_outside_the_fit_is_refused():
    with pytest.raises(ValueError):
        fillet_kt(50, 60, 2)
    with pytest.raises(ValueError):
        fillet_kt(100, 50, 0.5)
