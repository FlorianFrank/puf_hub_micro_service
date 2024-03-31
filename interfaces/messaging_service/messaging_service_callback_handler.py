import json
import logging

from messaging_service_config import get_topic_str, Topic
from model.tests.test_collection import TestCollection
from test_scheduler import TestScheduler


class MessagingServiceCallbackHandler:
    """
    This class implements all callbacks to react on the topics.
    GET_DEVICES, SCHEDULE_TEST, GET_TEST_STATUS, RETRIEVE_TEST_RESULTS
    """

    def __init__(self, logger: logging.Logger, endpoint: str, endpoint_name: str, test_scheduler: TestScheduler):
        self._logger = logger
        self._endpoint = endpoint
        self._endpoint_name = endpoint_name
        self._test_scheduler = test_scheduler

    def init_test_scheduler(self):
        self._test_scheduler.run_test_scheduler()

    def get_devices_callback(self, msg):
        self._logger.info(f"Receive message {msg} on get_devices_callback")

    def schedule_test_callback(self, msg):
        self._logger.info(f"Receive message {msg} on schedule_test_callback")

    def get_test_status_callback(self, msg):
        self._logger.info(f"Receive message {msg} on get_test_status_callback")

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

    async def retrieve_test_results_callback(self, msg):
        self._logger.info(f"Receive message {msg} on retrieve_test_results_cb")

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
            self._test_scheduler.get_test_queue().add_tests(parsed_json_list['id'], t, 0, self._logger)

        await msg.respond(b'OK')
