from urllib.parse import quote

from app.core.config import settings


class AvatarProviderUnavailable(RuntimeError):
    pass


def managed_agent_embed_url(agent_id: str) -> str:
    agent_id = agent_id.strip()
    if not agent_id:
        raise AvatarProviderUnavailable(
            "Set BEYOND_PRESENCE_AGENT_ID to your Managed Agent ID."
        )
    return f"https://bey.chat/{quote(agent_id, safe='')}"


class AvatarProvider:
    def get_status(self) -> dict:
        configured = bool(settings.beyond_presence_agent_id)
        return {
            "configured": configured,
            "available": configured,
            "message": (
                "The Beyond Presence Managed Agent is configured."
                if configured
                else "Set BEYOND_PRESENCE_AGENT_ID to configure the Managed Agent."
            ),
        }
