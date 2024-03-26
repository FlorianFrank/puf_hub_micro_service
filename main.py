import asyncio

from commandline_handler import print_start_dialog, print_network_card_selection, print_app_config
from config_handler import load_app_config
from controller.device_discovery import DeviceDiscovery
from controller.test_scheduler import TestScheduler
from controller.utils import get_network_info
from interfaces.nats.nats_interface import NATSInterface
from logging_handler import logger
from model.devices.device_definitions import *
from model.devices.device_list import DeviceList
from model.devices.device_template import DeviceTemplate, input_str_to_device_type, input_str_to_protocol
from model.tests.test_queue import TestQueue
from streaming_service import StreamingService


def create_device_template(app_config: dict, ip_address) -> DeviceList:
    d = DeviceTemplate(name=app_config['executor_name'],
                       idn=app_config['executor_type'],
                       type=input_str_to_device_type(app_config['executor_type']),
                       protocol=input_str_to_protocol(app_config['protocol']),
                       port=ip_address,
                       status=DeviceStatus.ONLINE)

    device_list = DeviceList()
    device_list.add(d)
    return device_list


async def main(event_loop):
    # Load configuration json
    app_config = load_app_config()

    # Command line dialog dialog.
    print_start_dialog()
    print_app_config(app_config)
    network_card = print_network_card_selection()

    # Get network properties of selected network card
    ip, netmask, network = get_network_info(network_card)

    device_list = create_device_template(app_config, ip)

    if app_config['enable_device_discovery'] == 'true':
        device_discovery = DeviceDiscovery(logger)
        device_discovery.start_device_discovery(network_config=(ip, netmask, network),
                                                port=app_config['discovery_port'], device_list=device_list)

    test_queue = TestQueue(logger)
    scheduler = TestScheduler(test_queue, logger)
    a = NATSInterface(scheduler, device_list, event_loop, logger)
    container_device = device_list.get_first_element()
    await a.initialize(params=[container_device.port, container_device.name])

    if app_config['enable_live_streaming'] == 'true':
        StreamingService(logger=logger, nats_interface=a).start_streaming_thread()


#    device_discovery.stop_device_discovery()


if __name__ == '__main__':
    event_loop = asyncio.new_event_loop()
    event_loop.run_until_complete(main(event_loop))
    event_loop.run_forever()
