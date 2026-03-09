"""
Fragment reassembly engine.
Collects 233-byte LoRa fragments and reconstructs complete health record payloads.
"""
import binascii
import logging
import time
import zlib
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Callable

import msgpack

log = logging.getLogger("meshmed.reassembler")

FRAGMENT_TIMEOUT_SECONDS = 600  # 10 minutes


@dataclass
class FragmentSet:
    session_id: bytes
    total: int
    fragments: dict = field(default_factory=dict)  # seq -> payload bytes
    first_seen: float = field(default_factory=time.monotonic)


class Reassembler:
    def __init__(self, on_complete: Callable[[bytes], None]):
        self._on_complete = on_complete
        self._sessions: dict[bytes, FragmentSet] = {}

    def receive_fragment(self, raw_packet: bytes) -> None:
        """Called by the transport layer with a raw Meshtastic PRIVATE_APP payload."""
        try:
            envelope = msgpack.unpackb(raw_packet, raw=True)
        except Exception as exc:
            log.warning("Malformed fragment (msgpack decode failed): %s", exc)
            return

        session_id = envelope.get(b"session_id")
        seq = envelope.get(b"seq")
        total = envelope.get(b"total")
        payload = envelope.get(b"payload")
        expected_crc = envelope.get(b"crc")

        if None in (session_id, seq, total, payload, expected_crc):
            log.warning("Fragment missing required fields, discarding")
            return

        actual_crc = binascii.crc32(payload) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            log.warning(
                "CRC mismatch on session %s seq %d (got %d, expected %d)",
                session_id.hex(), seq, actual_crc, expected_crc,
            )
            return

        self._prune_expired()

        if session_id not in self._sessions:
            self._sessions[session_id] = FragmentSet(session_id=session_id, total=total)

        fs = self._sessions[session_id]
        fs.fragments[seq] = payload

        log.debug(
            "Session %s: received fragment %d/%d",
            session_id.hex(), seq + 1, total,
        )

        if len(fs.fragments) == fs.total:
            self._reassemble(fs)
            del self._sessions[session_id]

    def receive_lxmf(self, lxmf_content: bytes) -> None:
        """Called by the Reticulum transport with a complete LXMF message payload.
        No reassembly needed — Reticulum handles fragmentation transparently."""
        try:
            decompressed = zlib.decompress(lxmf_content)
        except zlib.error as exc:
            log.warning("LXMF payload decompression failed: %s", exc)
            return
        self._on_complete(decompressed)

    def _reassemble(self, fs: FragmentSet) -> None:
        try:
            raw = b"".join(fs.fragments[i] for i in range(fs.total))
            decompressed = zlib.decompress(raw)
        except (KeyError, zlib.error) as exc:
            log.error("Reassembly failed for session %s: %s", fs.session_id.hex(), exc)
            return

        log.info(
            "Reassembled session %s: %d fragments → %d bytes",
            fs.session_id.hex(), fs.total, len(decompressed),
        )
        self._on_complete(decompressed)

    def _prune_expired(self) -> None:
        now = time.monotonic()
        expired = [
            sid for sid, fs in self._sessions.items()
            if now - fs.first_seen > FRAGMENT_TIMEOUT_SECONDS
        ]
        for sid in expired:
            fs = self._sessions.pop(sid)
            log.warning(
                "Session %s expired with %d/%d fragments received — discarding",
                sid.hex(), len(fs.fragments), fs.total,
            )
