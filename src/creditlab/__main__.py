import argparse
import json
from pathlib import Path

from .analysis import run

parser = argparse.ArgumentParser(description="Run the public benchmark and separate synthetic case")
parser.add_argument("command", choices=["run"])
parser.add_argument("--root", type=Path, default=Path.cwd())
parser.add_argument("--output", type=Path, default=Path("reports"))
args = parser.parse_args()
result = run(args.root, args.output)
print(
    json.dumps(
        {
            "selected_public_model": result["public_credit_benchmark"]["selected"],
            "test_metrics": result["public_credit_benchmark"]["test_metrics"],
            "synthetic_policy": result["synthetic_lending_case"]["selected_policy"],
            "synthetic_gain": result["synthetic_lending_case"]["paired_gain_interval"],
        },
        indent=2,
    )
)
