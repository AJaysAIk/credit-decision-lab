import numpy as np
from scipy.stats import fisher_exact


def default_association(target, delayed):
    """Exploratory association, not a causal effect or an approval rule."""
    y, d = np.asarray(target), np.asarray(delayed, bool)
    if len(y) != len(d) or not set(np.unique(y)) <= {0, 1}:
        raise ValueError("Binary targets and matching lengths required")
    if not d.any() or d.all():
        raise ValueError("Both comparison groups are required")
    table = np.array(
        [
            [np.sum(d & (y == 1)), np.sum(d & (y == 0))],
            [np.sum(~d & (y == 1)), np.sum(~d & (y == 0))],
        ]
    )
    test = fisher_exact(table)
    return {
        "delayed_default_and_nondefault": table[0].tolist(),
        "other_default_and_nondefault": table[1].tolist(),
        "delayed_default_rate": float(y[d].mean()),
        "other_default_rate": float(y[~d].mean()),
        "risk_difference": float(y[d].mean() - y[~d].mean()),
        "odds_ratio": float(test.statistic),
        "two_sided_fisher_p": float(test.pvalue),
        "hypothesis": "Next-month default is associated with current PAY_0 >= 2",
        "scope": "single exploratory historical holdout association; no causal interpretation",
    }
