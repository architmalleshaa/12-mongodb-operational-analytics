"""MongoDB schema, idempotent loading, indexing and analytical export."""
from __future__ import annotations
from statistics import median
from time import perf_counter
from pymongo import ASCENDING, DESCENDING, MongoClient, ReplaceOne

DB_NAME = "portfolio_mongo_analytics"
COMPANY_VALIDATOR = {"$jsonSchema": {
    "bsonType": "object",
    "required": ["_id", "name", "profile", "contacts", "updated_at"],
    "properties": {
        "_id": {"bsonType": "string"},
        "name": {"bsonType": "string"},
        "profile": {"bsonType": "object", "required": ["industry", "state", "employee_count"]},
        "contacts": {"bsonType": "array"},
    },
}}
ENGAGEMENT_VALIDATOR = {"$jsonSchema": {
    "bsonType": "object",
    "required": ["_id", "company_id", "occurred_at", "channel", "outcome", "score"],
    "properties": {"_id": {"bsonType": "string"}, "company_id": {"bsonType": "string"}},
}}


def connect(uri: str):
    client=MongoClient(uri, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    return client


def reset_database(client):
    client.drop_database(DB_NAME)
    db=client[DB_NAME]
    db.create_collection("companies", validator=COMPANY_VALIDATOR, validationLevel="strict")
    db.create_collection("engagements", validator=ENGAGEMENT_VALIDATOR, validationLevel="strict")
    return db


def upsert_documents(collection, documents, batch_size: int = 1000):
    for start in range(0, len(documents), batch_size):
        batch=documents[start:start+batch_size]
        collection.bulk_write([ReplaceOne({"_id": d["_id"]}, d, upsert=True) for d in batch], ordered=False)


def create_indexes(db):
    db.companies.create_index([
        ("profile.industry", ASCENDING), ("profile.state", ASCENDING),
        ("profile.employee_count", DESCENDING),
    ], name="industry_state_employees")
    db.companies.create_index([("contacts.email", ASCENDING)], name="contact_email")
    db.engagements.create_index([("company_id", ASCENDING), ("occurred_at", DESCENDING)], name="company_timeline")


def benchmark_company_lookup(db, repetitions: int = 9):
    query={"profile.industry": "Technology", "profile.state": "CA", "profile.employee_count": {"$gte": 500}}
    durations=[]
    matched=0
    for _ in range(repetitions):
        started=perf_counter()
        matched=len(list(db.companies.find(query, {"_id": 1}).limit(500)))
        durations.append((perf_counter()-started)*1000)
    explanation=db.command("explain", {"find": "companies", "filter": query}, verbosity="executionStats")
    stats=explanation["executionStats"]
    return {
        "matched": matched,
        "median_ms": round(median(durations), 4),
        "total_docs_examined": stats["totalDocsExamined"],
        "total_keys_examined": stats["totalKeysExamined"],
        "winning_stage": stats["executionStages"]["stage"],
    }


def industry_summary(db):
    pipeline=[
        {"$group": {"_id": "$profile.industry", "company_count": {"$sum": 1},
                    "employee_count": {"$sum": "$profile.employee_count"},
                    "average_revenue_usd": {"$avg": "$profile.annual_revenue_usd"}}},
        {"$sort": {"company_count": -1, "_id": 1}},
    ]
    return list(db.companies.aggregate(pipeline))
