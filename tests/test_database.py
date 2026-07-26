from datetime import date, datetime, timezone

from sales_monitor.database import SalesRepository
from sales_monitor.models import Opportunity


def test_repository_updates_stage(tmp_path):
    store = SalesRepository(tmp_path / "sales.db")
    store.initialize()
    now = datetime.now(timezone.utc)
    store.add(Opportunity("O-1", "Company", "Contact", "c@example.com", "Deal", "lead", 10000, 10, "Owner", date.today(), now, now))
    item = store.update_stage("O-1", "won", 100, now)
    assert item.stage == "won"
    assert item.probability == 100
