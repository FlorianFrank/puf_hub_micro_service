import logging
import random
import threading
import time

"""
from DeviceConfigs import TCPDeviceConfig
from nats_handler import MessagingServiceBase


# from py_instrument_control_lib.py_instrument_control_lib.device_types.SMU import Unit, SMUChannel
# from py_instrument_control_lib.py_instrument_control_lib.devices.KEI2600 import KEI2600


class StreamingService:

    def __init__(self, logger: logging.Logger, nats_interface: MessagingServiceBase):
        self._thread: threading.Thread = threading.Thread(target=StreamingService.streaming_thread_function,
                                                          args=(self,))
        self._nats_interface = nats_interface
        self._logger = logger

    @staticmethod
    def streaming_thread_function(self):
        # config = TCPDeviceConfig(ip='132.231.14.105', port=5025)
        # smu = KEI2600(config)

        # smu.connect()

        while (10):
            self._logger.info('Publish data')

            #  measureA = smu.measure(Unit.VOLTAGE, SMUChannel.CHANNEL_A)
            # measureB = smu.measure(Unit.VOLTAGE, SMUChannel.CHANNEL_B)

            self._nats_interface.publish_streaming_data({'data': [[random.randint(0, 1000) for _ in range(1)], [random.randint(0, 1000) for _ in range(1)],
                                                                  [random.randint(0, 1000) for _ in range(1)], [random.randint(0, 1000) for _ in range(1)]]})
            time.sleep(1)

    def start_streaming_thread(self):
        self._logger.info('Start streaming thread')
        self._thread.start()

    def join_thread(self):
        self._thread.join()
"""