"""Deterministic nested company and engagement fixtures."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
import random

INDUSTRIES = ("Technology", "Healthcare", "Financial Services", "Manufacturing", "Retail")
STATES = ("CA", "NY", "TX", "MA", "IL", "WA")
CHANNELS = ("email", "meeting", "webinar", "support")
OUTCOMES = ("positive", "neutral", "follow_up", "closed")


def generate_documents(company_count: int = 5000, engagements_per_company: int = 4, seed: int = 42):
    if company_count < 1 or engagements_per_company < 1:
        raise ValueError("counts must be positive")
    rng = random.Random(seed)
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    companies=[]
    engagements=[]
    for i in range(company_count):
        company_id=f"C{i:06d}"
        contact_count=1+(i % 3)
        contacts=[{
            "contact_id": f"{company_id}-P{j}",
            "name": f"Contact {i}-{j}",
            "title": ("Data Lead", "Engineering Manager", "Analyst")[j % 3],
            "email": f"contact{i}-{j}@example.invalid",
        } for j in range(contact_count)]
        industry=INDUSTRIES[i % len(INDUSTRIES)]
        state=STATES[(i * 7) % len(STATES)]
        employees=25 + ((i * 97) % 5000)
        companies.append({
            "_id": company_id,
            "name": f"Synthetic Company {i:06d}",
            "profile": {
                "industry": industry,
                "state": state,
                "employee_count": employees,
                "annual_revenue_usd": employees * (50000 + (i % 11) * 2500),
            },
            "contacts": contacts,
            "tags": sorted({industry.lower().replace(" ", "_"), "synthetic"}),
            "updated_at": (base + timedelta(minutes=i)).isoformat(),
        })
        for j in range(engagements_per_company):
            number=i*engagements_per_company+j
            engagements.append({
                "_id": f"E{number:08d}",
                "company_id": company_id,
                "occurred_at": (base + timedelta(minutes=number)).isoformat(),
                "channel": CHANNELS[(i+j) % len(CHANNELS)],
                "outcome": OUTCOMES[(i*3+j) % len(OUTCOMES)],
                "score": round(rng.random()*100, 3),
            })
    return companies, engagements
