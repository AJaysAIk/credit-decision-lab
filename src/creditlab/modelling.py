import numpy as np
import pandas as pd
from scipy.special import expit, logit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler


def signed_log(x):
    return np.sign(x) * np.log1p(np.abs(x))


def metrics(y, p):
    p = np.clip(np.asarray(p), 1e-8, 1 - 1e-8)
    return {
        "roc_auc": float(roc_auc_score(y, p)),
        "average_precision": float(average_precision_score(y, p)),
        "brier": float(brier_score_loss(y, p)),
        "log_loss": float(log_loss(y, p)),
        "observed_rate": float(np.mean(y)),
        "predicted_rate": float(np.mean(p)),
    }


class SigmoidCalibration:
    """Fit only on a separate calibration partition, never validation/test labels."""

    def fit(self, raw, y):
        x = logit(np.clip(np.asarray(raw), 1e-6, 1 - 1e-6)).reshape(-1, 1)
        self.model = LogisticRegression(C=1e6, max_iter=500, random_state=41).fit(x, y)
        return self

    def predict(self, raw):
        x = logit(np.clip(np.asarray(raw), 1e-6, 1 - 1e-6)).reshape(-1, 1)
        return self.model.predict_proba(x)[:, 1]


def evaluate_candidates(x, y, split):
    candidates = {
        "logistic": make_pipeline(
            SimpleImputer(strategy="median"),
            FunctionTransformer(signed_log),
            StandardScaler(),
            LogisticRegression(C=1, max_iter=1500, random_state=42),
        ),
        "hist_gradient_boosting": HistGradientBoostingClassifier(
            max_iter=120,
            max_leaf_nodes=15,
            learning_rate=0.07,
            l2_regularization=5,
            early_stopping=False,
            random_state=42,
        ),
    }
    prior = float(np.mean(y[split["train"]]))
    predictions = {"prior": {s: np.full(len(ix), prior) for s, ix in split.items()}}
    for name, model in candidates.items():
        model.fit(x.iloc[split["train"]], y[split["train"]])
        raw = {s: model.predict_proba(x.iloc[ix])[:, 1] for s, ix in split.items()}
        predictions[name] = raw
        calibrated = SigmoidCalibration().fit(raw["calibration"], y[split["calibration"]])
        predictions[name + "_sigmoid"] = {s: calibrated.predict(v) for s, v in raw.items()}
    validation = {
        name: metrics(y[split["validation"]], p["validation"]) for name, p in predictions.items()
    }
    # The locked test set is evaluated only after this selection.
    selected = min(validation, key=lambda n: (validation[n]["log_loss"], n))
    test = {name: metrics(y[split["test"]], p["test"]) for name, p in predictions.items()}
    return selected, predictions, validation, test


def calibration_table(y, p):
    frame = pd.DataFrame({"target": y, "prediction": p})
    frame["band"] = pd.cut(frame.prediction, bins=np.linspace(0, 1, 11), include_lowest=True)
    result = (
        frame.groupby("band", observed=True)
        .agg(
            count=("target", "size"), observed=("target", "mean"), predicted=("prediction", "mean")
        )
        .reset_index()
        .assign(band=lambda d: d.band.astype(str))
    )
    n, observed = result["count"], result["observed"]
    z = 1.959963984540054
    denominator = 1 + z * z / n
    centre = (observed + z * z / (2 * n)) / denominator
    half = z * np.sqrt(observed * (1 - observed) / n + z * z / (4 * n * n)) / denominator
    result["observed_wilson_low"] = np.maximum(0, centre - half)
    result["observed_wilson_high"] = np.minimum(1, centre + half)
    return result


def paired_interval(y, p, reference, draws=400, seed=79):
    """Row-paired Brier improvement, conditional on this trained model and split."""
    y, p, reference = map(np.asarray, (y, p, reference))
    delta = (reference - y) ** 2 - (p - y) ** 2
    rng = np.random.default_rng(seed)
    estimates = [float(np.mean(delta[rng.integers(0, len(y), len(y))])) for _ in range(draws)]
    return {
        "mean_brier_improvement": float(delta.mean()),
        "percentile_95_interval": np.quantile(estimates, [0.025, 0.975]).tolist(),
        "draws": draws,
        "unit": "held-out row; excludes training/split uncertainty",
    }


def odds_stress(p, odds_multiplier):
    return expit(logit(np.clip(p, 1e-8, 1 - 1e-8)) + np.log(odds_multiplier))
