# Architecture

## Overview

MeshMed is a transport layer. It does not replace health data systems — it connects them across radio links. The design follows two principles:

1. **No lock-in.** Works with whatever health platform is already deployed (ODK, CommCare, OpenMRS).
2. **Fail safely.** Data is never lost. If a transmission fails, it queues and retries. If a node goes offline, it stores and forwards when it returns.

---

## Protocol Stack

```
┌──────────────────────────────────┐
│  Health Application Layer        │  ODK XForm, CommCare Case, FHIR
├──────────────────────────────────┤
│  MeshMed Serialisation Layer     │  MessagePack / Protocol Buffers
├──────────────────────────────────┤
│  MeshMed Fragmentation Layer     │  233-byte chunks, sequence numbers, CRC32
├──────────────────────────────────┤
│  Radio Transport Layer           │  Meshtastic (Phase 1) / Reticulum (Phase 2)
├──────────────────────────────────┤
│  Physical Layer                  │  LoRa SX1262 / SX1276 (868/915 MHz)
└──────────────────────────────────┘
```

---

## Phase 1: ODK over Meshtastic

### Why ODK First

ODK XForm submissions are:
- Well-structured (XML/JSON)
- Relatively compact (1–10 KB typical for a maternal health form)
- Already used by millions of CHWs globally
- Submittable to ODK Central via a clean REST API

A typical submission of 5 KB requires **22 packets** at 233 bytes each, plus overhead. At Meshtastic's default spreading factor (SF10, 125 kHz BW, 4/5 CR), each packet airtime is ~370ms. Total transmission time for a 5 KB record: **~8–10 seconds** on a clear channel. Acceptable.

### Fragmentation Protocol

MeshMed uses Meshtastic's `PRIVATE_APP` portnum (256) for all health data.

Each fragment is a MessagePack-encoded envelope:

```python
{
    "session_id": bytes(8),    # random per submission, ties fragments together
    "seq": uint8,              # fragment index (0-based)
    "total": uint8,            # total fragment count
    "payload": bytes,          # raw fragment data (max 220 bytes after envelope overhead)
    "crc": uint32              # CRC32 of this fragment's payload
}
```

Reassembly:
1. Receiving node collects fragments by `session_id`
2. When all `total` fragments received, verify each CRC32
3. Concatenate payloads in `seq` order
4. Decompress (zlib) and decode (MessagePack/JSON)
5. POST to health backend

Timeouts:
- Fragment set expires after 10 minutes
- Incomplete sets are discarded and logged
- Sender retransmits if no ACK received within 30 seconds

### ACK Design

Meshtastic does not provide application-layer ACKs for custom portnums. MeshMed adds its own:

```python
# ACK packet (also via PRIVATE_APP portnum 256)
{
    "type": "ack",
    "session_id": bytes(8),
    "status": "ok" | "error",
    "error": str | None       # included if status == "error"
}
```

The CHW app waits for an ACK before marking a submission as synced. If no ACK arrives within 60 seconds, it retransmits.

### Encryption

Meshtastic provides channel-level AES-256 encryption using a pre-shared key (PSK). All MeshMed traffic uses a dedicated encrypted channel (not the default channel).

**Key distribution:** PSKs are set during device provisioning. A provisioning tool (CLI + QR code generator) will be provided.

For Phase 2 (Reticulum), encryption is per-link, end-to-end, using X25519 key exchange + Ed25519 signatures + AES-256-CBC. No PSK distribution required.

---

## Phase 2: Reticulum/LXMF

Reticulum is a delay-tolerant networking stack that natively handles:
- Store-and-forward delivery over intermittent links
- End-to-end encryption without pre-shared keys
- File transfer (native — not bolted on)
- Multi-hop routing that self-heals

LXMF (Lightweight Extensible Message Format) is the messaging layer on top. An LXMF message carries:
- Destination hash (16 bytes)
- Source hash (16 bytes)
- Ed25519 signature (64 bytes)
- Arbitrary msgpack payload

A CommCare case delta (JSON, 1–5 KB) fits comfortably in an LXMF message. Reticulum handles fragmentation and reassembly transparently.

Phase 2 architecture:

```
[CommCare Android + Sideband app (Reticulum client)]
    → LXMF message (case delta JSON, zlib compressed)
    → RNode (LoRa interface to Reticulum)
    → Reticulum multi-hop mesh
    → [Clinic RNode + Raspberry Pi]
    → Reticulum daemon receives LXMF
    → MeshMed gateway service
    → CommCare HQ sync REST API
```

---

## Gateway Service Design

The gateway service runs on the clinic Raspberry Pi. It is a Python daemon with the following components:

```
gateway/
├── main.py              # Entry point, service loop
├── transport/
│   ├── meshtastic.py    # Meshtastic pubsub client (Phase 1)
│   └── reticulum.py     # Reticulum LXMF receiver (Phase 2)
├── reassembler.py       # Fragment collection and reassembly
├── backends/
│   ├── odk.py           # ODK Central REST API client
│   ├── commcare.py      # CommCare HQ sync client
│   └── openmrs.py       # OpenMRS FHIR REST client
├── queue.py             # SQLite-backed persistent queue
├── crypto.py            # Key management utilities
└── config.py            # YAML config loader
```

The queue is SQLite-backed so pending deliveries survive a Pi reboot or power cut.

---

## Conflict Resolution

When two clinics can both edit the same patient record (e.g., a referral updated at both the sending and receiving clinic), conflicts arise.

Phase 1 avoids this problem by design: ODK form submissions are **write-once** (a submitted form is never edited, only superseded by a new submission). Conflict resolution is deferred to the health backend.

Phase 3 (OpenMRS sync) requires a full conflict resolution strategy. The current proposal:

1. Every record carries a `last_modified` timestamp and `source_node_id`
2. On conflict, the record with the later `last_modified` wins (last-write-wins)
3. Both versions are retained in OpenMRS as separate observations (audit trail)
4. Conflicts are flagged for clinical review

This is the same strategy used by OpenMRS Sync 2.0. We inherit it rather than invent a new one.

---

## Bandwidth Budget

LoRa is a shared medium. In a village with 10 CHWs all submitting forms, they share the same radio channel.

Assumptions (SF10, BW125, CR4/5, 868 MHz, EU_868 duty cycle 1%):
- Airtime per 233-byte packet: ~370 ms
- Max duty cycle: 36 seconds of transmission per hour
- Max packets per hour per node: ~97

At 22 packets per 5 KB form submission:
- One form submission uses ~8 seconds airtime
- A node can submit ~4 forms per hour within duty cycle limits
- With 10 CHW nodes, the network can handle ~2–3 forms per hour per CHW

This is sufficient for typical CHW workloads (5–15 patient contacts per day). Submissions that exceed the duty cycle window queue and transmit during the next available window.

**Optimisations planned:**
- zlib compression of form payloads (typically 40–60% reduction)
- Deduplication of repeated fields across a day's submissions
- Spreading factor adaptation based on RSSI (SF7 = 10x faster but shorter range)

---

## Security Model

Patient data is personally identifiable information (PII). The security requirements:

| Requirement | Implementation |
|-------------|----------------|
| Confidentiality | AES-256 channel encryption (Meshtastic) or X25519+AES-256-CBC (Reticulum) |
| Integrity | CRC32 per fragment + Ed25519 signatures (Reticulum) |
| Authentication | PSK channels (Meshtastic) or identity-based keys (Reticulum) |
| Non-repudiation | LXMF source hashes + Ed25519 signatures (Phase 2) |
| Key compromise recovery | Key rotation procedure in HARDWARE.md provisioning guide |
| Physical security | Encrypted storage on gateway Pi (LUKS); encrypted SD card |

**What MeshMed does NOT protect against:**
- A compromised device (if the Android phone is stolen and unlocked, form data is accessible)
- A compromised gateway Pi (physical access to the Pi grants access to the SQLite queue)
- Traffic analysis (an observer can see that radio transmissions are occurring, even if they cannot decrypt the content)

These risks are documented. Mitigations are a deployment concern, not a software concern.

---

## Network Topology

A typical district deployment:

```
         [CHW 1] ──── LoRa ────┐
         [CHW 2] ──── LoRa ────┤
         [CHW 3] ──── LoRa ────┼──── [Relay Node - hilltop] ──── [Clinic Gateway]
         [CHW 4] ──── LoRa ────┤                                       │
         [CHW 5] ──── LoRa ────┘                               [OpenMRS on clinic laptop]
                                                                        │
                                                               [Monthly USB/VSAT sync]
                                                                        │
                                                               [National DHIS2 instance]
```

The clinic gateway does not require continuous internet. It can batch-sync to the national health system via:
- Monthly USB drive transfer
- Opportunistic mobile data sync (when a vehicle with a hotspot passes through)
- VSAT uplink (where available)

MeshMed handles the **local** last mile. Existing infrastructure handles the **national** second mile.
