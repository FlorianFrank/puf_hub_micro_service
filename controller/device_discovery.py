import socket
import threading
import time
from typing import Optional

from model.devices.device_list import DeviceList
from model.devices.device_template import DeviceTemplate, idn_to_device_object
from controller.utils import get_network_info, generate_ip_list

DEFAULT_TIMEOUT_IN_S = 2
IDENTIFICATION_MSG = b'*IDN?\n'
RET_BUFFER_SIZE = 256
DISCOVERY_INTERVAL = 20


class DeviceDiscovery:
    def __init__(self, logger):
        self._running = False
        self._main_thread = None
        self._logger = logger

    def _device_discovery_thread_function(self, interface: str, port: int, device_list: DeviceList):
        while self._running:
            ip_address, netmask, network = get_network_info(interface)

            if ip_address and network:
                self._logger.info(f"Identify NIC {interface} Ip {ip_address} Mask {netmask}")
                ip_list = generate_ip_list(network)
                self._logger.info(f"Start {len(ip_list)} discovery threads")

                list_discovery_threads = []

                for ip in ip_list:
                    list_discovery_threads.append(
                        threading.Thread(target=self._device_discovery_thread, args=(ip, port, device_list)))
                    list_discovery_threads[len(list_discovery_threads) - 1].start()

                self._logger.info(f"Join device discovery threads")
                while len(list_discovery_threads) >= 1:
                    list_discovery_threads.pop().join()
            device_list.validate_all()
            time.sleep(DISCOVERY_INTERVAL)

    def start_device_discovery(self, interface_name: str, port: int, device_list: DeviceList):
        self._running = True
        self._main_thread = threading.Thread(target=self._device_discovery_thread_function,
                                             args=(interface_name, port, device_list))
        self._main_thread.start()

    def stop_device_discovery(self):
        self._running = False
        self._main_thread.join()

    def is_discovery_running(self):
        return self._running

    def send_discover_msg(self, ip: str, port: int) -> Optional[DeviceTemplate]:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(DEFAULT_TIMEOUT_IN_S)
                s.connect((ip, port))
                s.sendall(IDENTIFICATION_MSG)
                recv_msg = s.recv(RET_BUFFER_SIZE)
                if len(recv_msg) > 0:
                    self._logger.info(f'Parse device info {recv_msg} at {ip}:{port}')
                    return idn_to_device_object(recv_msg=recv_msg.decode('utf-8'), ip=ip, port=port)
        except socket.timeout:
            # logging.info(f'No devices found at IP: {ip}')
            return None
        except Exception as e:
            if 'Connection refused' not in str(e):
                self._logger.error(f'Error occurred {e}')
            return None

        self._logger.info(f'No devices found at IP: {ip}')
        return None

    def _device_discovery_thread(self, ip: str, port: int, device_list: DeviceList):
        device = self.send_discover_msg(ip, port)
        if device is not None:
            if device_list.exists(device):
                self._logger.info(f"Update existing device {device}")
                device_list.update(device)
            else:
                self._logger.info(f"Add new device {device}")
                device_list.add(device)
