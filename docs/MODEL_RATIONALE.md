# Document Model and Access Patterns

## Grain

- `companies`: one document per company, with small, bounded contact records embedded.
- `engagements`: one document per company interaction so the event stream can grow independently.

## Access patterns

1. Filter companies by industry, state and employee count.
2. Resolve a company or contact during an operational workflow.
3. Summarize company and employee totals by industry.
4. Retrieve a company's recent engagement timeline.

## Why this is a document model

Company profile fields and contacts are read together, so embedding contacts avoids a join for the common profile lookup. Engagements are unbounded and updated independently, so they remain in a separate collection linked by `company_id`. JSON Schema validators enforce required fields and types.

## Relational comparison

A relational design would use company, contact and engagement tables with foreign keys and joins. That is preferable when cross-entity consistency and ad hoc multi-table analysis dominate. This project favors MongoDB for flexible nested profiles and operational lookups, then exports a reconciled industry summary for analytical use.
