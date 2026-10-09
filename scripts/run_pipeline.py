#!/usr/bin/env python3
import csv,json,os,sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from mongo_analytics.generator import generate_documents
from mongo_analytics.database import connect,reset_database,upsert_documents,create_indexes,benchmark_company_lookup,industry_summary

uri=os.environ.get("MONGO_URI","mongodb://127.0.0.1:27017")
companies,engagements=generate_documents(10000,4)
client=connect(uri);db=reset_database(client)
upsert_documents(db.companies,companies);upsert_documents(db.engagements,engagements)
before_counts={"companies":db.companies.count_documents({}),"engagements":db.engagements.count_documents({})}
without_index=benchmark_company_lookup(db)
create_indexes(db)
with_index=benchmark_company_lookup(db)
upsert_documents(db.companies,companies);upsert_documents(db.engagements,engagements)
after_counts={"companies":db.companies.count_documents({}),"engagements":db.engagements.count_documents({})}
if before_counts != after_counts: raise RuntimeError("idempotent upsert reconciliation failed")
summary=industry_summary(db)
evidence=ROOT/"evidence";evidence.mkdir(exist_ok=True)
with (evidence/"industry_summary.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=["industry","company_count","employee_count","average_revenue_usd"])
    writer.writeheader()
    for row in summary: writer.writerow({"industry":row["_id"],**{k:row[k] for k in writer.fieldnames if k!="industry"}})
receipt={
    "generated_at_utc":datetime.now(timezone.utc).isoformat(),
    "mongodb_version":client.server_info()["version"],
    "counts_before_repeat_upsert":before_counts,
    "counts_after_repeat_upsert":after_counts,
    "idempotent_reconciliation":before_counts==after_counts,
    "lookup_without_compound_index":without_index,
    "lookup_with_compound_index":with_index,
    "index_reduced_documents_examined":with_index["total_docs_examined"] < without_index["total_docs_examined"],
    "industry_groups":len(summary),
}
(evidence/"run_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps(receipt,indent=2))
client.close()
