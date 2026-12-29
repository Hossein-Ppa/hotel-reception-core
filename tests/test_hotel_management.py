import pytest
from datetime import date
from exceptions import (
    RoomNotReadyError, GuestBlacklistedError,
    FolioBalanceUnsettledError, RoomCollisionError
)
from models import HousekeepingStatus, FolioChargeType, GuestTier
from services import FolioBillingCalculator, FrontDeskManager

@pytest.mark.parametrize("nights,deposit,incidental_amount,tier,expected_due", [
    (2, 50.0, 30.0, GuestTier.REGULAR, 280.0), # (300 room + 30 minibar) - 50 deposit = 280
    (2, 50.0, 30.0, GuestTier.GOLD, 235.0),    # (300 - 15% on room = 255) + 30 minibar - 50 deposit = 235
    (1, 150.0, 0.0, GuestTier.REGULAR, 0.0),   # 150 room - 150 deposit = 0.0
])
def test_folio_billing_with_tier_discounts(nights, deposit, incidental_amount, tier, expected_due, clean_deluxe_room, gold_guest):
    gold_guest.tier = tier
    manager = FrontDeskManager()
    manager.register_room(clean_deluxe_room)
    manager.register_guest(gold_guest)

    stay = manager.check_in_guest(clean_deluxe_room.id, gold_guest.id, nights, deposit, date.today())
    if incidental_amount > 0:
        manager.post_incidental_charge(stay.id, FolioChargeType.MINIBAR, incidental_amount, "Snacks")

    due = FolioBillingCalculator.calculate_balance_due(stay, gold_guest)
    assert due == expected_due

def test_checkin_dirty_room_blocked(clean_deluxe_room, gold_guest):
    clean_deluxe_room.housekeeping_status = HousekeepingStatus.DIRTY
    manager = FrontDeskManager()
    manager.register_room(clean_deluxe_room)
    manager.register_guest(gold_guest)

    with pytest.raises(RoomNotReadyError) as exc:
        manager.check_in_guest(clean_deluxe_room.id, gold_guest.id, 1, 50.0, date.today())
    assert "Cleaning required" in str(exc.value)

def test_blacklisted_guest_rejected(clean_deluxe_room, blacklisted_guest):
    manager = FrontDeskManager()
    manager.register_room(clean_deluxe_room)
    manager.register_guest(blacklisted_guest)

    with pytest.raises(GuestBlacklistedError):
        manager.check_in_guest(clean_deluxe_room.id, blacklisted_guest.id, 2, 50.0, date.today())

def test_checkout_underpaid_rejected(clean_deluxe_room, gold_guest):
    manager = FrontDeskManager()
    manager.register_room(clean_deluxe_room)
    manager.register_guest(gold_guest)

    stay = manager.check_in_guest(clean_deluxe_room.id, gold_guest.id, 2, deposit=0.0, check_in_date=date.today())
    # Total due is 255.0 (after 15% gold discount)
    with pytest.raises(FolioBalanceUnsettledError):
        manager.check_out_guest(stay.id, payment_amount=200.0)
