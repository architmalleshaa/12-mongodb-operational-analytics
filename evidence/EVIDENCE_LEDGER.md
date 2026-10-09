# Evidence Ledger: MongoDB Operational Analytics

Implementation and local-run evidence are recorded separately from hosted-platform verification.

| Claim | Implementation | Test or run evidence | Measured result | Status |
|---|---|---|---|---|
| NoSQL | `src/mongo_analytics/generator.py`, `database.py` | generator and integration tests | 10,000 nested company records and 40,000 event records | tested_local |
| MongoDB | schema validators, upserts, aggregation, compound indexes | `tests/test_integration.py`, `run_receipt.json` | MongoDB 8.0.32; 3 tests passed | tested_local |
| query_optimization | `benchmark_company_lookup` | saved before/after explain metrics | documents examined: 10,000 to 301 | tested_local |
| data_quality | deterministic IDs and replace-upserts | repeated load reconciliation | counts unchanged at 10,000 and 40,000 | tested_local |
| scale_and_recovery | isolated generated-data database, dump/drop/restore script | `scale_recovery_receipt.json` | 250,000 documents restored; indexes reconciled; documents examined reduced 96.99% | tested_local |

## Review log

- 2026-10-08: Project scaffold created.
- 2026-10-08: Local MongoDB 8.0.32 run completed; integration tests and measured receipt saved.
- 2026-10-09: Isolated 250,000-document benchmark and destructive dump/drop/restore recovery test completed successfully.
