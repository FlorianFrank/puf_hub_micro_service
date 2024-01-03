import asyncio
import json
import threading
import time

import nats

from model.devices.device_list import DeviceList
from controller.test_scheduler import TestScheduler
from generic.error_msg import ErrorMsg, ErrorCode
from interfaces.nats.nats_config \
    import Topic, get_topic_str
from interfaces.puf_management_interface import PUFManagementInterface
from model.test_collection import TestCollection

MONITOR_INTERVAL = 5


class NATSInterface(PUFManagementInterface):

    def __init__(self, test_scheduler: TestScheduler, device_list: DeviceList, event_loop, logger):
        super().__init__()
        self._nats_handle = None
        self._endpoint_name = ''
        self._topic_list = dict()
        self._endpoint = None
        self.inbox = None
        self._test_scheduler = test_scheduler
        self._device_list = device_list
        self._event_loop = event_loop
        self._logger = logger
        self._monitor_device_list_th = None
        self._monitor_device_list_th_running = False

    async def initialize(self, params: list) -> ErrorMsg:
        """
        This function initializes the endpoint. Establishes a connection and subscribes to the
        specified topics.
        """
        self._logger.info('Initialize NATS handler')
        self._endpoint = params[0]
        self._endpoint_name = params[1]

        ret = await self.connect()
        if ret.is_error():
            return ret

        ret = await self.subscribe_topics()
        if ret.is_error():
            return ret

        await self._start_monitor_device_list_th()

        self._test_scheduler.run_test_scheduler()

        self.inbox = self._nats_handle.new_inbox()
        self._logger.info('New Mailbox registered')

        return ErrorMsg()

    def deinitialize(self):
        self._stop_monitor_device_list_th()
        self._logger.info('Disconnect NATS connection')
        self._nats_handle.drain()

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
            Topic.GET_DEVICES: self.get_devices_cb,
            Topic.SCHEDULE_TEST: self.schedule_test_cb,
            Topic.GET_TEST_STATUS: self.get_test_status_cb,
            Topic.RETRIEVE_TEST_RESULTS: self.retrieve_test_results_cb
        })

        for topic, callback in self._topic_list.items():
            self._logger.info(f'Subscribe to topic {topic.name}')
            await self._nats_handle.subscribe(get_topic_str(topic), cb=callback)

        return ErrorMsg()

    async def publish_topic(self, publish_obj: dict) -> ErrorMsg:
        try:
            self._logger.info('Publish to topic {}:{}'.format(publish_obj['topic'], publish_obj['data']))
            await self._nats_handle.publish(publish_obj['topic'], publish_obj['data'].encode('utf-8'), reply=self.inbox)
            return ErrorMsg()
        except Exception as e:
            self._logger.error(f'Error publishing message to NATS: {e}')
            return ErrorMsg(ErrorCode.CUSTOM_ERROR)

    def _monitor_devices_list(self):
        while self._monitor_device_list_th_running:
            if self._device_list.has_changed():
                self._logger.info('Change in devices list identified')
                self.get_device_info(['no_arg'])
            time.sleep(MONITOR_INTERVAL)

    async def _start_monitor_device_list_th(self):
        self._logger.info('Start monitoring thread')
        self._monitor_device_list_th_running = True
        self._monitor_device_list_th = threading.Thread(target=self._monitor_devices_list)
        self._monitor_device_list_th.start()

    def _stop_monitor_device_list_th(self):
        self._logger.info('Stop monitoring thread')
        self._monitor_device_list_th_running = False
        self._monitor_device_list_th.join()

    def get_device_info(self, params: list) -> ErrorMsg:
        self._logger.info(f"Publish topic {get_topic_str(Topic.GET_DEVICES)}")
        coroutine = self.publish_topic(
            {'topic': get_topic_str(Topic.GET_DEVICES), 'data': json.dumps(self._device_list.return_device_dicts())})
        asyncio.run_coroutine_threadsafe(coroutine, self._event_loop).result()
        return ErrorMsg()

    def schedule_test(self, params: list) -> ErrorMsg:
        pass

    def get_test_status(self, params: list) -> ErrorMsg:
        pass

    def retrieve_test_result(self, params: list) -> ErrorMsg:
        pass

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

    async def get_devices_cb(self, msg):
        pass

    async def schedule_test_cb(self, msg):
        self._logger.info('Schedule test callback called')
        parsed_json_list = json.loads(msg.data)

        if (parsed_json_list['deviceData']['name'] == self._endpoint_name and
                parsed_json_list['deviceData']['port'] == self._endpoint):
            test_type = parsed_json_list['testData']['testType']

            # TODO make this block generic
            if test_type == 'Transfer Characteristic':
                pass
            elif test_type == 'Output Characteristic':
                pass
            elif test_type == 'Gate Current':
                pass
            else:
                self._logger.warning(f'Test type {test_type} unknown!')

            self._logger.info(f"Add new Test of type {test_type} Test to waiting queue")
            iterations = parsed_json_list['testData']['iterations']
            t = TestCollection(iterations=iterations)
            self._test_scheduler.get_test_queue().add_tests(parsed_json_list['id'], t, 0)

        await msg.respond(b'OK')

    async def get_test_status_cb(self, msg):
        self._logger.info('Get test status callback called')

        test_id, state, iteration = self._test_scheduler.get_test_queue().get_test_state()
        waiting_tests = self._test_scheduler.get_test_queue().get_waiting_test_ids()
        finished_tests = self._test_scheduler.get_test_queue().get_finished_test_ids()

        ret_dict = {'waiting': waiting_tests,
                    'running': [{'id': test_id, 'status': state, 'iteration': iteration}] if test_id != -1 else [],
                    'finished': finished_tests}
        await msg.respond(b'OK')

        publish_json = {
            'topic': get_topic_str(Topic.TEST_STATUS), 'data': json.dumps(ret_dict)}
        self._logger.info(f'Publish {publish_json}')
        await self.publish_topic(publish_json)

    async def retrieve_test_results_cb(self, msg):
        pass
