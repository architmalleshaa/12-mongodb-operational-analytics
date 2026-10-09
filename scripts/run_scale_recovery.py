#!/usr/bin/env python3
"""Run a repeatable scale, index, backup, destructive-loss and restore test."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mongo_analytics.database import (
    COMPANY_VALIDATOR,
    ENGAGEMENT_VALIDATOR,
    benchmark_company_lookup,
    connect,
    create_indexes,
    upsert_documents,
)
from mongo_analytics.generator import generate_documents


def run(command: list[str]) -> None:
    subprocess.run(command, check=True, capture_output=True, text=True)


parser = argparse.ArgumentParser()
parser.add_argument("--companies", type=int, default=50_000)
parser.add_argument("--engagements-per-company", type=int, default=4)
parser.add_argument("--uri", default="mongodb://127.0.0.1:27017")
args = parser.parse_args()

RECOVERY_DB_NAME = "portfolio_generated_recovery_evidence"

companies, engagements = generate_documents(args.companies, args.engagements_per_company)
client = connect(args.uri)
# This test uses its own generated-data-only database so no pre-existing project
# or user database is touched by the destructive recovery drill.
client.drop_database(RECOVERY_DB_NAME)
db = client[RECOVERY_DB_NAME]
db.create_collection("companies", validator=COMPANY_VALIDATOR, validationLevel="strict")
db.create_collection("engagements", validator=ENGAGEMENT_VALIDATOR, validationLevel="strict")
upsert_documents(db.companies, companies)
upsert_documents(db.engagements, engagements)

counts_before = {
    "companies": db.companies.count_documents({}),
    "engagements": db.engagements.count_documents({}),
}
lookup_without_index = benchmark_company_lookup(db, repetitions=15)
create_indexes(db)
lookup_with_index = benchmark_company_lookup(db, repetitions=15)

with tempfile.TemporaryDirectory(prefix="mongo-recovery-") as tmp:
    archive = Path(tmp) / "portfolio.archive.gz"
    run(["mongodump", f"--uri={args.uri}", f"--db={RECOVERY_DB_NAME}", f"--archive={archive}", "--gzip"])
    archive_size = archive.stat().st_size
    client.drop_database(RECOVERY_DB_NAME)
    counts_after_drop = {
        "companies": client[RECOVERY_DB_NAME].companies.count_documents({}),
        "engagements": client[RECOVERY_DB_NAME].engagements.count_documents({}),
    }
    run(["mongorestore", f"--uri={args.uri}", f"--archive={archive}", "--gzip", "--drop"])

restored = client[RECOVERY_DB_NAME]
counts_after_restore = {
    "companies": restored.companies.count_documents({}),
    "engagements": restored.engagements.count_documents({}),
}
indexes_after_restore = {
    "companies": sorted(restored.companies.index_information()),
    "engagements": sorted(restored.engagements.index_information()),
}
recovery_verified = (
    counts_after_drop == {"companies": 0, "engagements": 0}
    and counts_after_restore == counts_before
    and "industry_state_employees" in indexes_after_restore["companies"]
    and "company_timeline" in indexes_after_restore["engagements"]
)
if not recovery_verified:
    raise RuntimeError("MongoDB recovery reconciliation failed")

receipt = {
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "mongodb_version": client.server_info()["version"],
    "scale": {
        "companies": args.companies,
        "engagements": len(engagements),
        "total_documents": args.companies + len(engagements),
    },
    "lookup_without_compound_index": lookup_without_index,
    "lookup_with_compound_index": lookup_with_index,
    "documents_examined_reduction_percent": round(
        100
        * (lookup_without_index["total_docs_examined"] - lookup_with_index["total_docs_examined"])
        / lookup_without_index["total_docs_examined"],
        2,
    ),
    "recovery": {
        "method": "mongodump archive + database drop + mongorestore",
        "isolated_generated_database": RECOVERY_DB_NAME,
        "compressed_archive_bytes": archive_size,
        "counts_before_loss": counts_before,
        "counts_after_drop": counts_after_drop,
        "counts_after_restore": counts_after_restore,
        "indexes_after_restore": indexes_after_restore,
        "verified": recovery_verified,
    },
}
evidence = ROOT / "evidence"
evidence.mkdir(exist_ok=True)
(evidence / "scale_recovery_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps(receipt, indent=2))
client.close()
