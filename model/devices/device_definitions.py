from enum import IntEnum


class CustomEnum(IntEnum):
    def __str__(self):
        return self.name.lower()


class DeviceStatus(CustomEnum):
    """Enumeration for device status."""
    ONLINE = 1
    OFFLINE = 2


class DeviceType(CustomEnum):
    """Enumeration for device types."""
    SMU = 1
    OSCILLOSCOPE = 2
    DC_POWER_SUPPLY = 3
    SWITCH_MATRIX = 4
    CLIMATE_CHAMBER = 5
    NANOSEC_CONTAINER = 6
    GENERAL_CONTAINER = 7
    FPGA = 8
    MEMORY_CONTROLLER = 9
    OTHER = 10


class DeviceProtocol(CustomEnum):
    """Enumeration for device protocols."""
    TCP_IP = 0
    UART = 1
    SPI = 2
