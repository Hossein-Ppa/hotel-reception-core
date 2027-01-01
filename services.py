from typing import Dict, List
from datetime import date
from exceptions import (
    ValidationError, RoomNotReadyError, GuestBlacklistedError,
    FolioBalanceUnsettledError, RoomCollisionError
)
from models import (
    HotelRoom, GuestProfile, GuestStay, FolioCharge,
    RoomType, HousekeepingStatus, FolioChargeType, GuestTier
)

class FolioBillingCalculator:
    TIER_DISCOUNTS = {
        GuestTier.REGULAR: 0.0,
        GuestTier.SILVER: 0.05,
        GuestTier.GOLD: 0.15,
        GuestTier.PLATINUM: 0.20
        
    }

    @classmethod
    def calculate_balance_due(cls, stay: GuestStay, guest: GuestProfile) -> float:
        total_charges = sum(c.amount for c in stay.charges)
        discount_rate = cls.TIER_DISCOUNTS.get(guest.tier, 0.0)
        
        # Room service and minibar not discounted; only room nights discounted
        discountable_amount = sum(c.amount for c in stay.charges if c.charge_type in {FolioChargeType.ROOM_NIGHT, FolioChargeType.ROOM_SERVICE})
        discount_value = discountable_amount * discount_rate
        net_payable = (total_charges - discount_value) - stay.paid_deposit
        return round(net_payable, 2)


class FrontDeskManager:
    def __init__(self):
        self.rooms: Dict[str, HotelRoom] = {}
        self.guests: Dict[str, GuestProfile] = {}
        self.active_stays: List[GuestStay] = []

    def register_room(self, room: HotelRoom) -> None:
        self.rooms[room.id] = room

    def register_guest(self, guest: GuestProfile) -> None:
        self.guests[guest.id] = guest

    def check_in_guest(self, room_id: str, guest_id: str, nights: int, deposit: float, check_in_date: date) -> GuestStay:
        room = self.rooms.get(room_id)
        guest = self.guests.get(guest_id)
        if not room or not guest:
            raise ValidationError("Invalid room or guest reference.")

        if guest.is_blacklisted:
            raise GuestBlacklistedError("Guest is blacklisted from hotel property.")

        if room.is_occupied:
            raise RoomCollisionError(f"Room {room.room_number} is currently occupied.")

        if room.housekeeping_status not in {HousekeepingStatus.CLEAN, HousekeepingStatus.INSPECTED}:
            raise RoomNotReadyError(f"Room status is '{room.housekeeping_status.value}'. Cleaning required.")

        if nights <= 0:
            raise ValidationError("Stay must span at least 1 night.")

        room.is_occupied = True
        room.housekeeping_status = HousekeepingStatus.DIRTY

        stay = GuestStay(
            room_id=room.id,
            guest_id=guest.id,
            check_in_date=check_in_date,
            expected_check_out=check_in_date,
            paid_deposit=deposit
        )

        # Post room nights
        total_room_cost = room.nightly_base_rate * nights
        stay.charges.append(FolioCharge(
            charge_type=FolioChargeType.ROOM_NIGHT,
            amount=total_room_cost,
            description=f"Accommodation for {nights} nights"
        ))

        self.active_stays.append(stay)
        return stay

    def post_incidental_charge(self, stay_id: str, charge_type: FolioChargeType, amount: float, description: str) -> None:
        stay = next((s for s in self.active_stays if s.id == stay_id and not s.is_checked_out), None)
        if not stay:
            raise ValidationError("Active guest stay not found.")

        if amount <= 0:
            raise ValidationError("Charge amount must be positive.")

        stay.charges.append(FolioCharge(charge_type=charge_type, amount=amount, description=description))

    def check_out_guest(self, stay_id: str, payment_amount: float) -> None:
        stay = next((s for s in self.active_stays if s.id == stay_id and not s.is_checked_out), None)
        if not stay:
            raise ValidationError("Active guest stay not found.")

        guest = self.guests[stay.guest_id]
        balance_due = FolioBillingCalculator.calculate_balance_due(stay, guest)

        if payment_amount < balance_due:
            raise FolioBalanceUnsettledError(f"Outstanding balance of {balance_due} must be fully settled.")

        room = self.rooms[stay.room_id]
        room.is_occupied = False
        room.housekeeping_status = HousekeepingStatus.DIRTY
        stay.is_checked_out = True

    def get_incidental_charges(self, stay_id: str) -> List[FolioCharge]:
        stay = next((s for s in self.active_stays if s.id == stay_id), None)
        if not stay:
            raise ValidationError("Guest stay not found.")
        return [c for c in stay.charges if c.charge_type != FolioChargeType.ROOM_NIGHT]