# Hardware Guide

## Overview

A MeshMed deployment consists of three node types:

| Node Type | Role | Power Source | Cost |
|-----------|------|-------------|------|
| **Solar Relay** | Extends range, relays packets | Solar + LiPo | ~$65–80 |
| **Clinic Gateway** | Receives submissions, posts to health backend | Mains / UPS | ~$40–55 |
| **CHW Handheld** | CHW carries this; sends form submissions | 18650 battery | ~$25–45 |

---

## Bill of Materials

### Solar Relay Node

| Component | Model | Source | Approx Cost |
|-----------|-------|--------|-------------|
| LoRa board | RAK WisBlock RAK4631 (nRF52840 + SX1262) | RAK Wireless / AliExpress | $20 |
| Base board | RAK19007 (includes solar charging circuit) | RAK Wireless | $15 |
| GPS module (optional) | RAK1910 | RAK Wireless | $10 |
| Solar panel | 5W 6V monocrystalline | AliExpress | $6 |
| Battery | 3000 mAh LiPo (JST connector) | AliExpress | $5 |
| Antenna | 868 MHz fiberglass 3 dBi | AliExpress | $4 |
| Enclosure | IP67 ABS junction box 100×68×50mm | AliExpress | $3 |
| SMA pigtail | SMA female to IPEX/u.FL | AliExpress | $1 |
| Mounting hardware | UV-resistant cable ties, mast clamp | Local hardware | $2 |
| **Total** | | | **~$66** |

**Why RAK WisBlock:**
- nRF52840 has the lowest sleep current of any supported board (<10 µA deep sleep)
- RAK19007 base board includes a solar charging IC (TP4054) — no external module needed
- Runs Meshtastic firmware natively
- Modular — GPS, barometer, accelerometer can be added without rewiring

---

### Clinic Gateway Node

| Component | Model | Source | Approx Cost |
|-----------|-------|--------|-------------|
| Single-board computer | Raspberry Pi Zero 2W | Element14 / local distributor | $15 |
| MicroSD card | 32 GB Class 10 A1 | AliExpress / local | $5 |
| LoRa HAT | Waveshare SX1268 LoRa HAT (868/915 MHz) | Waveshare / AliExpress | $25 |
| Antenna | 868 MHz SMA stub | Included with HAT | — |
| Power supply | 5V 2.5A USB-C | Local | $4 |
| Case | Acrylic Pi Zero case | AliExpress | $3 |
| **Total** | | | **~$52** |

**Software stack on the Pi:**
- Raspberry Pi OS Lite (headless)
- `meshtasticd` (Meshtastic Linux native daemon)
- Mosquitto MQTT broker (local)
- MeshMed gateway service (Python)
- ODK Central client or CommCare sync client

**Alternative for lower cost:** Raspberry Pi Zero W (original, single-core) works for Phase 1 but will be slow for Phase 3 FHIR processing. Zero 2W is worth the extra $5.

---

### CHW Handheld Node

| Component | Model | Source | Approx Cost |
|-----------|-------|--------|-------------|
| LoRa device | LilyGO T-Beam v1.2 (ESP32 + SX1262 + GPS) | AliExpress | $25 |
| Battery | 18650 3500 mAh (fits T-Beam holder) | AliExpress | $5 |
| Antenna | 868 MHz rubber duck SMA | AliExpress | $3 |
| Case | 3D printed T-Beam case (STL files in `hardware/cases/`) | — | $2 |
| **Total** | | | **~$35** |

The CHW uses their existing Android phone for ODK Collect / CommCare. The T-Beam connects to the phone via Bluetooth and the Meshtastic Android app. The MeshMed companion app (Phase 1: simple Meshtastic integration) handles the background sync.

**Alternative for longer battery life:** RAK WisMesh Pocket (nRF52840, e-ink display, ~1 week on a charge) at ~$40.

---

## Full District Deployment BOM (Example: 10 CHWs, 1 Clinic, 2 Relays)

| Item | Qty | Unit Cost | Total |
|------|-----|-----------|-------|
| Solar Relay Nodes | 2 | $66 | $132 |
| Clinic Gateway Nodes | 1 | $52 | $52 |
| CHW Handheld Nodes | 10 | $35 | $350 |
| Spare parts (10%) | — | — | $53 |
| Shipping | — | — | ~$30 |
| **Total** | | | **~$617** |

For context: a single Iridium satellite terminal costs $1,500–3,000 plus $80–150/month in airtime fees. A VSAT terminal costs $5,000–15,000 installed.

---

## Assembly Guide

### Solar Relay Node Assembly

1. **Prepare the antenna:** Thread the SMA pigtail through a gland hole in the enclosure. Attach the fiberglass antenna externally.
2. **Connect the RAK4631 to RAK19007:** Slot the RAK4631 WisCore module onto the RAK19007 base board. It clips in without tools.
3. **Connect the battery:** JST connector to the RAK19007 battery port.
4. **Connect the solar panel:** Stripped solar panel leads to the RAK19007 solar input terminals (mark + and −).
5. **Flash Meshtastic firmware:** Connect USB-C, use the [Meshtastic web flasher](https://flasher.meshtastic.org/). Select RAK4631. Flash latest stable firmware.
6. **Configure via Meshtastic app:** Set region (EU_868 for Africa), set MeshMed PSK channel, disable Bluetooth after provisioning.
7. **Seal and mount:** Cable gland around SMA pigtail. Close enclosure. Mount on mast or rooftop with UV-resistant ties.

**Expected battery life:** 3–7 days of cloudy weather before discharge (depends on relay traffic). Solar panel fully recharges from empty in 4–6 hours of direct sun.

---

### Clinic Gateway Assembly

1. Flash Raspberry Pi OS Lite to SD card (use Raspberry Pi Imager — enable SSH, set hostname, set WiFi if available).
2. Seat the Waveshare LoRa HAT onto the Pi Zero 2W GPIO header.
3. Run MeshMed install script (see [scripts/install-gateway.sh](../scripts/install-gateway.sh)).
4. Configure ODK Central endpoint and credentials in `/etc/meshmed/config.yaml`.
5. Connect to UPS or mains power.

---

## Frequency Selection by Country

| Country/Region | Recommended Frequency | Meshtastic Region | Notes |
|-----------------|----------------------|-------------------|-------|
| Kenya, Uganda, Tanzania, Ethiopia, DRC, Nigeria, Ghana | 868 MHz | EU_868 | ITU Region 1. Legal for ISM use. |
| South Africa | 868 MHz | EU_868 | ICASA approved |
| Mozambique, Zambia, Zimbabwe | 868 MHz | EU_868 | — |
| India | 865–867 MHz | IN_865 | — |
| Bangladesh, Nepal, Myanmar | 868 MHz | EU_868 | Check local regulations |
| Philippines, Indonesia, Thailand | 920–923 MHz | AS_923 | — |
| Australia | 915–928 MHz | AU_915 | — |

**Note on Africa:** A dedicated `AF_868` Meshtastic region covering the full ITU Region 1 863–870 MHz allocation is in preparation as a contribution to the Meshtastic firmware project. Until merged, `EU_868` is the correct setting for all Sub-Saharan Africa deployments.

**Always verify local ISM band regulations before deployment.** Regulations in the links below (updated periodically):
- [ITU Frequency Allocations](https://www.itu.int/pub/R-REG-RR)
- [ARCIA (Africa)](https://arica.continent.org)

---

## Ruggedisation for Field Use

In the field, hardware faces:
- Dust (IP54 minimum; IP67 preferred for relay nodes)
- Rain and humidity (conformal coating on exposed PCBs)
- Temperature extremes (−20°C to +60°C operating range for all recommended components)
- Vibration (secure all connectors with hot glue or strain relief)
- Power surges (TVS diode on solar input recommended)

Recommended additions for extended field deployment:
- Silica gel desiccant packet inside each enclosure
- Conformal coating spray on the RAK4631 and RAK19007 boards
- Cable tie and strain relief on all connectors inside enclosures
- Serial number etched into each enclosure for inventory tracking

---

## Provisioning a New Network

See [scripts/provision.py](../scripts/provision.py) for the provisioning tool, which:

1. Generates a new 256-bit PSK for the MeshMed channel
2. Configures all nodes with the PSK via USB
3. Generates QR codes for field provisioning of additional devices
4. Produces a network inventory document (node IDs, locations, firmware versions)

**Never provision over-the-air (OTA) in a field environment.** Always provision nodes before deployment using USB.
