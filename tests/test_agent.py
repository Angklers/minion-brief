"""Tool unit tests — no model, no provider needed."""

from __future__ import annotations

import json

from minion_brief.agent import count_entries, read_notes, write_brief


def test_read_notes_returns_seed_data():
    text = read_notes("data/notes.md")
    assert "Cortensor Hackathon #5" in text
    assert "2026-11-29" in text


def test_count_entries_matches_seed_data():
    counts = json.loads(count_entries("data/notes.md"))
    assert counts["total"] == 9
    assert counts["days"]["2026-11-24"] == 2
    assert counts["days"]["2026-11-27"] == 1
    assert counts["days"]["2026-11-29"] == 1
    assert len(counts["days"]) == 6


def test_write_brief_roundtrip(tmp_path, monkeypatch):
    import minion_brief.agent as agent_mod

    monkeypatch.setattr(agent_mod, "PROJECT_ROOT", tmp_path)
    result = write_brief("# Brief\n- one", "out/brief.md")
    assert "wrote out/brief.md" in result
    assert (tmp_path / "out" / "brief.md").read_text() == "# Brief\n- one"


def test_write_brief_refuses_escape(tmp_path, monkeypatch):
    import minion_brief.agent as agent_mod

    monkeypatch.setattr(agent_mod, "PROJECT_ROOT", tmp_path)
    try:
        write_brief("x", "../escape.md")
    except ValueError as exc:
        assert "outside project root" in str(exc)
    else:
        raise AssertionError("expected ValueError for path escape")
