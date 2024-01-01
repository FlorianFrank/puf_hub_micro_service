import logging
from abc import ABC, abstractmethod

from generic.error_msg import ErrorMsg


class PUFManagementInterface(ABC):

    @abstractmethod
    def initialize(self, params: list) -> ErrorMsg:
        pass

    @abstractmethod
    def get_device_info(self, params: list) -> ErrorMsg:
        pass

    @abstractmethod
    def schedule_test(self, params: list) -> ErrorMsg:
        pass

    @abstractmethod
    def get_test_status(self, params: list) -> ErrorMsg:
        pass

    @abstractmethod
    def retrieve_test_result(self, params: list) -> ErrorMsg:
        pass
