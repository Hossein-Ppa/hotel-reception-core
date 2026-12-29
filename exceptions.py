class HotelManagementException(Exception):
    """Base domain exception for hotel operations."""
    pass

class ValidationError(HotelManagementException):
    pass

class RoomNotReadyError(HotelManagementException):
    pass

class GuestBlacklistedError(HotelManagementException):
    pass

class FolioBalanceUnsettledError(HotelManagementException):
    pass

class RoomCollisionError(HotelManagementException):
    pass
