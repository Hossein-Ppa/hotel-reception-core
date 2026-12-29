from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, date, timedelta
from typing import List, Optional
import uuid

class RoomType(Enum):
    STANDARD = "standard"
    DELUXE = "deluxe"
    EXECUTIVE_SUITE = "executive_suite"

class HousekeepingStatus(Enum):
    CLEAN = "clean"
    DIRTY = "dirty"
    INSPECTED = "inspected"
    OUT_OF_SERVICE = "out_of_service"

class FolioChargeType(Enum):
    ROOM_NIGHT = "room_night"
    MINIBAR = "minibar"
    ROOM_SERVICE = "room_service"
    LAUNDRY = "laundry"

class GuestTier(Enum):
    REGULAR = "regular"
    SILVER = "silver"
    GOLD = "gold"
    PLATINUM = 'platinum'

@dataclass
class HotelRoom:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    room_number: str = "101"
    room_type: RoomType = RoomType.STANDARD
    nightly_base_rate: float = 90.0
    housekeeping_status: HousekeepingStatus = HousekeepingStatus.CLEAN
    is_occupied: bool = False

@dataclass
class GuestProfile:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    full_name: str = ""
    passport_code: str = ""
    tier: GuestTier = GuestTier.REGULAR
    is_blacklisted: bool = False

@dataclass
class FolioCharge:
    charge_type: FolioChargeType
    amount: float
    description: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)

@dataclass
class GuestStay:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    room_id: str = ""
    guest_id: str = ""
    check_in_date: date = field(default_factory=date.today)
    expected_check_out: date = field(default_factory=date.today)
    charges: List[FolioCharge] = field(default_factory=list)
    paid_deposit: float = 0.0
    is_checked_out: bool = False
