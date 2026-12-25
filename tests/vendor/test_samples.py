import unittest

from elfws import log_file
from elfws import parser_loader

dSamples = {
    'amd/vivado/base/methodology': 'tests/vendor/xilinx/vivado_methodology/warning_messages.rpt',
    'amd/vivado/base/runme': 'tests/vendor/xilinx/vivado/runme.log',
    'microchip/designer/base/log': 'tests/vendor/microsemi/designer/warning_messages.log',
    'siemens/precision/base/log': 'tests/vendor/mentor_graphics/precision/warning_messages.rpt',
    'siemens/questa_cdc/base/cdc_detail': 'tests/vendor/mentor_graphics/questa_cdc/cdc_detail.rpt',
    'siemens/questa_cdc/base/cdc_run': 'tests/vendor/mentor_graphics/questa_cdc/cdc_run.rpt',
    'siemens/questa_lint/base/lint_run': 'tests/vendor/mentor_graphics/questa_lint/warning_messages.rpt',
    'synopsys/synplify_pro/base/srr': 'tests/vendor/synopsys/synplify_pro/warning_messages.rpt',
}

sUnconfirmedParser = 'siemens/questa_cdc/base/cdc_run'


def is_recognized(sParserName):
    mParser = parser_loader.load_parser(sParserName)
    lLogFile = log_file.read_log_file(dSamples[sParserName])
    if mParser.is_logfile(lLogFile):
        return True
    return False


class test_samples(unittest.TestCase):

    def test_every_built_in_parser_has_a_sample(self):
        self.assertEqual(sorted(dSamples.keys()), parser_loader.get_built_in_parser_names())

    def test_every_built_in_parser_recognizes_its_sample(self):
        for sParserName in dSamples.keys():
            if sParserName == sUnconfirmedParser:
                continue
            with self.subTest(parser=sParserName):
                self.assertTrue(is_recognized(sParserName))

    @unittest.expectedFailure
    def test_cdc_run_recognizes_its_sample(self):
        '''
        Expected to fail until issue #127 confirms the cdc_run.log header against a real log.
        '''
        self.assertTrue(is_recognized(sUnconfirmedParser))
