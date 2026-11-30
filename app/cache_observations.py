"""Display-only observation metadata for desktop raw cache snapshots.

timestamp and dated_results preserve the verified helpers from
alerts-runtime.zip/app/cache_schema.py (SHA256
8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10).
The adapter records whether the time came from a course or its snapshot.
It does not merge snapshots, change validation, or expire availability.
"""
from datetime import datetime, timezone


def timestamp(value):
    try:
        stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return stamp.astimezone(timezone.utc) if stamp.tzinfo else None
    except (AttributeError, TypeError, ValueError):
        return None


def dated_results(payload):
    """Carry the actual observation time through partial cache merges."""
    return [dict(result, checked_at=(result.get('checked_at') or
            result.get('stale_since') or payload.get('generated_at')))
            for result in payload.get('results', [])]


def snapshot_results(payload):
    """Annotate copies for display without changing the saved snapshot."""
    return [dict(dated, _cache_observation_kind=(
                'check' if original.get('checked_at') or original.get('stale_since')
                else 'snapshot'))
            for original, dated in zip(payload.get('results', []), dated_results(payload))]


def observation_label(result, now=None):
    """Describe recorded time without treating publication or future time as fresh."""
    kind = result.get('_cache_observation_kind')
    if kind not in ('check', 'snapshot') or result.get('direct_booking'):
        return ''
    noun = 'Check' if kind == 'check' else 'Snapshot'
    try:
        stamp = timestamp(result.get('checked_at'))
    except OverflowError:
        # An extreme aware timestamp can overflow while converting to UTC.
        stamp = None
    current = now if now is not None else datetime.now(timezone.utc)
    if stamp is None:
        label = f'{noun} time unavailable'
    elif stamp > current:
        label = f'{noun} time is in the future'
    else:
        age = int((current - stamp).total_seconds())
        if age < 60:
            elapsed = 'less than a minute ago'
        else:
            value, unit = (age // 60, 'minute') if age < 3600 else (age // 3600, 'hour')
            elapsed = f"{value} {unit}{'s' if value != 1 else ''} ago"
        label = f"{'Last checked' if kind == 'check' else 'Snapshot updated'} {elapsed}"
    return ('Saved result - ' if result.get('stale') else '') + label
