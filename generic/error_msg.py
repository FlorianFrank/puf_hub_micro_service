from enum import Enum


class ErrorCode(Enum):
    NO_ERROR = 1
    CUSTOM_ERROR = 2


class ErrorMsg:

    def __init__(self):
        self._status = ErrorCode.NO_ERROR
        self._message = ''

    def __int__(self, *args):
        self._status = ErrorCode.NO_ERROR
        self._message = ''
        if len(args) == 1:
            self._status = args[0]
            self._message = ''
        if len(args) == 2:
            self._status = args[0]
            self._message = args[1]

    def is_error(self):
        if self._message != ErrorCode.NO_ERROR:
            return False
        return True
