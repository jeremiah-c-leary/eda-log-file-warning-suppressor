import unittest

from elfws import parser_loader
from elfws import error


class test_functions(unittest.TestCase):

    def test_get_directories(self):
        self.assertEqual(['amd', 'microchip', 'siemens', 'synopsys'], parser_loader.get_directories('elfws/vendor'))
        self.assertEqual(['precision', 'questa_cdc', 'questa_lint'], parser_loader.get_directories('elfws/vendor/siemens'))

    def test_get_parser_files(self):
        self.assertEqual(['methodology', 'runme'], parser_loader.get_parser_files('elfws/vendor/amd/vivado/base'))
        self.assertEqual(['cdc_detail', 'cdc_run'], parser_loader.get_parser_files('elfws/vendor/siemens/questa_cdc/base'))

    def test_get_built_in_parser_names(self):
        self.assertEqual([
            'amd/vivado/base/methodology',
            'amd/vivado/base/runme',
            'microchip/designer/base/log',
            'siemens/precision/base/log',
            'siemens/questa_cdc/base/cdc_detail',
            'siemens/questa_cdc/base/cdc_run',
            'siemens/questa_lint/base/lint_run',
            'synopsys/synplify_pro/base/srr',
        ], parser_loader.get_built_in_parser_names())

    def test_every_built_in_parser_loads(self):
        for sParserName in parser_loader.get_built_in_parser_names():
            with self.subTest(parser=sParserName):
                parser_loader.load_parser(sParserName)

    def test_remove_extension(self):
        self.assertEqual('filename', parser_loader.remove_extension('filename.ext'))
        self.assertEqual('filename.blue', parser_loader.remove_extension('filename.blue.ext'))

    def test_load_built_in_parser(self):
        mParser = parser_loader.load_parser('microchip/designer/base/log')
        self.assertEqual('designer', mParser.get_tool_name())
        self.assertEqual('elfws.vendor.microchip.designer.base.log', mParser.__name__)

    def test_create_warning_list(self):
        oWarnList = parser_loader.create_warning_list(['Microsemi Libero Software', 'Warning: ID1: Port unused'], 'logfile_name', 'microchip/designer/base/log')
        self.assertEqual(1, oWarnList.get_number_of_warnings())

    def test_create_warning_list_w_wrong_parser(self):
        with self.assertRaises(error.ElfwsError) as oContext:
            parser_loader.create_warning_list(['Not a log file'], 'logfile_name', 'microchip/designer/base/log')

        self.assertEqual(oContext.exception.iExitCode, 2)
        self.assertEqual('ERROR: File logfile_name is not recognized by parser microchip/designer/base/log.', str(oContext.exception))

    def test_unknown_parser_name_lists_available_parsers(self):
        with self.assertRaises(error.ElfwsError) as oContext:
            parser_loader.load_parser('microchip/designr/base/log')

        self.assertEqual(oContext.exception.iExitCode, 2)
        lLines = str(oContext.exception).split('\n')
        self.assertEqual('ERROR: No parser named microchip/designr/base/log.  Available parsers:', lLines[0])
        self.assertIn('  microchip/designer/base/log', lLines)

    def test_names_outside_the_vendor_directory_are_unknown(self):
        for sParserName in ['../parser_loader', 'microsemi/designer', 'amd/vivado', 'amd/vivado/base', 'siemens/questa_cdc/base/utils', 'amd/vivado/base/__init__', 'utils', 'amd/vivado/../vivado/base/runme']:
            with self.subTest(parser=sParserName):
                with self.assertRaises(error.ElfwsError) as oContext:
                    parser_loader.load_parser(sParserName)
                self.assertTrue(str(oContext.exception).startswith('ERROR: No parser named ' + sParserName + '.'))

    def test_parsers_use_the_helpers_in_their_own_version_directory(self):
        for sParserName in ['siemens/questa_cdc/base/cdc_run', 'siemens/questa_cdc/base/cdc_detail']:
            with self.subTest(parser=sParserName):
                mParser = parser_loader.load_parser(sParserName)
                self.assertEqual('elfws.vendor.siemens.questa_cdc.base.utils', mParser.cdc_utils.__name__)

