import asyncio
import json
import logging

import nats

from JSONMsgBuilder import JSONMsgBuilder
from execution.OutputCharTest import execute_transfer_characteristic
from generic.error_msg import ErrorMsg, ErrorCode
from interfaces.nats.nats_config \
    import Topic, get_topic_str
from interfaces.puf_management_interface import PUFManagementInterface
from model.device import Device


class NATSInterface(PUFManagementInterface):

    def __init__(self):
        super().__init__()
        self.nats_handle = None
        self._endpoint_name = 'Undefined'
        self._topic_list = dict()
        self._endpoint = None
        self.inbox = None

    async def initialize(self, params: list) -> ErrorMsg:
        self._endpoint = params[0]
        self._endpoint_name = params[1]

        ret = await self.connect()
        if ret.is_error():
            return ret

        ret = await self.subscribe_topics()
        if ret.is_error():
            return ret

        self.inbox = self.nats_handle.new_inbox()
        logging.info('New Mailbox registered')

        return ErrorMsg()

    async def get_device_info(self, params: list) -> ErrorMsg:
        # TODO automatically

        d = Device(name=self._endpoint_name,
                   idn=self._endpoint_name,
                   type='NanoSEC Container',
                   protocol='TCP/NATS',
                   port=self._endpoint,
                   status='online')

        d2 = Device(name='NanoSec Test Coordinator',
                    idn='Test container ID 1',
                    type='Container',
                    protocol='TCP/NATS',
                    port='132.231.14.120',
                    status='online')

        logging.info(f"Publish topic {get_topic_str(Topic.GET_DEVICES)}")
        await self.publish_topic(
            {'topic': get_topic_str(Topic.GET_DEVICES), 'data': json.dumps([d.as_dict(), d2.as_dict()])})
        return ErrorMsg()

    def schedule_test(self, params: list) -> ErrorMsg:
        pass

    def get_test_status(self, params: list) -> ErrorMsg:
        pass

    def retrieve_test_result(self, params: list) -> ErrorMsg:
        pass

    async def connect(self) -> ErrorMsg:
        self.nats_handle = await nats.connect('nats://' + self._endpoint, error_cb=self.error_cb,
                                              reconnected_cb=self.reconnect_cb,
                                              disconnected_cb=self.disconnected_cb, closed_cb=self.closed_cb)
        logging.info('Connected to nuts broker {}'.format('nats://' + self._endpoint))
        if not self.nats_handle:
            return ErrorMsg(ErrorCode.CUSTOM_ERROR)
        return ErrorMsg()

    async def subscribe_topics(self) -> ErrorMsg:

        self._topic_list.update({get_topic_str(Topic.GET_DEVICES): self.get_devices_cb})
        self._topic_list.update({get_topic_str(Topic.SCHEDULE_TEST): self.schedule_test_cb})
        self._topic_list.update({get_topic_str(Topic.GET_TEST_STATUS): self.get_test_status_cb})
        self._topic_list.update({get_topic_str(Topic.RETRIEVE_TEST_RESULTS): self.retrieve_test_results_cb})

        for topic in self._topic_list.keys():
            await self.nats_handle.subscribe(topic, cb=self._topic_list[topic])
        return ErrorMsg()

    async def publish_topic(self, publish_obj: dict) -> ErrorMsg:
        await self.nats_handle.publish(publish_obj['topic'], publish_obj['data'].encode('utf-8'), reply=self.inbox)
        return ErrorMsg()

    async def handle_schedule_test(self, msg):
        ret_dict = json.loads(msg.data)
        logging.info('Receive device topic ({})'.format(ret_dict))
        await msg.respond(b'OK')

    async def disconnected_cb(self):
        logging.warning('Receive disconnected callback')

    async def error_cb(self, e):
        logging.error('Receive error callback ({})'.format(e))

    async def closed_cb(self):
        logging.warning('Receive closed callback')
        pass

    async def reconnect_cb(self):
        logging.warning('Receive reconnect callback')
        pass

    async def get_devices_cb(self, msg):
        pass

    async def schedule_test_cb(self, msg):
        parsed_json_list = json.loads(msg.data)

        if (parsed_json_list['deviceData']['name'] == self._endpoint_name and
                parsed_json_list['deviceData']['port'] == self._endpoint):
            test_type = parsed_json_list['testData']['testType']
            if test_type == 'Transfer Characteristic':
                execute_transfer_characteristic(config=parsed_json_list['testData'])
            elif test_type == 'Output Characteristic':
                print("Output Characteristic")
            elif test_type == 'Gate Current':
                print("Gate Current")

    async def get_test_status_cb(self, msg):
        pass

    async def retrieve_test_results_cb(self, msg):
        pass
