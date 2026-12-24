#!/usr/bin/env python3
"""Validate the shared world campaign catalogue and cinematic contracts."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "docs/catalogs/world_campaign.json").read_text(encoding="utf-8"))
assert data["schema_version"] == 1
assert data["scope"] == "WORLD_SHARED"
assert data["progression_owner"] == "OVERWORLD_SAVED_DATA"
assert data["late_join_policy"] == "RECAP_CURRENT_STATE_NO_REPLAY"
chapters, events = data["chapters"], data["events"]
chapter_ids = [c["id"] for c in chapters]
event_ids = [e["id"] for e in events]
assert len(chapter_ids) == len(set(chapter_ids)), "duplicate chapter id"
assert len(event_ids) == len(set(event_ids)), "duplicate event id"
assert {"shibuya", "shinjuku"}.issubset(set(chapter_ids))
assert len(events) >= 10
for chapter in chapters:
    assert chapter["events"], f"empty chapter: {chapter['id']}"
    for event_id in chapter["events"]:
        assert event_id in event_ids, f"unknown event {event_id} in {chapter['id']}"
for event in events:
    assert event["chapter"] in chapter_ids
    assert event["duration_ticks"] >= 40
    assert event["trigger"].startswith(("WORLD_INITIALIZED", "WORLD_OBJECTIVE_COMPLETE:"))
    assert event["world_flag"] and event["voice_event"].startswith("jujutsucraft:")
    assert event["lines"] and event["recap"]
    assert event["lines"][0].get("ru") and event["lines"][0].get("en")
    assert event["recap"].get("ru") and event["recap"].get("en")
    assert event["cinematic"] and event["camera_target"]
policy = data["cinematic_policy"]
assert policy["broadcast"] == "ALL_ONLINE_PLAYERS"
assert policy["skip"] == "LOCAL_PLAYER_ONLY"
assert policy["camera_restore_required"] is True
assert policy["subtitle_fallback_required"] is True
print(f"PASS: {len(chapters)} shared chapters, {len(events)} world events, bilingual subtitles and recap, local skip, late-join policy.")
print("NOTE: catalogue validation only; runtime persistence, packet sync, camera and voice assets are not implemented by this validator.")
