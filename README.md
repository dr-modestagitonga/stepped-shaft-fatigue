# Stepped Shaft Fatigue

[![tests](https://github.com/dr-modestagitonga/stepped-shaft-fatigue/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-modestagitonga/stepped-shaft-fatigue/actions/workflows/tests.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-7b1931.svg)](LICENSE)

**Stress concentration, rainflow counting and cumulative damage for stepped shafts in variable-amplitude bending.**

Shafts usually crack at the shoulder where the diameter changes. This package follows the full chain from load history to life: stress at the fillet, notch sensitivity, rainflow counting, mean-stress correction and cumulative damage. It makes the value of a larger fillet radius easy to see.

![Result of the example](docs/figure.png)

## Install

```bash
git clone https://github.com/dr-modestagitonga/stepped-shaft-fatigue.git
cd stepped-shaft-fatigue
pip install -e ".[dev]"
```

Python 3.10 or later.

## Use

```python
from stepped_shaft_fatigue import Steel, damage, fatigue_factor, fillet_kt

steel = Steel(tensile_strength=700, strength_coefficient=1100, exponent=-0.09)
kf = fatigue_factor(fillet_kt(large=60, small=50, radius=3), radius=3, tensile_strength=700)
history = [0, 180, -120, 200, -200, 90, -60, 0]  # nominal bending stress, MPa
print(f"damage per repeat: {damage(history, steel, kf):.2e}")
```

Run `python examples/demo.py` to redraw the figure. It prints:

```text
fillet 1 mm: Kt 2.59, Kf 2.35, life 1.27e+03 repeats of the history
fillet 2 mm: Kt 2.09, Kf 2.00, life 7.62e+03 repeats of the history
fillet 4 mm: Kt 1.75, Kf 1.72, life 4.25e+04 repeats of the history
fillet 8 mm: Kt 1.52, Kf 1.51, life 1.81e+05 repeats of the history
```

## How it is checked

- Rainflow counts match the worked example in ASTM E1049.
- The stress concentration fit matches a hand calculation, and its two published halves meet.
- Constant-amplitude damage equals cycles divided by life.
- The largest load range is always counted, over 50 random histories.

Run the checks with `pytest`.

## Limits

- It estimates crack initiation, not crack growth or final fracture.
- Palmgren-Miner damage ignores load order, which can matter in variable-amplitude loading.
- Material values in the examples are illustrative. Use tested data for design work.
- Bending only. Torsion and combined loading are not included.

## Background

This project relates to shaft fatigue, the subject of my PhD at the University of Pretoria. It is new code written in 2026 with simulated examples. It does not contain thesis code, plant records or research data.

## References

- ASTM E1049, *Standard Practices for Cycle Counting in Fatigue Analysis*.
- Pilkey, W. D. and Pilkey, D. F. *Peterson's Stress Concentration Factors*. Wiley.

## Author

**Dr. Modesta Gitonga**, Senior Lecturer in Mechanical Engineering, JKUAT, Kenya
[ORCID](https://orcid.org/0009-0000-1687-0674) · [GitHub](https://github.com/dr-modestagitonga) · [LinkedIn](https://www.linkedin.com/in/dr-modesta-nkatha-b49b52457/)

Code, tests and documentation were prepared with help from Claude, an AI assistant by Anthropic. The author is responsible for the work.

To cite it, use the "Cite this repository" button on GitHub or [CITATION.cff](CITATION.cff). Released under the [MIT Licence](LICENSE).


## Related paper

M. Gitonga, "Fatigue life of stepped shafts with circular, elliptical and superelliptical shoulder fillets under variable-amplitude bending: a finite-element and critical-distance study," preprint, December 2026. DOI: [10.6084/m9.figshare.35466838](https://doi.org/10.6084/m9.figshare.35466838). [Read the PDF](paper/Gitonga_2026_Stepped_Shaft_Fatigue.pdf).

The preprint has not been peer reviewed. It is shared under CC BY 4.0; the code in this repository keeps its own licence. The paper's own simulation and analysis scripts are not in this repository.

