# Contributing to MeshMed

Thank you for your interest. MeshMed is early-stage and every contribution matters.

## Where to Start

1. Read [ARCHITECTURE.md](../docs/ARCHITECTURE.md) to understand the design
2. Read [HARDWARE.md](../docs/HARDWARE.md) to understand the hardware
3. Check the [open issues](../../issues) — look for `good first issue` labels
4. Join the [Discussions](../../discussions) tab and introduce yourself

## Priority Areas Right Now

- **Python gateway service** — `gateway/` is a skeleton; transport layers need implementation
- **Meshtastic transport** — implement `gateway/transport/meshtastic.py`
- **Reticulum transport** — implement `gateway/transport/reticulum.py`
- **Test suite** — `pytest` tests for the reassembler and queue
- **Hardware** — if you have RAK WisBlock or T-Beam hardware, test builds and report results
- **Documentation** — training materials, French/Swahili translations

## Development Setup

```bash
git clone https://github.com/m4cd4r4/meshmed
cd meshmed/gateway
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
pytest
```

## Pull Request Guidelines

- One PR per change. Keep PRs focused.
- Write or update tests for any code change.
- Reference the issue number in your PR description.
- If you're adding hardware support, include photos of your build.

## Code of Conduct

Be kind. This project exists to help people in difficult situations.
If something is ambiguous, ask in the Discussions tab before assuming.
