from datetime import date, datetime, timedelta, timezone

from .analysis import STAGE_PROBABILITY
from .database import SalesRepository
from .models import Opportunity


def seed_demo(repository: SalesRepository) -> int:
    if repository.list():
        return 0
    now = datetime.now(timezone.utc).replace(microsecond=0)
    today = date.today()
    rows = (
        ("OPP-2048", "Northstar Logistics", "Elena Cruz", "elena@northstar.example", "Fleet analytics rollout", "negotiation", 85000, "Maya Chen", -1),
        ("OPP-2047", "Aperture Health", "Derek Wong", "derek@aperture.example", "Operations intelligence platform", "proposal", 62000, "Jon Bell", 1),
        ("OPP-2046", "Granite Foods", "Sofia Patel", "sofia@granite.example", "Warehouse optimization", "qualified", 38000, "Amir Khan", 4),
        ("OPP-2045", "Lumen Properties", "Nora Evans", "nora@lumen.example", "Energy portfolio dashboard", "lead", 24000, "Maya Chen", -3),
        ("OPP-2044", "Bluewave Retail", "Marcus Lee", "marcus@bluewave.example", "Inventory transformation", "won", 54000, "Jon Bell", -7),
        ("OPP-2043", "Vector Manufacturing", "Priya Nair", "priya@vector.example", "Predictive maintenance pilot", "proposal", 91000, "Amir Khan", 2),
        ("OPP-2042", "Cedar Advisory", "Leon Tan", "leon@cedar.example", "Client service automation", "lost", 18000, "Maya Chen", -12),
    )
    for index, (identifier, company, contact, email, title, stage, value, owner, follow_up) in enumerate(rows):
        repository.add(Opportunity(
            identifier, company, contact, email, title, stage, value,
            STAGE_PROBABILITY[stage], owner, today + timedelta(days=follow_up),
            now - timedelta(days=20 - index), now - timedelta(hours=index),
        ))
    return len(rows)
