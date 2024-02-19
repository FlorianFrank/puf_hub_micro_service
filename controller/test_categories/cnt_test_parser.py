import logging

from CNTTest import CNTTest
from CNTTestConfig import CNTTestConfig
from TransferCharacteristicTest import TransferCharacteristicTest
from test_parser import TestParser


class CNTTestParser(TestParser):
    def __init__(self, logger: logging.Logger, test_config: dict):
        super().__init__(logger, test_config)

    def parse_test_type(self) -> CNTTest:
        if self._test_config['test_type'] == 'Transfer Characteristic':
            config = CNTTestConfig(gate_current=0,
                                   minimal_gate_voltage=self._test_config['vgs_min'],
                                   maximal_gate_voltage=self._test_config['vgs_max'],
                                   gate_current_limit=self._test_config['gate_current_limit'],
                                   minimal_source_drain_voltage=self._test_config['vgs_min'],
                                   maximal_source_drain_voltage=self._test_config['vgs_max'],
                                   source_drain_current_limit=self._test_config['source_drain_current_limit'],
                                   time_zero_volts=self._test_config['time_zero_volts'],

                                   oppVtime=self._test_config['oppVtime'],
                                   hr_weight=self._test_config['hr_weight'],
                                   hr_fraction=self._test_config['hr_fraction'],
                                   source_current_limit=self._test_config['source_current_limit'],
                                   nplc_value=self._test_config['nplc_value'],

                                   number_of_points_per_source_drain_voltage=self._test_config[
                                       'number_of_points_per_source_drain_voltage'],
                                   number_of_different_source_drain_voltages=self._test_config[
                                       'number_of_different_source_drain_voltages'],
                                   number_of_different_gate_voltages=self._test_config[
                                       'number_of_different_gate_voltages'],
                                   number_of_points_per_gate_voltage=self._test_config[
                                       'number_of_points_per_gate_voltage'],
                                   number_of_cycles_to_average=self._test_config['number_of_cycles_to_average'],
                                   hysteresis=1 if self._test_config['hysteresis'] == 'true' else 0,
                                   pulsed=1 if self._test_config['pulsed'] == 'true' else 0,

                                   temperature=self._test_config['temperature'],
                                   humidity=self._test_config['humidity'])

            return TransferCharacteristicTest(config)
        if self._test_config['test_type'] == 'Output Characteristic':
            pass
        if self._test_config['test_type'] == 'Gate Current':
            pass
        else:
            self._logger.warning(f'Test type {self._test_config["test_type"]} unknown!')

    def parse_test(self):
        super().parse_test()
