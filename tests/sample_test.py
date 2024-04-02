import logging
import time
from abc import ABC
from typing import Optional

from Config import Config
from Result import Result
from Test import Test, TestStatus
from test_data.sample_result import SampleResult


class SampleTest(Test, ABC):
    """
    A sample test that waits for a specified number of seconds and increments a progress counter.
    """
    def __init__(self, logger: logging.Logger, sleep_time: float, config: Optional[Config]):
        super().__init__(config, True)
        self._sleep_time = sleep_time
        self._logger = logger

    def configure(self, configs: list) -> None:
        self._logger.info("SampleTest: Running configure() phase")
        pass

    def start_test(self) -> None:
        self._logger.info("SampleTest: Running start_test() phase")
        super().start_test()

    def init(self) -> None:
        self._logger.info("SampleTest: Executing init() phase")
        super().init()
        self._init_progress(length=100)
        pass

    def execute(self, thread_param) -> None:
        self._logger.info("SampleTest: Executing execute() phase")
        super().execute(thread_param)

    def run(self, repeated=False, stop_condition=None) -> None:
        super(SampleTest, self).run(repeated, stop_condition)
        for index, _ in enumerate(range(100)):
            self._progress()
            time.sleep(self._sleep_time)

    def done(self) -> None:
        self._logger.info("SampleTest: Executing done() phase")
        super().done()

    def fetch_result(self) -> Result:
        self._logger.info("SampleTest: Running fetch_result() phase")
        return SampleResult()

    def get_test_status(self) -> TestStatus:
        self._logger.info("SampleTest: Running get_test_status() phase")
        return self.status
