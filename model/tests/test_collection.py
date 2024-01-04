import logging
import time
from enum import Enum

from Config import Config
from Test import Test, TestStatus
from results.Result import Result

time.time()


class TestCollectionStatus(Enum):
    TEST_RUNNING = 1
    ITERATION_FINISHED = 2
    COLLECTION_FINISHED = 3
    TEST_IDLE = 4
    TEST_INIT = 5
    TEST_FAILED = 6
    NONE = 7


class TestCollection:

    def __init__(self, identifier: int, test_instance: Test, logger: logging.Logger, iterations: int = 1):
        self._identifier: int = identifier
        self._nr_iterations: int = iterations
        self._current_iteration: int = 0
        self._logger: logging.Logger = logger
        self._test_template: Test = test_instance

    def get_iteration(self) -> int:
        return self._current_iteration

    def fetch_result(self) -> Result:
        pass

    def run_next(self):
        if self._current_iteration < self._nr_iterations:
            self._logger.info(f'Initialize test iteration {self._current_iteration}')
            self._test_template.init()
            self._logger.info(f'Run test')
            self._test_template.execute(None)
            self._current_iteration += 1
        else:
            self._logger.warning('Maximum number of iterations reached')

    def get_status_of_current_test(self) -> TestStatus:
        return self._test_template.get_test_status()

    def get_collection_status(self) -> TestCollectionStatus:
        if self._test_template.get_test_status() == TestStatus.STOPPED:
            if self._current_iteration == self._nr_iterations:
                return TestCollectionStatus.COLLECTION_FINISHED
            if self._current_iteration < self._nr_iterations:
                return TestCollectionStatus.ITERATION_FINISHED
        elif self._test_template.get_test_status() == TestStatus.RUNNING:
            return TestCollectionStatus.TEST_RUNNING
        elif self._test_template.get_test_status() == TestStatus.IDLE:
            return TestCollectionStatus.TEST_IDLE
        elif self._test_template.get_test_status() == TestStatus.INIT:
            return TestCollectionStatus.TEST_INIT
        elif self._test_template.get_test_status() == TestStatus.FAILED:
            return TestCollectionStatus.TEST_FAILED

    def get_nr_iterations(self) -> int:
        return self._nr_iterations

    def get_current_iteration(self) -> int:
        return self._current_iteration

    def get_identifier(self) -> int:
        return self._identifier
