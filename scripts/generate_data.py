#!/usr/bin/env python3
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from mongo_analytics.generator import generate_documents

parser=argparse.ArgumentParser()
parser.add_argument("--companies",type=int,default=10000)
parser.add_argument("--engagements-per-company",type=int,default=4)
args=parser.parse_args()
companies,engagements=generate_documents(args.companies,args.engagements_per_company)
out=ROOT/"data";out.mkdir(exist_ok=True)
for name,rows in [("companies.jsonl",companies),("engagements.jsonl",engagements)]:
    with (out/name).open("w") as handle:
        for row in rows: handle.write(json.dumps(row,sort_keys=True)+"
")
print(json.dumps({"companies":len(companies),"engagements":len(engagements)},indent=2))
