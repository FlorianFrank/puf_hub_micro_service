from tests.test_collection import TestCollection


class TestQueue:
    def __init__(self, logger):
        """
        Initialize TestQueue instance.

        Parameters:
        - logger: Logger object for logging messages.
        """
        self._running_test = None
        self._test_queue_waiting = []
        self._test_queue_done = []
        self._iteration_per_id = []
        self._logger = logger

    def add_tests(self, identifier: int, test: TestCollection, iteration: int):
        """
        Add tests to the waiting queue.

        Parameters:
        - identifier: Unique identifier for the test.
        - test: TestCollection object representing the test.
        - iteration: Number of iterations for the test.
        """
        self._test_queue_waiting.append((identifier, test, iteration))

    def set_iteration_per_id(self, identifier: int, iterations: int):
        """
        Set the number of iterations for a specific test collection.

        Parameters:
        - identifier: Unique identifier for the test.
        - iterations: Number of iterations for the test.
        """
        self._iteration_per_id.append([identifier, iterations])

    def get_iteration_per_id(self):
        """
        Get the list of test collection identifiers and their corresponding iterations.

        Returns:
        - List of test identifiers and their iterations.
        """
        return self._iteration_per_id

    def schedule_new_test(self) -> bool:
        """
        Schedule a new test if current test is stopped or no running test is set.

        Returns:
        - True if a new test is scheduled, False otherwise.
        """
        state = ''
        if self._running_test is not None:
            _, state, _ = self.get_test_state()

        if len(self._test_queue_waiting) == 0:
            if self._running_test and 'STOPPED' in state:
                self._test_queue_done.append(self._running_test)
                self._running_test = None
            return False
        self._logger.info('Call schedule_new_test')

        if self._running_test is None or 'STOPPED' in state:
            if self._running_test:
                self._test_queue_done.append(self._running_test)
            self._running_test = self._test_queue_waiting.pop()
            self._running_test[1].start_test()
            return True
        else:
            return False

    def get_test_state(self) -> tuple[int, str, int]:
        """
        Get the state of the currently running test.

        Returns:
        - Tuple containing test identifier, status, and iteration.
        """
        if not self._running_test:
            return -1, 'STOPPED', 0
        return self._running_test[0], str(self._running_test[1].get_test_status()).split('.')[1], self._running_test[
            1].get_iteration()

    def get_waiting_test_ids(self) -> list[{int, str, int}]:
        """
        Get the list of waiting test identifiers with their status and iteration.

        Returns:
        - List of dictionaries containing test identifiers, status, and iteration.
        """
        return [{'id': i[0], 'status': str(i[1].get_test_status()).split('.')[1], 'iteration': i[1].get_iteration()} for
                i in self._test_queue_waiting]

    def get_finished_test_ids(self) -> list[{int, str, int}]:
        """
        Get the list of finished test identifiers with their status and iteration.

        Returns:
        - List of dictionaries containing test identifiers, status, and iteration.
        """
        return [{'id': i[0], 'status': str(i[1].get_test_status()).split('.')[1], 'iteration': i[1].get_iteration()} for
                i in self._test_queue_done]
