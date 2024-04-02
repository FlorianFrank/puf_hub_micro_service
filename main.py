import asyncio
import json

from commandline_handler import print_start_dialog, print_network_card_selection, print_app_config
from config_handler import load_app_config
from controller.device_discovery import DeviceDiscovery
from controller.test_scheduler import TestScheduler
from controller.utils import get_network_info
from heartbeat_monitor import HeartbeatMonitor
from interfaces.messaging_service.nats_interface.nats_messaging_service import NATSMessagingService
from logging_handler import logger
from messaging_service_callback_handler import MessagingServiceCallbackHandler
from messaging_service_config import get_topic_str, Topic
from model.devices.device_definitions import *
from model.devices.device_list import DeviceList
from model.devices.device_template import DeviceTemplate, input_str_to_device_type, input_str_to_protocol
from model.tests.test_queue import TestQueue


# from streaming_service import StreamingService


def create_device_template(app_config: dict, ip_address) -> DeviceList:
    d = DeviceTemplate(name=app_config['executor_name'],
                       idn=app_config['executor_type'],
                       type=input_str_to_device_type(app_config['executor_type']),
                       protocol=input_str_to_protocol(app_config['protocol']),
                       port=ip_address,
                       status=DeviceStatus.ONLINE,
                       additional=[])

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

    test_queue = TestQueue(logger)
    scheduler = TestScheduler(test_queue, logger, app_config['scheduler_time_interval'])
    container_device = device_list.get_first_element()

    callbackHandler = MessagingServiceCallbackHandler(logger, endpoint=container_device.port,
                                                      endpoint_name=container_device.name, test_scheduler=scheduler)
    await callbackHandler.init_test_scheduler()
    messaging_interface = NATSMessagingService(device_list, event_loop, logger, callbackHandler)

    await messaging_interface.setup_interface(
        params={'endpoint': container_device.port, 'endpoint_name': container_device.name})
    await messaging_interface.publish_topic(
        {'topic': get_topic_str(Topic.GET_DEVICES), 'data': json.dumps(device_list.return_device_dicts())})

    heartbeat_monitor = HeartbeatMonitor(logger, device_list=device_list, port=app_config['discovery_port'],
                                         heartbeat_interval=app_config['heartbeat_interval'],
                                         messaging_service=messaging_interface,
                                         event_loop=event_loop,
                                         send_continuously=True if app_config[
                                                                       'heartbeat_publish_continuously'].lower() == 'true' else False)
    heartbeat_monitor.start()

    if app_config['enable_device_discovery'] == 'true':
        device_discovery = DeviceDiscovery(logger, app_config['discovery_interval'], messaging_interface, event_loop)
        device_discovery.start_device_discovery(network_config=(ip, network),
                                                port=app_config['discovery_port'], device_list=device_list)
    # if app_config['enable_live_streaming'] == 'true':
    #   StreamingService(logger=logger, nats_interface=a).start_streaming_thread()


#    device_discovery.stop_device_discovery()


if __name__ == '__main__':
    event_loop = asyncio.new_event_loop()
    event_loop.run_until_complete(main(event_loop))
    event_loop.run_forever()
