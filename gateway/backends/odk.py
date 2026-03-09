"""
ODK Central backend — delivers reassembled XForm submissions via the ODK Central REST API.
"""
import logging
import aiohttp

log = logging.getLogger("meshmed.backends.odk")


class ODKCentralBackend:
    def __init__(self, base_url: str, username: str, password: str):
        self._base_url = base_url.rstrip("/")
        self._auth = aiohttp.BasicAuth(username, password)

    async def deliver(self, payload: bytes) -> None:
        """POST an XForm submission to ODK Central."""
        url = f"{self._base_url}/v1/projects/1/submission"
        async with aiohttp.ClientSession(auth=self._auth) as session:
            async with session.post(
                url,
                data=payload,
                headers={"Content-Type": "application/xml"},
            ) as resp:
                resp.raise_for_status()
                log.debug("ODK Central accepted submission: HTTP %d", resp.status)
