# Hotel Front-Desk, Housekeeping & Guest Folio Management System

A standalone hospitality platform managing room inventories, housekeeping sanitation cycles, front-desk check-ins, and guest incidentals folio billing.

## Architecture
* `models.py`: Rooms, guest tiers, housekeeping statuses, and folio charge line items.
* `exceptions.py`: Housekeeping sanitation locks, guest blacklist, and folio billing errors.
* `services.py`: Folio settlement calculator and front-desk reservation coordinator.
* `tests/`: Automated unit, sanity check, and guest lifecycle test suite.

## Quick Start
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest
