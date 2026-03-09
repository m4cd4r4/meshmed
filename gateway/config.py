"""Config loader — reads /etc/meshmed/config.yaml"""
from dataclasses import dataclass
from pathlib import Path
import yaml


@dataclass
class ODKConfig:
    base_url: str
    username: str
    password: str


@dataclass
class MeshtasticConfig:
    device: str          # e.g. /dev/ttyUSB0 or hostname:4403
    channel_index: int


@dataclass
class ReticulumConfig:
    identity_path: str


@dataclass
class Config:
    transport: str       # "meshtastic" or "reticulum"
    queue_db_path: str
    odk: ODKConfig
    meshtastic: MeshtasticConfig = None
    reticulum: ReticulumConfig = None


def load_config(path: Path) -> Config:
    with open(path) as f:
        raw = yaml.safe_load(f)

    odk = ODKConfig(**raw["odk"])
    meshtastic = MeshtasticConfig(**raw["meshtastic"]) if "meshtastic" in raw else None
    reticulum = ReticulumConfig(**raw["reticulum"]) if "reticulum" in raw else None

    return Config(
        transport=raw.get("transport", "meshtastic"),
        queue_db_path=raw.get("queue_db_path", "/var/lib/meshmed/queue.db"),
        odk=odk,
        meshtastic=meshtastic,
        reticulum=reticulum,
    )
