"""盤前快照最早於台北 08:00 產出；晚到或跨日喚醒不能提前占用今日交付。"""
from datetime import datetime

from .sources import TAIPEI

EARLY_REASON = '尚未到台北 08:00：不產生今日盤前快照'


def reporting_started(now):
    local = now.astimezone(TAIPEI)
    return local >= local.replace(hour=8, minute=0, second=0, microsecond=0)


def eligible_snapshot(entry, now):
    """舊的凌晨報告仍可閱讀，但不算今日已完成，必須在正式時段重新查詢。"""
    try:
        generated = datetime.fromisoformat(entry['generated_at'])
        return (generated.tzinfo is not None and generated <= now and
                generated.astimezone(TAIPEI).date() == now.astimezone(TAIPEI).date() and
                entry['date'] == now.astimezone(TAIPEI).date().isoformat() and
                reporting_started(generated))
    except (KeyError, ValueError, TypeError):
        return False
