from enum import IntEnum


class Topic(IntEnum):
    GET_DEVICES = 0
    SCHEDULE_TEST = 1
    GET_TEST_STATUS = 2
    RETRIEVE_TEST_RESULTS = 3


TOPIC_DICT = ['get_devices', 'schedule_test', 'get_test_status', 'retrieve_test_results']


def get_topic_str(topic_identifier: Topic):
    return TOPIC_DICT[topic_identifier]

