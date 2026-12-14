# ruff: noqa
# fmt: off
# Kept as it ran: below this header, the file is byte for byte as last saved where it ran (2026-12-07 17:38 UTC).
# It wrote results/raw/billing/modal.json and hf-jobs.json of the dataset repo, which
# competition/results/platform_spend.py reads, run as `withenv.sh python export_billing.py <out dir> 2026-12-01 <day
# after>`. It needs the Modal CLI at ~/.local/bin/modal, logged in to the account, and an HF_TOKEN of the namespace it
# names.
"""Write the pack's two billing exports (scratch): Modal's billing report and the HF Jobs usage joined to job names,
each trimmed to the fields competition/results/platform_spend.py reads. Reads MODAL_* and HF_TOKEN from the environment
and prints only row counts and totals.

Usage: python export_billing.py <out dir> <modal start> <modal end>
"""

import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

HUB = "https://huggingface.co"
NAMESPACE = "rayasthaila"
MODAL_FIELDS = ("description", "interval_start", "resource", "cost")


def _hub_get(path: str):
    request = urllib.request.Request(HUB + path, headers={"Authorization": f"Bearer {os.environ['HF_TOKEN']}"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def modal_rows(start: str, end: str) -> list[dict]:
    command = [os.path.expanduser("~/.local/bin/modal"), "billing", "report", "--start", start, "--end", end,
               "--resolution", "h", "--show-resources", "--json"]
    rows = json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout)
    return [{field: row[field] for field in MODAL_FIELDS} for row in rows]


def hf_rows() -> list[dict]:
    usage = _hub_get("/api/settings/billing/usage/jobs")["usage"]
    names = {job["id"]: (job.get("labels") or {}).get("name", job["id"]) for job in _hub_get(f"/api/jobs/{NAMESPACE}")}
    return [
        {
            "name": names.get(detail["jobId"], detail["jobId"]),
            "flavor": detail["hardwareFlavor"],
            "minutes": detail["totalMinutes"],
            "cost_usd": detail["totalCostMicroUsd"] / 1e6,
            "started_at": detail["startedAt"],
            "completed_at": detail["completedAt"],
        }
        for detail in usage["jobDetails"]
    ]


def main() -> None:
    out, start, end = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    modal = modal_rows(start, end)
    hf = hf_rows()
    (out / "modal.json").write_text(json.dumps(modal, indent=1) + "\n")
    (out / "hf-jobs.json").write_text(json.dumps(hf, indent=1) + "\n")
    print(f"modal rows {len(modal)} total {sum(float(row['cost']) for row in modal):.2f}")
    print(f"hf jobs rows {len(hf)} total {sum(row['cost_usd'] for row in hf):.2f}")


if __name__ == "__main__":
    main()
