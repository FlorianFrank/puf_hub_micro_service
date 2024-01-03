from dataclasses import dataclass
from typing import Optional, List

from model.device_definitions import *


@dataclass
class DeviceTemplate:
    name: str
    idn: str
    type: DeviceType
    protocol: DeviceProtocol
    port: str
    status: DeviceStatus

    def as_dict(self) -> dict:
        return {
            **self.__dict__,
            'type': str(self.type),
            'protocol': str(self.protocol),
            'status': str(self.status)
        }