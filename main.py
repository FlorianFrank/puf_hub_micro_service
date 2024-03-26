import asyncio
import sys

from app_config import DISCOVERY_PORT
from commandline_handler import print_start_dialog, print_network_card_selection
from controller.device_discovery import DeviceDiscovery
from controller.test_scheduler import TestScheduler
from controller.utils import get_network_info
from interfaces.nats.nats_interface import NATSInterface
from logging_handler import logger
from model.devices.device_definitions import *
from model.devices.device_list import DeviceList
from model.devices.device_template import DeviceTemplate
from model.tests.test_queue import TestQueue
from streaming_service import StreamingService

sys.path.append("/Pfad/zum/Verzeichnis/mit/py_instrument_control_lib")


async def main(event_loop):
    print_start_dialog()
    network_card = print_network_card_selection()

    ip, netmask, network = get_network_info(network_card)


    d = DeviceTemplate(name='NANOSEC MicroService',
                       idn='NANOSEC MicroService',
                       type=DeviceType.NANOSEC_CONTAINER,
                       protocol=DeviceProtocol.TCP_IP,
                       port=ip,
                       status=DeviceStatus.ONLINE)

    device_list = DeviceList()
    device_list.add(d)

    device_discovery = DeviceDiscovery(logger)
    device_discovery.start_device_discovery(network_config=(ip, netmask, network), port=DISCOVERY_PORT, device_list=device_list)

    test_queue = TestQueue(logger)
    scheduler = TestScheduler(test_queue, logger)
    a = NATSInterface(scheduler, device_list, event_loop, logger)
    await a.initialize(params=[d.port, d.name])

    StreamingService(logger=logger, nats_interface=a).start_streaming_thread()


#    device_discovery.stop_device_discovery()


if __name__ == '__main__':
    event_loop = asyncio.new_event_loop()
    event_loop.run_until_complete(main(event_loop))
    event_loop.run_forever()
