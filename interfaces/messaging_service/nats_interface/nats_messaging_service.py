import json

import nats

from controller.test_scheduler import TestScheduler
from generic.error_msg import ErrorMsg, ErrorCode

from messaging_service_base import MessagingServiceBase
from messaging_service_callback_handler import MessagingServiceCallbackHandler
from messaging_service_config import Topic, get_topic_str
from model.devices.device_list import DeviceList
from model.tests.test_collection import TestCollection


class NATSMessagingService(MessagingServiceBase):

    def __init__(self, device_list: DeviceList, event_loop, logger,
                 callback_handler: MessagingServiceCallbackHandler):
        super().__init__(device_list, event_loop, logger, callback_handler)
        self._nats_handle = None
        self._endpoint_name = ''
        self._topic_list = dict()
        self._endpoint = None
        self.inbox = None

        self._monitor_device_list_th = None
        self._monitor_device_list_th_running = False

    async def setup_interface(self, params: dict):
        await super().setup_interface(params)

        # await self._start_monitor_device_list_th()

        self.inbox = self._nats_handle.new_inbox()
        self._logger.info('New Mailbox registered')

        return ErrorMsg()

    def initialize(self, params: dict) -> ErrorMsg:
        """
        This function initializes the endpoint. Establishes a connection and subscribes to the
        specified topics.
        """
        self._logger.info(f'Initialize NATS handler with parameters {params}')

        if 'endpoint' not in params or 'endpoint_name' not in params:
            return ErrorMsg(ErrorCode.INVALID_ARGUMENT, 'endpoint or endpoint_name not defined')

        self._endpoint = params['endpoint']
        self._endpoint_name = params['endpoint_name']
        return ErrorMsg()

    def de_initialize(self) -> ErrorMsg:
        self._logger.info('Disconnect NATS connection')
        self._nats_handle.drain()
        return ErrorMsg()

    async def connect(self) -> ErrorMsg:
        self._logger.info('Establish connection to nuts broker {}'.format('nats://' + self._endpoint))
        self._nats_handle = await nats.connect('nats://' + self._endpoint, error_cb=self.error_cb,
                                               reconnected_cb=self.reconnect_cb,
                                               disconnected_cb=self.disconnected_cb, closed_cb=self.closed_cb)
        self._logger.info('Connected to nuts broker {}'.format('nats://' + self._endpoint))
        if not self._nats_handle:
            self._logger.error(
                'Connected to nuts broker {} could not be established'.format('nats://' + self._endpoint))
            return ErrorMsg(ErrorCode.CUSTOM_ERROR)
        return ErrorMsg()

    async def subscribe_topics(self) -> ErrorMsg:
        self._topic_list.update({
            Topic.GET_DEVICES: self._callback_handler.get_devices_callback,
            Topic.SCHEDULE_TEST: self._callback_handler.schedule_test_callback,
            Topic.GET_TEST_STATUS: self._callback_handler.get_test_status_callback,
            Topic.RETRIEVE_TEST_RESULTS: self._callback_handler.retrieve_test_results_callback
        })

        for topic, callback in self._topic_list.items():
            self._logger.info(f'Subscribe to topic {topic.name}')
            await self._nats_handle.subscribe(get_topic_str(topic), cb=callback)

        return ErrorMsg()

    async def publish_topic(self, data: dict) -> ErrorMsg:
        try:
            self._logger.info('Publish to topic {}:{}'.format(data['topic'], data['data']))
            await self._nats_handle.publish(data['topic'], data['data'].encode('utf-8'), reply=self.inbox)
            return ErrorMsg()
        except Exception as e:
            self._logger.error(f'Error publishing message to NATS: {e}')
            return ErrorMsg(ErrorCode.CUSTOM_ERROR)

    async def disconnected_cb(self):
        self._logger.warning('Receive disconnected callback')

    async def error_cb(self, e):
        self._logger.error('Receive error callback ({})'.format(e))

    async def closed_cb(self):
        self._logger.warning('Receive closed callback')
        pass

    async def reconnect_cb(self):
        self._logger.warning('Receive reconnect callback')
        pass
