# MongoDB Operational Analytics

An independent portfolio project built with public or generated data to develop
hands-on skills. It is not employer work and contains no employer data.

**Status:** Implemented and tested locally on 2026-10-08 against MongoDB 8.0.32.
The evidence file distinguishes implemented code, local tests and live-platform verification.

## Purpose

Build an access-pattern-driven MongoDB operational store for generated company, contact and engagement data, then reconcile an analytical export.

## Delivered

- Reproducible local MongoDB environment with generated data
- Document model and access-pattern rationale
- Schema validation, compound indexes and aggregation pipelines
- Idempotent load and reconciliation tests
- Explain-plan and latency comparison

## Evidence status

| Claim | Evidence level | Evidence |
|---|---|---|
| NoSQL | tested_local | nested company/contact documents plus separate engagement events and aggregation output |
| MongoDB | tested_local | MongoDB 8.0.32, JSON Schema validation, compound indexes and integration tests |
| query_optimization | tested_local | explain plans reduced documents examined from 10,000 to 301 for the fixed lookup |
| data_quality | tested_local | repeat upsert preserved 10,000 company and 40,000 engagement records |

Run `make test`, `make run`, or `make evidence`. Measured results are in `evidence/run_receipt.json`; the implementation does not require a hosted MongoDB account.

## Delivery method

The project uses a prioritized backlog, sprint goals, acceptance criteria,
decision records and retrospectives. These document Agile practices for this
independent project; they do not imply employment on a Scrum team.
