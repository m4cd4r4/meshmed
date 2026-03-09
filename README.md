# MeshMed

**Synchronising health records over LoRa mesh radio networks for clinics with no internet access.**

> *A community health worker walks 4 hours to the nearest clinic. In her pocket is a phone full of patient records she collected this week — pregnancies registered, children vaccinated, malaria cases flagged. When she arrives, there is no way to upload them. The clinic has no internet. The road washes out in the rainy season. The data stays on the phone.*
>
> *MeshMed exists to solve this.*

---

## What It Is

MeshMed is open-source middleware that synchronises health records between community health workers (CHWs), rural clinics, and central health systems — **using LoRa radio mesh networks instead of the internet**.

LoRa (Long Range) radio can reach **10–40 km line-of-sight** using cheap, low-power hardware that runs on a small solar panel. It needs no SIM card, no cellular tower, no satellite subscription. A clinic with a rooftop antenna can receive patient data from CHWs across an entire district.

MeshMed sits between the health data tools already in use — [ODK Collect](https://getodk.org/), [CommCare](https://www.dimagi.com/commcare/), [OpenMRS](https://openmrs.org/) — and the radio hardware. It handles the hard parts: packet fragmentation, store-and-forward queuing, encryption, reassembly, and delivery to the health backend.

---

## The Problem

Community health workers in Sub-Saharan Africa, South Asia, and South-East Asia collect vital health data every day:

- Pregnancy registrations and antenatal care visits
- Child immunisation records
- Malaria, TB, and cholera case reporting
- Referrals to higher-level facilities
- Nutrition assessments and growth monitoring

This data is collected on Android phones using offline-capable apps like ODK Collect and CommCare. The problem is the **last mile of sync**: getting that data from the phone to a health system when there is no internet, no cellular coverage, and no reliable road.

Existing solutions require:
- Mobile data (2G/3G/4G) — unavailable in many rural areas
- WiFi — requires the CHW to physically travel to a connected location
- Satellite terminals (VSAT, Iridium) — cost thousands of dollars per site

**Nothing currently bridges LoRa mesh radio with patient record synchronisation.**

---

## The Solution

```
┌─────────────────────────────────────────────────────────────────┐
│  Community Health Worker                                        │
│  Android phone + ODK Collect / CommCare (offline forms)         │
│  + MeshMed Android companion app                                │
└────────────────────────┬────────────────────────────────────────┘
                         │ LoRa radio (868/915 MHz)
                         │ 10–40 km range
                         │ Multi-hop via relay nodes
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Relay Node (optional — extends range)                          │
│  RAK WisBlock + solar panel + IP67 enclosure                    │
│  Rooftop or hilltop — no power grid required                    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Clinic Gateway Node                                            │
│  Raspberry Pi Zero 2W + LoRa HAT                                │
│  Running: meshtasticd / Reticulum + MeshMed gateway service     │
│  Connected to: local OpenMRS / ODK Central instance             │
└────────────────────────┬────────────────────────────────────────┘
                         │ Local LAN / USB
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  Clinic Health System                                           │
│  OpenMRS / Bahmni / ODK Central                                 │
│  (offline-capable, runs on a clinic laptop or server)           │
└─────────────────────────────────────────────────────────────────┘
```

**MeshMed handles:**
- Fragmenting health record payloads into LoRa-sized packets (233 bytes each)
- Store-and-forward queuing when no path exists yet
- End-to-end encryption of patient data (X25519 + AES-256)
- Reassembly and delivery to the health backend REST API
- Acknowledgement and retry logic

**MeshMed does not replace** ODK Collect, CommCare, or OpenMRS. It is the radio transport layer between them.

---

## Current Status

**Phase 0 — Planning (current)**

This repository is in active planning. The architecture is defined, hardware is selected, and the first field deployment is targeted for late 2026 in Sub-Saharan Africa.

See [ROADMAP.md](docs/ROADMAP.md) for the full plan.

---

## Architecture

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full technical design including:

- Protocol stack (Meshtastic vs Reticulum/LXMF options)
- Fragmentation and reassembly design
- Encryption model
- Conflict resolution for concurrent edits
- Bandwidth budget per LoRa region

---

## Hardware

See [HARDWARE.md](docs/HARDWARE.md) for:

- Full bill of materials for relay nodes, gateways, and CHW handhelds
- Assembly guides with photos
- Solar sizing calculator
- Sourcing guide (AliExpress, RAK Wireless, Mouser)
- Total cost per node (~$60–80 for a solar relay, ~$40–55 for a Pi gateway)

---

## Supported Health Platforms

| Platform | Status | Notes |
|----------|--------|-------|
| ODK Collect → ODK Central | Phase 1 target | XForm submission over Meshtastic |
| CommCare case sync | Phase 2 target | Case delta JSON over Reticulum/LXMF |
| OpenMRS Sync 2.0 | Phase 3 target | FHIR atom feed transport |
| DHIS2 aggregate data | Phase 2 parallel | Lower privacy bar, easier first |

---

## Supported Radio Stacks

| Stack | Bandwidth | Range | Encryption | Complexity |
|-------|-----------|-------|-----------|------------|
| [Meshtastic](https://meshtastic.org/) | ~1–5 kbps | 10–40 km | AES-256 PSK | Low — consumer-grade |
| [Reticulum/LXMF](https://reticulum.network/) | 250 bps – 5 kbps | 10–100+ km | X25519 + AES-256-CBC | Medium — more robust |

Phase 1 targets Meshtastic (easier to deploy, large community). Phase 2 adds Reticulum support for higher-security deployments.

---

## LoRa Frequency Regions

| Region | Frequency | Countries |
|--------|-----------|-----------|
| EU_868 (also used in Africa) | 868 MHz | Sub-Saharan Africa (ITU Region 1) |
| AF_868 *(proposed — see upstream PR)* | 863–870 MHz | Africa-specific allocation |
| AU_915 | 915–928 MHz | Australia |
| US_915 | 902–928 MHz | USA, Latin America |
| IN_865 | 865–867 MHz | India |
| AS_923 | 920–923 MHz | SE Asia |

**Note:** An [Africa-specific LoRa region (AF_868)](https://github.com/meshtastic/firmware) pull request is in preparation. Currently `EU_868` works for most Sub-Saharan Africa deployments.

---

## Field Deployment

The first field deployment is planned for **late 2026 in Sub-Saharan Africa**. The deployment will:

1. Install 4–6 solar relay nodes covering a rural health district
2. Deploy clinic gateway nodes at 1–2 health facilities
3. Equip CHWs with MeshMed-enabled Android handhelds
4. Train local health IT staff to maintain and extend the network
5. Document and publish all findings openly

All hardware designs, firmware, software, training materials, and field notes will be published in this repository.

---

## Contributing

This project is in early development and welcomes contributors. Priority areas:

1. **Python gateway service** — the core reassembly and delivery daemon
2. **Android companion** — Meshtastic integration layer for ODK Collect
3. **Protocol design** — fragmentation spec, conflict resolution
4. **Hardware** — solar node builds, enclosure designs
5. **Documentation** — training materials, French/Swahili translations

See [CONTRIBUTING.md](.github/CONTRIBUTING.md) to get started.

Join the discussion in [GitHub Discussions](../../discussions).

---

## Related Projects

This project builds on and contributes back to:

- [Meshtastic](https://github.com/meshtastic/firmware) — LoRa mesh firmware
- [Reticulum Network Stack](https://github.com/markqvist/Reticulum) — delay-tolerant networking
- [RNode Firmware](https://github.com/markqvist/RNode_Firmware) — open LoRa hardware
- [OpenMRS](https://github.com/openmrs/openmrs-core) — open-source EMR
- [ODK Collect](https://github.com/getodk/collect) — offline form data collection
- [CHT-Core by Medic](https://github.com/medic/cht-core) — community health worker platform
- [DHIS2](https://github.com/dhis2/dhis2-core) — national health information systems
- [LIME-EMR (MSF)](https://github.com/MSF-OCG/LIME-EMR) — MSF's OpenMRS distribution

---

## Why This Matters

There are documented pilots for LoRa in maternal health alerts (Uganda), agricultural data collection (West Africa), and SMS gateways (Zambia). The research community knows the gap exists. MSF knows it exists. There is no software to point to.

A community health worker with a phone full of patient records should not have to choose between a 4-hour walk to the clinic and those records being lost. Radio can close that gap. This project closes the software gap that radio alone cannot.

---

## Licence

MIT Licence. See [LICENSE](LICENSE).

---

## Contact

Open an issue or start a discussion. For field partnership enquiries: open an issue tagged `field-partnership`.
