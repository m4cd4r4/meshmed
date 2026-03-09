"""
MeshMed Gateway Service
Runs on a Raspberry Pi at a clinic.
Receives health record fragments over LoRa mesh and delivers them to the health backend.
"""
import asyncio
import logging
import signal
import sys
from pathlib import Path

from config import load_config
from reassembler import Reassembler
from queue import DeliveryQueue
from backends.odk import ODKCentralBackend

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)
log = logging.getLogger("meshmed.gateway")


async def main():
    config = load_config(Path("/etc/meshmed/config.yaml"))

    queue = DeliveryQueue(config.queue_db_path)
    reassembler = Reassembler(on_complete=queue.enqueue)

    backend = ODKCentralBackend(
        base_url=config.odk.base_url,
        username=config.odk.username,
        password=config.odk.password,
    )

    # Import transport here to allow phase-switching via config
    if config.transport == "meshtastic":
        from transport.meshtastic import MeshtasticTransport
        transport = MeshtasticTransport(
            device=config.meshtastic.device,
            channel_index=config.meshtastic.channel_index,
            on_packet=reassembler.receive_fragment,
        )
    elif config.transport == "reticulum":
        from transport.reticulum import ReticulumTransport
        transport = ReticulumTransport(
            identity_path=config.reticulum.identity_path,
            on_message=reassembler.receive_lxmf,
        )
    else:
        log.error("Unknown transport: %s", config.transport)
        sys.exit(1)

    log.info("MeshMed gateway starting. Transport: %s", config.transport)

    async def delivery_loop():
        while True:
            pending = queue.get_pending(limit=5)
            for item in pending:
                try:
                    await backend.deliver(item.payload)
                    queue.mark_delivered(item.id)
                    log.info("Delivered submission %s to ODK Central", item.id)
                except Exception as exc:
                    log.warning("Delivery failed for %s: %s — will retry", item.id, exc)
                    queue.increment_attempts(item.id)
            await asyncio.sleep(10)

    loop = asyncio.get_event_loop()

    def shutdown(sig, _frame):
        log.info("Received %s, shutting down", sig.name)
        loop.stop()

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    await asyncio.gather(
        transport.run(),
        delivery_loop(),
    )


if __name__ == "__main__":
    asyncio.run(main())
