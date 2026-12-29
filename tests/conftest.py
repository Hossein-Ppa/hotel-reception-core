import pytest
from models import HotelRoom, RoomType, HousekeepingStatus, GuestProfile, GuestTier

@pytest.fixture
def clean_deluxe_room():
    return HotelRoom(
        room_number="401",
        room_type=RoomType.DELUXE,
        nightly_base_rate=150.0,
        housekeeping_status=HousekeepingStatus.CLEAN,
        is_occupied=False
    )

@pytest.fixture
def gold_guest():
    return GuestProfile(
        full_name="Alexander Wright",
        passport_code="UK-99211",
        tier=GuestTier.GOLD,
        is_blacklisted=False
    )

@pytest.fixture
def blacklisted_guest():
    return GuestProfile(
        full_name="Banned Individual",
        passport_code="XX-00000",
        tier=GuestTier.REGULAR,
        is_blacklisted=True
    )
