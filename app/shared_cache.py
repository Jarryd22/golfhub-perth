"""Shared and local cache support for the Golf Hub desktop app.

The GitHub cache is deliberately read-only from the app. A scheduled workflow
refreshes public JSON snapshots; the desktop app downloads the snapshot for the
selected date/round and keeps a local copy for offline startup.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.golfhub_core import APP_ROOT
from app.cache_observations import dated_results, timestamp


CACHE_SCHEMA = 1
CONFIG_PATH = APP_ROOT / "data" / "cache_config.json"
LOCAL_CACHE_DIR = Path(os.environ.get("LOCALAPPDATA", APP_ROOT / "data")) / "GolfHub" / "cache"


def _cache_base_url() -> str | None:
    env_url = os.environ.get("GOLFHUB_CACHE_URL", "").strip()
    if env_url:
        return env_url.rstrip("/")
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        url = str(config.get("cache_base_url") or "").strip().rstrip("/")
        if url and "YOUR_GITHUB_USERNAME" not in url:
            return url
    except (OSError, ValueError, TypeError):
        pass
    return None


def snapshot_name(date_str: str, hole_type: str) -> str:
    return f"{date_str}/{hole_type}.json"


def local_snapshot_path(date_str: str, hole_type: str) -> Path:
    return LOCAL_CACHE_DIR / snapshot_name(date_str, hole_type)


def serialise_result(result: dict[str, Any]) -> dict[str, Any]:
    """Remove runtime-only values (notably the Site dataclass)."""
    clean = {key: value for key, value in result.items() if key != "site"}
    return json.loads(json.dumps(clean, ensure_ascii=False, default=str))


def make_snapshot(date_str: str, hole_type: str, results: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schema": CACHE_SCHEMA,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "date": date_str,
        "holes": hole_type,
        "results": [serialise_result(result) for result in results],
    }


def validate_snapshot(payload: Any, date_str: str, hole_type: str) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("Cache response is not an object")
    if payload.get("schema") != CACHE_SCHEMA:
        raise ValueError("Unsupported cache schema")
    if payload.get("date") != date_str or str(payload.get("holes")) != str(hole_type):
        raise ValueError("Cache response does not match the requested search")
    if not isinstance(payload.get("results"), list):
        raise ValueError("Cache response has no results list")
    for result in payload["results"]:
        if not isinstance(result, dict) or not isinstance(result.get("site_name"), str):
            raise ValueError("Cache response contains an invalid course result")
        rows = result.get("decorated_rows")
        if rows is not None and (
            not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows)
        ):
            raise ValueError("Cache response contains invalid tee-time rows")
    return payload


def save_local_snapshot(payload: dict[str, Any]) -> Path:
    path = local_snapshot_path(str(payload["date"]), str(payload["holes"]))
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(".tmp")
    temp_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    temp_path.replace(path)
    return path


def load_local_snapshot(date_str: str, hole_type: str) -> dict[str, Any] | None:
    path = local_snapshot_path(date_str, hole_type)
    try:
        return validate_snapshot(json.loads(path.read_text(encoding="utf-8")), date_str, hole_type)
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return None


# merge_snapshots preserves the verified runtime helper from
# alerts-runtime.zip/app/cache_schema.py (SHA256
# 8daa2ec70e1187936a14f2712c1eb72cad28d0562c10ebca978d1cddbc56ae10).
def merge_snapshots(previous, incoming):
    """Merge per course; a failed/newly published cache must not erase good data."""
    if not previous or (previous.get('date'), str(previous.get('holes'))) != (
            incoming.get('date'), str(incoming.get('holes'))):
        return dict(incoming, results=dated_results(incoming))
    merged = {r['site_name']: r for r in dated_results(previous)}
    for fresh in dated_results(incoming):
        name = fresh['site_name']
        prior = merged.get(name)
        if prior:
            old_time = timestamp(prior.get('checked_at'))
            new_time = timestamp(fresh.get('checked_at'))
            if fresh.get('error') and not prior.get('error'):
                fresh = dict(prior, stale=True, stale_reason=str(fresh['error']),
                             last_refresh_attempt_at=incoming.get('generated_at'))
            elif old_time and (not new_time or old_time > new_time):
                continue
        merged[name] = fresh
    return dict(incoming, results=list(merged.values()))


def _previous_for_live_snapshot(previous, incoming, now):
    """Allow completed exact responses to replace history ahead of our clock."""
    fresh_by_name = {result["site_name"]: result for result in dated_results(incoming)}
    kept = []
    for original, prior in zip(previous["results"], dated_results(previous)):
        fresh = fresh_by_name.get(prior["site_name"])
        if (fresh and isinstance(fresh.get("decorated_rows"), list)
                and not any(fresh.get(key) for key in ("error", "stale", "direct_booking", "not_configured"))
                and "calendar_availability" not in fresh):
            prior_time = timestamp(prior.get("checked_at"))
            fresh_time = timestamp(fresh.get("checked_at"))
            if prior_time and fresh_time and fresh_time <= now < prior_time:
                continue
        kept.append(original)
    return dict(previous, results=kept)


def make_live_snapshot(date_str: str, hole_type: str, results: list[dict[str, Any]]) -> dict[str, Any]:
    """Preserve other observations when saving a completed desktop live subset."""
    incoming = validate_snapshot(make_snapshot(date_str, hole_type, results), date_str, hole_type)
    previous = load_local_snapshot(date_str, hole_type)
    if previous is None:
        return incoming
    # Compare with the full clock, not the second-rounded publication time.
    previous = _previous_for_live_snapshot(previous, incoming, datetime.now(timezone.utc))
    merged = merge_snapshots(previous, incoming)
    # The merge materializes known course times before this local save. Keep an
    # unknown overall age while any carried course has no time, so it cannot
    # inherit this write's time on reload and fresh results still remain durable.
    if any(not result.get("checked_at") for result in merged["results"]):
        merged["generated_at"] = None
    return validate_snapshot(merged, date_str, hole_type)


def fetch_shared_snapshot(date_str: str, hole_type: str, timeout: int = 5) -> dict[str, Any] | None:
    base_url = _cache_base_url()
    if not base_url:
        return None
    url = f"{base_url}/{snapshot_name(date_str, hole_type)}"
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "GolfHub-Desktop/3", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
        payload = validate_snapshot(payload, date_str, hole_type)
        try:
            save_local_snapshot(payload)
        except OSError:
            # Validated shared data remains usable even if its local copy cannot be saved.
            pass
        return payload
    except (OSError, ValueError, TypeError, json.JSONDecodeError, urllib.error.URLError):
        return None


def cache_age_label(generated_at: str | None) -> str:
    if not isinstance(generated_at, str) or not generated_at:
        return "saved earlier"
    try:
        stamp = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
        age = max(0, int((datetime.now(timezone.utc) - stamp.astimezone(timezone.utc)).total_seconds()))
    except (ValueError, TypeError):
        return "saved earlier"
    if age < 60:
        return "less than a minute ago"
    if age < 3600:
        minutes = age // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    hours = age // 3600
    return f"{hours} hour{'s' if hours != 1 else ''} ago"
