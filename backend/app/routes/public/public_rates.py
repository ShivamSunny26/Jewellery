"""Public endpoints for current metal rates and historical trends."""
from collections import defaultdict
from datetime import timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.timeutils import ist_date, utcnow
from app.crud.rates import get_active_rate, list_rate_history_since
from app.schemas.schemas import CurrentRates, RateHistory, RateInfo, RatePoint

router = APIRouter(prefix="/rates", tags=["public-rates"])


def _to_rate_info(row) -> RateInfo:
    """Expose the stored amount with the unit that describes it accurately."""
    # Historical rows may still say "per gram" even though the shop entered
    # and displayed the amount as a 10-gram rate. Do not convert the amount.
    unit = row.unit or "per 10 grams"
    if unit.strip().lower() in {"per gram", "gram", "1 gram"}:
        unit = "per 10 grams"
    return RateInfo(
        rate_value=float(row.rate_value),
        unit=unit,
        purity_reference=row.purity_reference,
        updated_at=row.created_at,
    )


@router.get("/current", response_model=CurrentRates)
def get_current_rates(db: Session = Depends(get_db)):
    """Return the currently active gold and silver rates."""
    gold, silver = get_active_rate(db, "gold"), get_active_rate(db, "silver")
    return CurrentRates(
        gold=_to_rate_info(gold) if gold else None,
        silver=_to_rate_info(silver) if silver else None,
    )


@router.get("/history", response_model=RateHistory)
def get_rate_history(days: int = Query(30, ge=1, le=180), db: Session = Depends(get_db)):
    """Return the latest recorded rate for each metal on each day."""
    rows = list_rate_history_since(db, utcnow() - timedelta(days=days))
    latest_per_day = {}
    for row in rows:
        latest_per_day[(row.metal, ist_date(row.created_at))] = row
    buckets = defaultdict(list)
    for (metal, day), row in sorted(latest_per_day.items(), key=lambda item: item[0][1]):
        buckets[metal].append(RatePoint(date=day.isoformat(), rate_value=float(row.rate_value)))
    return RateHistory(gold=buckets["gold"], silver=buckets["silver"])
