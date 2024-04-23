from dataclasses import dataclass
from typing import Optional, List, Tuple

from Device import Device
from model.devices.device_definitions import *


@dataclass
class DeviceTemplate:
    name: str
    idn: str
    type: DeviceType
    protocol: DeviceProtocol
    port: str
    status: DeviceStatus
    additional: []

    def as_dict(self) -> dict:
        return {
            **self.__dict__,
            'type': str(self.type),
            'protocol': str(self.protocol),
            'status': str(self.status),
            'idn': str(self.idn),
            'additional': self.additional
        }


class DeviceManager:
    def __init__(self):
        self._device_template_list: List[Tuple[str, str, DeviceType, Device]] = []

    def register_device_template(self, identifier: str, name: str, device_type: DeviceType, device_instance: Device) -> None:
        self._device_template_list.append((identifier, name, device_type, device_instance))

    def idn_to_device_object(self, recv_msg: str, ip: str, port: int) -> Optional[DeviceTemplate]:
        filtered_iter = iter(filter(lambda dev_tuple: dev_tuple[0] in recv_msg, self._device_template_list))
        detected_device_tuple = next(filtered_iter, None)
        if detected_device_tuple:
            return DeviceTemplate(name=detected_device_tuple[1], idn=recv_msg.replace('\n', ''),
                                  port=f'{ip}:{port}', type=detected_device_tuple[2], protocol=DeviceProtocol.TCP_IP,
                                  status=DeviceStatus.ONLINE, additional=[{'key': 'Additional Info', 'value': "HALLO"}])


"""
        if 'Model 2636B' in recv_msg:
            return DeviceTemplate(name='Keithley 2636B SMU', idn=recv_msg.replace('\n', ''),
                                  port=f'{ip}:{port}', type=DeviceType.SMU, protocol=DeviceProtocol.TCP_IP,
                                  status=DeviceStatus.ONLINE,
                                  additional=[{'key': 'Additional Info', 'value': "HALLO"}])
        if 'Zync Ultrascale+ ' in recv_msg:
            return DeviceTemplate(name='Zync Ultrascale+ ZCU102', idn=recv_msg.replace('\n', ''),
                                  port=f'{ip}:{port}', type=DeviceType.FPGA, protocol=DeviceProtocol.TCP_IP,
                                  status=DeviceStatus.ONLINE,
                                  additional = [])
        else:
            return DeviceTemplate(name=recv_msg, idn=recv_msg.replace('\n', ''),
                                  port=f'{ip}:{port}', type=DeviceType.OTHER, protocol=DeviceProtocol.TCP_IP,
                                  status=DeviceStatus.ONLINE,
                                  additional = [])
                                  """


def input_str_to_device_type(identifier: str) -> DeviceType:
    if identifier.upper() == 'SMU':
        return DeviceType.SMU
    elif identifier.upper() == 'OSCILLOSCOPE':
        return DeviceType.OSCILLOSCOPE
    elif identifier.upper() == 'DC_POWERSUPPLY':
        return DeviceType.DC_POWER_SUPPLY
    elif identifier.upper() == 'SWITCH_MATRIX':
        return DeviceType.SWITCH_MATRIX
    elif identifier.upper() == 'CLIMATE_CHAMBER':
        return DeviceType.CLIMATE_CHAMBER
    elif identifier.upper() == 'NANOSEC_CONTAINER':
        return DeviceType.NANOSEC_CONTAINER
    elif identifier.upper() == 'GENERAL_CONTAINER':
        return DeviceType.GENERAL_CONTAINER
    elif identifier.upper() == 'FPGA':
        return DeviceType.FPGA
    elif identifier.upper() == 'MEMORY_CONTROLLER':
        return DeviceType.MEMORY_CONTROLLER
    return DeviceType.OTHER


def input_str_to_protocol(identifier: str) -> DeviceProtocol:
    if identifier.upper() == 'TCP_IP':
        return DeviceProtocol.TCP_IP
    if identifier.upper() == 'UART':
        return DeviceProtocol.UART
    if identifier.upper() == 'SPI':
        return DeviceProtocol.SPI
