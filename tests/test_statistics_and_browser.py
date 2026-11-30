import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np

from creditlab.analysis import psi
from creditlab.economics import break_even_pd, expected_npv
from creditlab.statistics import default_association


def test_break_even_pd_really_zeroes_expected_npv():
    threshold = break_even_pd(3000, 0.24)
    assert 0 < threshold < 1
    assert abs(expected_npv(3000, 0.24, threshold)) < 1e-7
    assert break_even_pd(3000, 0) is None
    assert break_even_pd(3000, 0.36) > threshold


def test_fisher_association_reports_effect_size_not_only_p_value():
    y = np.array([1] * 40 + [0] * 10 + [1] * 10 + [0] * 40)
    delayed = np.array([True] * 50 + [False] * 50)
    r = default_association(y, delayed)
    assert np.isclose(r["risk_difference"], 0.6)
    assert r["two_sided_fisher_p"] < 0.001
    assert np.isclose(r["odds_ratio"], 16)


def test_drift_score_is_zero_for_same_distribution_and_positive_for_shift():
    rng = np.random.default_rng(19)
    x = rng.normal(size=1000)
    assert abs(psi(x, x)) < 1e-12
    assert psi(x, x + 1) > 0.1


def test_browser_calculator_matches_python_on_edges_and_random_cases():
    node = os.environ.get("CREDITLAB_NODE") or shutil.which("node")
    assert node, "Node.js 20+ is required to verify the browser calculator; no silent skip"
    inputs = [
        dict(
            principal=3000,
            nominal_annual_rate=rate,
            annual_pd=pd,
            annual_discount=0.08,
            recovery_rate=0.2,
            acquisition_cost=60,
        )
        for rate in [0, 0.24, 0.6]
        for pd in [0, 0.1, 1]
    ]
    rng = np.random.default_rng(88)
    for _ in range(40):
        inputs.append(
            dict(
                principal=float(rng.uniform(100, 25000)),
                nominal_annual_rate=float(rng.uniform(0, 0.6)),
                annual_pd=float(rng.uniform(0, 1)),
                annual_discount=float(rng.uniform(0, 0.5)),
                recovery_rate=float(rng.uniform(0, 1)),
                acquisition_cost=float(rng.uniform(0, 1000)),
            )
        )
    module = Path(__file__).resolve().parents[1] / "src/creditlab/calculator.mjs"
    code = """import {readFileSync} from 'node:fs';
const {calculateScenario}=await import(process.argv[1]);
const inputs=JSON.parse(readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(inputs.map(calculateScenario)));"""
    output = subprocess.run(
        [node, "--input-type=module", "-e", code, module.as_uri()],
        input=json.dumps(inputs),
        text=True,
        capture_output=True,
        check=True,
    )
    from creditlab.economics import Assumptions

    for row, result in zip(inputs, json.loads(output.stdout), strict=True):
        a = Assumptions(
            annual_discount=row["annual_discount"],
            recovery_rate=row["recovery_rate"],
            acquisition_cost=row["acquisition_cost"],
        )
        expected = expected_npv(row["principal"], row["nominal_annual_rate"], row["annual_pd"], a)
        assert np.isclose(result["expected_npv"], expected, atol=1e-8, rtol=1e-10)
