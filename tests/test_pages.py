"""Smoke tests: every Streamlit page should load without raising."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

SRC = Path(__file__).parent.parent / "src"
PAGES = sorted(p.name for p in (SRC / "pages").glob("*.py") if p.name != "__init__.py")

NOTIFICATION = {
    "id": "alert-1",
    "notification_sent_at": "2026-01-05T14:00:00Z",
    "user_acknowledged": False,
    "channels_used": ["email"],
    "alert_content": {"ticker": "TEST", "search_name": "My search", "nct_id": "NCT00000001"},
}


def _load(path, **session_state):
    app = AppTest.from_file(str(path), default_timeout=30)
    for key, value in session_state.items():
        app.session_state[key] = value
    app.run()
    assert not app.exception, [e.value for e in app.exception]
    return app


@pytest.mark.parametrize("page", PAGES)
def test_page_loads(page):
    _load(SRC / "pages" / page)


def test_home_loads_without_data():
    with patch(
        "data.catalyst_aggregator.CatalystAggregator.fetch_all_catalysts",
        return_value=pd.DataFrame(),
    ):
        app = _load(SRC / "app.py")
    assert any("No catalyst data" in w.value for w in app.warning)


def test_alerts_page_shows_history_for_logged_in_user(monkeypatch):
    """The page used to crash on import because of a missing typing import."""
    monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
    monkeypatch.setenv("SUPABASE_ANON_KEY", "test-key")

    def table(name):
        query = MagicMock()
        for method in ("select", "eq", "gte", "order", "limit", "single"):
            getattr(query, method).return_value = query
        data = {"alert_notifications": [NOTIFICATION], "notification_preferences": {}}
        query.execute.return_value = MagicMock(data=data.get(name, []), count=0)
        return query

    client = MagicMock()
    client.table.side_effect = table
    client.rpc.return_value.execute.return_value.data = "pro"

    # saved_searches binds create_client at import; the page script re-imports it each run
    with (
        patch("supabase.create_client", return_value=client),
        patch("ui.saved_searches.create_client", return_value=client),
    ):
        app = _load(SRC / "pages" / "alerts.py", user_id="user-1")

    assert not app.error, [e.value for e in app.error]
    assert any("TEST - My search" in m.value for m in app.markdown)
