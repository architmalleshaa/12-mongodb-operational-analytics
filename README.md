# MongoDB Operational Analytics

An independent portfolio project built with public or generated data to develop
hands-on skills. It is not employer work and contains no employer data.

**Status:** Planned. Scaffold and evidence gates created on 2026-10-08.
Nothing in this repository is resume-ready until evidence.json marks the
corresponding claim verified.

## Purpose

Build an access-pattern-driven MongoDB operational store for generated company, contact and engagement data, then reconcile an analytical export.

## Intended deliverables

- Docker-based MongoDB environment with generated data
- Document model and access-pattern rationale
- Schema validation, compound indexes and aggregation pipelines
- Idempotent load and reconciliation tests
- Explain-plan and latency comparison

## Evidence status

| Intended claim | Status | Completion requirements |
|---|---|---|
| NoSQL | planned | document model implemented, schema choices documented, relational comparison written |
| MongoDB | planned | containerized database runs, schema validation enforced, indexes and aggregation pipelines tested |
| query_optimization | planned | explain plans saved before and after indexing, latency measured on the same workload |
| data_quality | planned | idempotent upserts tested, analytical export reconciled to source counts |

Run make status to display the evidence state. Make evidence must remain closed
until implementation, tests, measurements and evidence paths are complete.

## Delivery method

The project uses a prioritized backlog, sprint goals, acceptance criteria,
decision records and retrospectives. These document Agile practices for this
independent project; they do not imply employment on a Scrum team.
