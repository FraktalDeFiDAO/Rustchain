# Raspberry Pi 4 Model B — "The Low-Power Relay"

## Specifications

- **Model**: Raspberry Pi 4 Model B (4GB)
- **Year Manufactured**: 2019
- **Architecture**: ARM64 (ARMv8-A)
- **CPU**: Broadcom BCM2711 (Quad-core Cortex-A72 @ 1.5GHz)
- **RAM**: 4GB LPDDR4
- **Storage**: 64GB microSD + 128GB USB SSD
- **Power Draw**: ~2.5W idle / ~7W load / 3-7W typical
- **OS**: Raspberry Pi OS (Debian-based)

## Preservation Story

The Raspberry Pi 4 Model B is the workhorse of small-scale computing. This particular unit was purchased for a home automation project that never quite materialized. Instead of letting it gather dust, it was pressed into service as a lightweight RustChain relay node.

What makes the Pi 4 remarkable isn't raw performance — it's efficiency. At 3-7 watts under typical load, it can run 24/7 for less than $5/year in electricity. This is Proof-of-Antiquity at its purest: minimal environmental footprint, maximum computational contribution.

The Pi runs headless, SSH'd into from the main development machine, handling lighter RustChain network duties while the HP laptop handles heavier validation and compilation tasks.

## Current Usage

- **Primary Use**: RustChain relay node and network bootstrapper
- **Uptime**: 24/7 (always-on)
- **Tasks**: Lightweight P2P relay, network discovery, blockchain bootstrapping
- **RustChain Activity**: Supporting network connectivity for the RustChain peer-to-peer layer

## Environmental Impact

- **e-Waste Prevented**: ~0.2 kg (PCB, case, cables)
- **Years in Service**: ~5 years (2019-present)
- **Expected Lifespan**: 10+ years
- **Annual Power Cost**: ~$5 (at $0.15/kWh)

At 5 watts average, this Pi will consume approximately 44 kWh per year — roughly equivalent to a single charge cycle of a modern EV battery. Small enough to be negligible, but enough to contribute meaningfully to decentralized infrastructure.

## Wallet

**RTC Address**: `RTCbc57f8031699a0bab6e9a8a2769822f19f115dc5`

---

*Every watt counts. Low-power computing for the win.*
