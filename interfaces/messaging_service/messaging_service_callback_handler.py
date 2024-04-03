import json
import logging

from messaging_service_config import get_topic_str, Topic
from model.tests.test_collection import TestCollection
from test_parser import TestParser
from test_scheduler import TestScheduler


class MessagingServiceCallbackHandler:
    """
    This class implements all callbacks to react on the topics.
    GET_DEVICES, SCHEDULE_TEST, GET_TEST_STATUS, RETRIEVE_TEST_RESULTS
    """

    def __init__(self, logger: logging.Logger, endpoint: str, endpoint_name: str, test_scheduler: TestScheduler,
                 test_parser: TestParser):
        self._logger = logger
        self._endpoint = endpoint
        self._endpoint_name = endpoint_name
        self._test_scheduler = test_scheduler
        self._messaging_service = None
        self._test_parser = test_parser

    def set_messaging_service(self, messaging_service):
        self._messaging_service = messaging_service

    async def init_test_scheduler(self):
        self._test_scheduler.run_test_scheduler()

    async def get_devices_callback(self, msg):
        self._logger.info(f"Receive message {msg} on get_devices_callback")

    async def schedule_test_callback(self, msg):
        self._logger.info(f"Receive message {msg} on schedule_test_callback")
        parsed_json_list = json.loads(msg.data)

        if (parsed_json_list['deviceData']['name'] == self._endpoint_name and
                parsed_json_list['deviceData']['port'] == self._endpoint):
            test_type = parsed_json_list['testData']['testType']

            test_instance = self._test_parser.get_test_type(test_type)
            if test_instance is None:
                self._logger.error(f"Error test type {test_type} not found")
                await msg.respond(b'ERROR')
                return None

            self._logger.info(f"Add new Test of type {test_type} Test to waiting queue")
            iterations = parsed_json_list['testData']['iterations']

            # Parse config from json
            test_collection = TestCollection(identifier=parsed_json_list['instanceID'], logger=self._logger,
                                             iterations=iterations,
                                             test_instance=test_instance(config=parsed_json_list['testData']))
            self._test_scheduler.get_test_queue().add_test_collection(test_collection)

        await msg.respond(b'OK')

    async def get_test_status_callback(self, msg):
        self._logger.info(f"Receive message {msg} on get_test_status_callback")
        parsed_msg = json.loads(msg.data.decode())['payload']

        def filter_instance_ids(test_list: list[dict], instance_ids: list[int]) -> list[dict]:
            ret_list = []
            for elem in test_list:
                if elem['id'] in instance_ids:
                    ret_list.append(elem)
            return ret_list

        running_tests = filter_instance_ids(self._test_scheduler.get_test_queue().get_running_tests_ids(),
                                            parsed_msg['instance_ids'])
        waiting_tests = filter_instance_ids(self._test_scheduler.get_test_queue().get_waiting_test_ids(),
                                            parsed_msg['instance_ids'])
        finished_tests = filter_instance_ids(self._test_scheduler.get_test_queue().get_finished_test_ids(),
                                             parsed_msg['instance_ids'])

        ret_dict = {'waiting': waiting_tests,
                    'running': running_tests,
                    'finished': finished_tests}
        publish_json = {
            'topic': get_topic_str(Topic.TEST_STATUS), 'data': json.dumps(ret_dict)}
        self._logger.info(f'Publish {publish_json}')
        await self._messaging_service.publish_topic(publish_json)

        await msg.respond(b'OK')

    async def retrieve_test_results_callback(self, msg):
        self._logger.info(f"Receive message {msg} on retrieve_test_results_cb")
