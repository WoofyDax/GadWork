# GadWork

The network side of **Pylora**: an Open5GS cellular core on Ubuntu, plus an API for onboarding community-run CBRS radios.

**Status: early prototype, not in active development.**

## What Pylora would have done

Pylora was an idea for a decentralized cellular network built on CBRS, the shared 3.5 GHz band in the US. Instead of one carrier owning every tower:

1. A person buys a small CBRS radio and puts it up at home or work.
2. They register it, and it connects to a shared network core.
3. Phones and devices with Pylora SIM cards use that radio for data.
4. The system measures how much data each radio carries.
5. The radio's owner earns money for that traffic.

The [Pylora website prototype](https://github.com/WoofyDax/Pylora) showed what this would look like for users: sign-up, SIM and radio management, a coverage map and a rewards dashboard. The coverage figures on it were placeholders, not a real network.

## How it fits together

```mermaid
flowchart LR
    UE[Phone or device with SIM] --> RADIO[CBRS radio, eNB]
    RADIO -- "S1-MME / S1-U" --> CORE[Open5GS core]
    CORE --> NET[Internet]
    OWNER[Radio owner] --> API[Registration and payout API]
    API --> DB[(MongoDB)]
    CORE -. "usage sync, planned" .-> DB
```

The design is **non-standalone**: LTE radios (eNB) on the 4G side of Open5GS, with room to add 5G later.

## What is here

| Path | Contents |
|---|---|
| [`api/main.py`](api/main.py) | FastAPI service: register a radio, check it, total its usage, calculate a payout |
| [`docs/open5gs-lab-notes.pdf`](docs/open5gs-lab-notes.pdf) | Working notes: installing Open5GS, registering radios, interface choices |

## Run the API

Needs Python 3.9 or newer and a local MongoDB.

```bash
pip install -r requirements.txt
uvicorn api.main:app --reload
```

Interactive docs are then at `http://localhost:8000/docs`.

| Method | Endpoint | Does |
|---|---|---|
| POST | `/register-radio` | Saves a radio (`serial`, `imsi`, `enb_id`, `user_id`) |
| GET | `/radio-status/{imsi}` | Confirms the radio is registered |
| GET | `/usage/{user_id}` | Total data used, in MB |
| GET | `/payout/{user_id}` | Payout at $0.10 per GB |
| GET | `/` | Health check |

## Not done yet

- No authentication on any endpoint. Do not expose it to the internet.
- Radio status always reports online.
- Nothing copies usage from Open5GS into the database yet, and there is no endpoint to report it.
- No tests.
