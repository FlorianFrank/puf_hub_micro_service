import threading
import time

from model.tests.test_queue import TestQueue
from model.tests.test_collection import TestCollectionStatus


class TestScheduler:
    def __init__(self, test_queue: TestQueue, logger, scheduler_time_interval: int):
        """
        Initialize TestScheduler with a given TestQueue.

        :param test_queue: TestQueue instance.
        """
        self._test_queue = test_queue
        self._thread = None
        self._running = False
        self._logger = logger
        self._scheduler_time_interval = scheduler_time_interval

    def get_test_queue(self) -> TestQueue:
        """
        Get the associated TestQueue.

        :return: TestQueue instance.
        """
        return self._test_queue

    def _scheduler_thread_function(self):
        """
        Function to be executed by the scheduler thread.
        """
        while self._running:
            identifier, state, iteration = self._test_queue.get_test_state()
            self._logger.info(
                f'Retrieve state of running test (id: {identifier}, state: {state}, iteration: {iteration})')
            if state == TestCollectionStatus.ITERATION_FINISHED or state == TestCollectionStatus.TEST_IDLE \
                    or state == TestCollectionStatus.COLLECTION_FINISHED:
                self._logger.info('Schedule new test')
                self._test_queue.schedule_new_test()
            time.sleep(self._scheduler_time_interval)

    def run_test_scheduler(self):
        """
        Start the scheduler thread.
        return
        """
        self._running = True
        self._logger.info('Start Scheduler thread')
        self._thread = threading.Thread(target=self._scheduler_thread_function)
        self._thread.start()

    def stop_scheduler(self):
        """
        Stop the scheduler thread.
        """
        self._running = False
        if self._thread:
            self._thread.join()
            self._logger.info('Scheduler thread stopped')
