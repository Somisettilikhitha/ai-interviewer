import pytest

from app.integrations.avatar_provider import AvatarProviderUnavailable, managed_agent_embed_url


def test_managed_agent_embed_url_encodes_agent_id():
    assert managed_agent_embed_url("agent/example") == "https://bey.chat/agent%2Fexample"


def test_managed_agent_embed_url_rejects_blank_id():
    with pytest.raises(AvatarProviderUnavailable):
        managed_agent_embed_url("  ")
