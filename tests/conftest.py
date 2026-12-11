"""Wspólne ustawienia testów: testy nie łączą się z siecią, więc companion nie widzi adresu webhooka Discorda."""
import pytest


@pytest.fixture(autouse=True)
def no_discord_webhook(monkeypatch):
    from lektor.companion import discord
    monkeypatch.setattr(discord, 'webhook_url', lambda: None)
