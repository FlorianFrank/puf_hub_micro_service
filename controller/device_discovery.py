import asyncio
import json
import logging
import socket
import threading
import time
from ipaddress import IPv4Network
from typing import Optional

from controller.utils import generate_ip_list_from_network
from messaging_service_base import MessagingServiceBase
from messaging_service_config import get_topic_str, Topic
from model.devices.device_list import DeviceList
from model.devices.device_template import DeviceTemplate

DEFAULT_TIMEOUT_IN_S = 2
IDENTIFICATION_MSG = b'*IDN?\n'
RET_BUFFER_SIZE = 256


class DeviceDiscovery:
    def __init__(self, logger, discovery_interval: int, backend_interface: MessagingServiceBase, event_loop):
        self._running = False
        self._main_thread = None
        self._logger = logger
        self._discovery_interval = discovery_interval
        self._backend_interface = backend_interface
        self._event_loop = event_loop

    def _device_discovery_thread_function(self, ip_address: str, network: IPv4Network, port: int,
                                          device_list: DeviceList):
        """
             Function to perform device discovery on a separate thread.
             """
        while self._running:
            if ip_address and network:
                ip_list = generate_ip_list_from_network(network)

                # Remove IPs of devices already in the list to avoid duplicate discovery
                for device in device_list.return_device_dicts():
                    if device['protocol'] == 'tcp_ip' and 'container' not in device['type']:
                        ip_list.remove(device['port'].split(':')[0])

                self._logger.info(f"Starting {len(ip_list)} discovery threads")

                list_discovery_threads = []

                for ip in ip_list:
                    list_discovery_threads.append(
                        threading.Thread(target=self._device_discovery_thread, args=(ip, port, device_list)))
                    list_discovery_threads[len(list_discovery_threads) - 1].start()

                self._logger.info(f"Joining device discovery threads")
                while len(list_discovery_threads) >= 1:
                    list_discovery_threads.pop().join()
            time.sleep(self._discovery_interval)

    def start_device_discovery(self, network_config, port: int, device_list: DeviceList):
        """
        Start the device discovery process.
        """
        self._logger.info("Start device discovery")
        self._running = True
        self._main_thread = threading.Thread(target=self._device_discovery_thread_function,
                                             args=(*network_config, port, device_list))
        self._main_thread.start()

    def stop_device_discovery(self):
        """
        Stop the device discovery process.
        """
        self._running = False
        self._main_thread.join()

    def is_discovery_running(self):
        return self._running

    @staticmethod
    def send_discover_msg(logger: logging.Logger, ip: str, port: int, device_list: DeviceList) \
            -> Optional[DeviceTemplate]:
        """
        Send discovery message to a device and parse the response.
        """
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(DEFAULT_TIMEOUT_IN_S)
                s.connect((ip, port))
                s.sendall(IDENTIFICATION_MSG)
                recv_msg = s.recv(RET_BUFFER_SIZE)

                if len(recv_msg) > 0:
                    logger.info(f'Parse device info {recv_msg} at {ip}:{port}')
                    return device_list.idn_to_device_object(recv_msg=recv_msg.decode('utf-8'), ip=ip, port=port)
        except socket.timeout:
            #logging.info(f'No devices found at IP: {ip}')
            return None
        except Exception as e:
            if 'Connection refused' not in str(e):
                logger.error(f'Error occurred {e}')
            return None

        logger.info(f'No devices found at IP: {ip}')
        return None

    def _device_discovery_thread(self, ip: str, port: int, device_list: DeviceList):
        """
        Thread function for individual device discovery.
        """
        device = DeviceDiscovery.send_discover_msg(self._logger, ip, port, device_list)
        if device is not None:
            if not device_list.device_exists(device):
                self._logger.info(f"Add new device {device}")
                device_list.add(device)
                coroutine = self._backend_interface.publish_topic(
                    {'topic': get_topic_str(Topic.GET_DEVICES), 'data': json.dumps(device_list.return_device_dicts())})
                asyncio.run_coroutine_threadsafe(coroutine, self._event_loop).result()
