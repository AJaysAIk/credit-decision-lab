import html
import json
from importlib.resources import files
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def figures(out, summary):
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    public = summary["public_credit_benchmark"]
    fig, ax = plt.subplots(figsize=(7, 4))
    table = pd.read_csv(out / "calibration.csv")
    ax.plot([0, 1], [0, 1], "--", color="#8a99aa", label="Perfect calibration")
    ax.errorbar(
        table.predicted,
        table.observed,
        yerr=[
            table.observed - table.observed_wilson_low,
            table.observed_wilson_high - table.observed,
        ],
        fmt="o-",
        color="#007f86",
        capsize=3,
        label=public["selected"],
    )
    ax.set(
        xlabel="Mean predicted next-month probability",
        ylabel="Observed default fraction",
        title="Public holdout calibration | historical Taiwan cohort",
        xlim=(0, 1),
        ylim=(0, 1),
    )
    ax.legend(loc="upper left", fontsize=8)
    ax.text(
        0.02,
        0.02,
        "Bars: 95% Wilson intervals within each fixed prediction bin",
        transform=ax.transAxes,
        fontsize=7,
        color="#51657a",
    )
    fig.tight_layout()
    for ext in ["png", "svg"]:
        fig.savefig(out / ("calibration." + ext), dpi=170)
    plt.close(fig)
    synthetic = summary["synthetic_lending_case"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    names = ["Fixed reference", "Validation-selected"]
    axes[0].bar(
        names,
        [synthetic[k]["npv_per_applicant"] for k in ["baseline_test", "selected_test"]],
        color=["#9aaabb", "#007f86"],
    )
    axes[0].axhline(0, color="#354458", linewidth=0.7)
    axes[0].set(ylabel="Illustrative £ NPV per applicant", title="Synthetic held-out case")
    stress = synthetic["stress"]
    axes[1].barh(
        [s["scenario"].replace("_", " ") for s in stress],
        [s["frozen_original_book_npv"] / 1000 for s in stress],
        color="#2b5275",
    )
    axes[1].axvline(0, color="#354458", linewidth=0.7)
    axes[1].set(
        xlabel="Illustrative £000 NPV, same original bookings",
        title="Frozen-book stress assumptions",
    )
    fig.suptitle("Simulation results — not measured UK lending profit", fontsize=12, weight="bold")
    fig.tight_layout()
    for ext in ["png", "svg"]:
        fig.savefig(out / ("lending_scenarios." + ext), dpi=170)
    plt.close(fig)
    sensitivity = pd.read_csv(out / "sensitivity.csv").pivot(
        index="hazard_multiplier", columns="annual_discount", values="npv_per_applicant"
    )
    fig, ax = plt.subplots(figsize=(6, 4))
    im = ax.imshow(sensitivity.values, cmap="RdYlGn", aspect="auto")
    ax.set_xticks(range(len(sensitivity.columns)), [f"{x:.0%}" for x in sensitivity.columns])
    ax.set_yticks(range(len(sensitivity.index)), [str(x) for x in sensitivity.index])
    ax.set(
        xlabel="Effective annual discount assumption",
        ylabel="Default-hazard multiplier",
        title="Synthetic re-underwriting sensitivity | £ NPV per applicant",
    )
    for (y, x), value in np.ndenumerate(sensitivity.values):
        ax.text(x, y, f"{value:.0f}", ha="center", va="center", color="#132334")
    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    for ext in ["png", "svg"]:
        fig.savefig(out / ("sensitivity." + ext), dpi=170)
    plt.close(fig)


def decision_text(summary):
    p, s = summary["public_credit_benchmark"], summary["synthetic_lending_case"]
    metric = p["test_metrics"][p["selected"]]
    gain = s["paired_gain_interval"]
    stress = next(v for v in s["stress"] if v["scenario"] == "recession_assumption")
    boundary = (
        "The selected rate is on the tested grid boundary; this is not an identified "
        "real-world optimal price."
        if s["boundary_solution"]
        else "The selected rate is optimal only within the tested assumptions/grid."
    )
    return [
        f"Public benchmark: {p['selected']} was chosen by validation log loss. On untouched test "
        f"rows, ROC-AUC was {metric['roc_auc']:.3f} and Brier score {metric['brier']:.4f}. "
        "These are next-month payment-default results for historical Taiwan accounts, not "
        "UK applicant or annual-default forecasts.",
        f"Synthetic lending case: the validation-selected policy used a "
        f"{s['selected_policy']['nominal_annual_rate']:.0%} nominal annual rate, "
        f"a £{s['selected_policy']['principal_cap']:,.0f} cap and "
        f"{s['selected_policy']['pd_cutoff']:.0%} annual-PD cutoff. Held-out simulated NPV "
        f"improved by £{gain['mean_delta_per_applicant']:.2f} per applicant versus the fixed "
        f"reference; paired-bootstrap 95% interval "
        f"[£{gain['percentile_95_interval'][0]:.2f}, £{gain['percentile_95_interval'][1]:.2f}]. "
        f"Booked default was {s['selected_test']['default_rate_booked']:.2%} versus "
        f"{s['baseline_test']['default_rate_booked']:.2%} for the reference: higher assumed "
        "margin, not a lower default rate, drives the value. This is simulation evidence, "
        "not realised company revenue.",
        f"Stress: holding original bookings fixed, the assumed recession scenario produced "
        f"£{stress['frozen_original_book_npv']:,.0f} NPV, versus "
        f"£{s['selected_test']['realised_npv']:,.0f} in the base simulation. "
        "Do not hide this exposure by showing only a policy that declines more new business.",
        boundary + " Take-up elasticity, recoveries, costs and constant hazard are assumptions. "
        "Changing price/limits has no measured causal response in the public dataset.",
        "Recommendation: use this as an analytical pilot, not a production lending policy. "
        "Before customer decisions, obtain representative, permissioned and time-stamped UK "
        "data; validate PD over the right horizon, affordability, demand, recoveries, fairness "
        "and legal requirements; then review a controlled experiment with the appropriate team.",
    ]


def pdf_memo(out, summary):
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer

    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#173850")
    styles["BodyText"].fontSize = 9
    styles["BodyText"].leading = 12
    content = [
        Paragraph("Credit Decision Lab", styles["Title"]),
        Paragraph(
            "Decision memo | 30 November 2026 | Public benchmark + synthetic case",
            styles["Heading3"],
        ),
    ]
    for title, paragraph in zip(
        ["Evidence", "Lending case", "Downside", "Assumptions", "Next step"],
        decision_text(summary),
        strict=True,
    ):
        content += [
            Paragraph(title, styles["Heading3"]),
            Paragraph(html.escape(paragraph), styles["BodyText"]),
            Spacer(1, 2 * mm),
        ]
    content += [
        Image(str(out / "lending_scenarios.png"), width=168 * mm, height=67.2 * mm),
        Paragraph(
            "Prepared portfolio research. No Zable affiliation or client deployment. "
            "Source: UCI Default of Credit Card Clients (Yeh & Lien), CC BY 4.0. "
            "Full assumptions and evidence are in the repository.",
            styles["BodyText"],
        ),
    ]
    SimpleDocTemplate(
        str(out / "Decision_Memo.pdf"),
        pagesize=(210 * mm, 297 * mm),
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    ).build(content)


def render(out: Path, summary):
    figures(out, summary)
    paragraphs = decision_text(summary)
    (out / "DECISION_MEMO.md").write_text(
        "# Credit Decision Lab decision memo\n\n" + "\n\n".join(paragraphs) + "\n"
    )
    public, synthetic = summary["public_credit_benchmark"], summary["synthetic_lending_case"]
    score = public["test_metrics"][public["selected"]]
    from .web_template import TEMPLATE

    document = (
        TEMPLATE.replace("__AUC__", f"{score['roc_auc']:.3f}")
        .replace("__BRIER__", f"{score['brier']:.4f}")
        .replace(
            "__GAIN__", f"£{synthetic['paired_gain_interval']['mean_delta_per_applicant']:.2f}"
        )
    )
    document = document.replace(
        "__MEMO__", "".join("<p>" + html.escape(p) + "</p>" for p in paragraphs)
    )
    for name in ["calibration", "lending_scenarios", "sensitivity"]:
        svg = (out / (name + ".svg")).read_text()
        svg = svg[svg.index("<svg") :]
        document = document.replace("__" + name.upper() + "__", svg)
    document = document.replace("__POLICY__", html.escape(json.dumps(synthetic["selected_policy"])))
    document = document.replace(
        "__CALCULATOR_JS__", files("creditlab").joinpath("calculator.mjs").read_text()
    )
    (out / "report.html").write_text(document)
    pdf_memo(out, summary)
