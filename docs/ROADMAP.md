# Roadmap

## Timeline Overview

```
2026 Q1–Q2   Phase 0 — Planning & Community
2026 Q2–Q3   Phase 1 — PoC: ODK over Meshtastic (desk + local testing)
2026 Q3      Phase 1 — Hardware build & test (pre-deployment)
2026 Q4      Phase 1 — Field Deployment (Sub-Saharan Africa)
2027 Q1–Q2   Phase 2 — CommCare + Reticulum
2027 Q3+     Phase 3 — OpenMRS Sync
```

---

## Phase 0 — Planning & Community (Current)

**Goals:**
- [ ] Publish this repository with full architecture documentation
- [ ] Submit Africa LoRa region (`AF_868`) PR to Meshtastic firmware
- [ ] Fix first bugs in Meshtastic firmware (`#9107` MQTT persistence, `#6158` api_port)
- [ ] Submit first PR to ODK Collect (`#4476` error messaging for oversized payloads)
- [ ] Join Meshtastic community (Slack/Discord) and introduce the project
- [ ] Join CHT-Core community and introduce the project
- [ ] Contact MSF-OCG (LIME-EMR) team about field partnership
- [ ] Order Phase 1 hardware kit for desk testing

**Deliverables:**
- This repository
- Africa region Meshtastic PR
- Hardware kit arrived and tested on desk

---

## Phase 1 — ODK over Meshtastic

**Target: Working PoC by mid-2026. Field deployment Q4 2026.**

### Phase 1a — Desk PoC

- [ ] Implement fragmentation/reassembly protocol (see [ARCHITECTURE.md](ARCHITECTURE.md))
- [ ] Implement Meshtastic Python client integration
- [ ] Implement ODK Central REST API client
- [ ] SQLite-backed persistent queue
- [ ] CLI test harness (simulate packet loss, out-of-order delivery, duplicate packets)
- [ ] Integration test: full ODK form submission from T-Beam → Pi gateway → ODK Central
- [ ] Packet loss simulation: confirm delivery at 10%, 20%, 30% packet loss rates

**Hardware required for desk PoC:**
- 1× LilyGO T-Beam (CHW node)
- 1× Raspberry Pi Zero 2W + Waveshare LoRa HAT (gateway)
- 1× RAK WisBlock solar relay (optional for desk, required for field)

### Phase 1b — Local Field Test

- [ ] Deploy 2 relay nodes at elevated points (rooftop / hilltop)
- [ ] Test 3 CHW nodes at 1 km, 5 km, 15 km range
- [ ] Measure actual throughput, reliability, latency at each range
- [ ] Verify duty cycle compliance (EU_868 1%)
- [ ] Document power consumption and battery life in field conditions
- [ ] Load test: 10 simulated CHWs submitting forms concurrently

### Phase 1c — Field Deployment (Sub-Saharan Africa, Q4 2026)

- [ ] Identify field partner (health facility or NGO operating CHW program)
- [ ] Conduct site survey (topology, radio coverage, health system in use)
- [ ] Procure and assemble hardware for deployment
- [ ] Travel with hardware. Install relay nodes at field site.
- [ ] Deploy clinic gateway. Connect to existing health backend.
- [ ] Train local health IT staff (provisioning, troubleshooting, maintenance)
- [ ] Train CHWs on MeshMed handhelds (alongside existing ODK Collect training)
- [ ] Minimum 30-day operational period
- [ ] Document all findings. Publish field report.

**Hardware for full field deployment (10 CHWs, 1 clinic, 2 relays):**
- 10× LilyGO T-Beam CHW handhelds
- 1× Raspberry Pi gateway
- 2× RAK WisBlock solar relay nodes
- All solar panels, batteries, enclosures, antennas
- Provisioning laptop + cables
- Spare parts kit

---

## Phase 2 — CommCare + Reticulum (2027 Q1–Q2)

**Goals:**
- Switch to Reticulum/LXMF transport for higher-security deployments
- Add CommCare case delta sync (patient-level longitudinal records, not just form submissions)
- Android companion app replacing manual Meshtastic + ODK Collect workflow

**Why CommCare:**
CommCare is the most widely deployed CHW platform in Sub-Saharan Africa and South Asia (Dimagi, open-source). Case-based sync means the same patient record follows a CHW across visits — richer than one-off ODK form submissions.

**Key technical challenges:**
- CommCare OTA restore protocol (binary format, delta-based)
- Reticulum LXMF identity management for CHW devices
- Bandwidth optimisation (CommCare cases can be 10–50 KB)

---

## Phase 3 — OpenMRS Sync (2027 Q3+)

**Goals:**
- Full bidirectional patient record sync between clinic nodes
- Integration with LIME-EMR (MSF) and Bahmni
- Conflict resolution for concurrent edits

**Key technical challenges:**
- OpenMRS Sync 2.0 atom feed format → Protocol Buffers serialisation
- Conflict resolution (last-write-wins with audit trail)
- Bandwidth budget (FHIR resources are large)
- Relationship to MSF field deployments

This phase is likely a GSoC project or fellowship engagement.

---

## Upstream Contribution Targets

As we build MeshMed, we contribute back to the projects we depend on:

| Project | Contribution | Timeline |
|---------|-------------|----------|
| Meshtastic firmware | Africa LoRa region (AF_868) | Phase 0 |
| Meshtastic firmware | MQTT settings persistence fix (#9107) | Phase 0 |
| Meshtastic firmware | meshtasticd api_port config (#6158) | Phase 0 |
| Meshtastic firmware | Bootloop flooding protection (#8763) | Phase 1 |
| RNode Firmware | Heltec v4 file transfer crash fix (#123) | Phase 1 |
| ODK Collect | Payload size error messaging (#4476) | Phase 1 |
| OpenMRS Core | Clinical safety validation (#5892) | Phase 2 |
| LIME-EMR | Patient migration workflow (#342) | Phase 2 |

---

## Field Partner Criteria

We are looking for field partners who:

1. **Operate a CHW program** using ODK Collect, CommCare, or equivalent
2. **Have clinics in areas with poor or no mobile connectivity**
3. **Have a local IT contact** who can support the deployment after we leave
4. **Are willing to co-publish** field findings openly

Strong candidates:
- MSF Operational Centre Geneva (LIME-EMR, contacts established)
- Medic Mobile / CHT-Core deployments
- PATH or IntraHealth International CHW programs
- Local Ministries of Health with WHO DHIS2 deployments

If you operate in this space and are interested, please [open an issue](../../issues/new) tagged `field-partnership`.

---

## Funding Strategy

Once Phase 1 PoC is working:

| Funder | Program | Amount | Notes |
|--------|---------|--------|-------|
| DIAL | Open Source Centre | $25–100K | Requires demonstrated open-source community |
| Digital Square | Global Goods Maturity | $50–200K | Requires alignment with global digital health goods |
| Wellcome Trust | Open Research Fund | £50–150K | Requires academic partner (e.g. university collaborator) |
| USAID | Digital Development | $100–500K | Requires US partner organisation |
| Google.org | Impact grants | $50–500K | — |

A working PoC + a field deployment report is the minimum credible application for any of these.
