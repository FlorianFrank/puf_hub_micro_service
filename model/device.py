from dataclasses import dataclass
from enum import Enum

from typing import Dict


class DeviceState(Enum):
    ONLINE = 1
    OFFLINE = 2


@dataclass
class Device:
    name: str
    idn: str
    type: str  # TODO TYPE ENUM
    protocol: str
    port: str
    status: str # TODO

    def as_dict(self) -> dict:
        return self.__dict__
