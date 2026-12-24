import unittest

from elfws import parser_loader
from elfws import error


class test_functions(unittest.TestCase):

    def test_get_vendors(self):
        self.assertEqual(['mentor_graphics', 'microsemi', 'synopsys', 'xilinx'], parser_loader.get_vendors('elfws/vendor'))

    def test_get_tools(self):
        self.assertEqual(['designer'], parser_loader.get_tools('elfws/vendor/microsemi'))
        lExpected = ['precision', 'questa_cdc__cdc_detail_rpt', 'questa_cdc__cdc_run_log', 'questa_lint']
        self.assertEqual(lExpected, parser_loader.get_tools('elfws/vendor/mentor_graphics'))

    def test_get_built_in_parser_names(self):
        self.assertEqual([
            'mentor_graphics/precision',
            'mentor_graphics/questa_cdc__cdc_detail_rpt',
            'mentor_graphics/questa_cdc__cdc_run_log',
            'mentor_graphics/questa_lint',
            'microsemi/designer',
            'synopsys/synplify_pro',
            'xilinx/vivado',
            'xilinx/vivado_methodology',
        ], parser_loader.get_built_in_parser_names())

    def test_every_built_in_parser_loads(self):
        for sParserName in parser_loader.get_built_in_parser_names():
            with self.subTest(parser=sParserName):
                parser_loader.load_parser(sParserName)

    def test_remove_extension(self):
        self.assertEqual('filename', parser_loader.remove_extension('filename.ext'))
        self.assertEqual('filename.blue', parser_loader.remove_extension('filename.blue.ext'))

    def test_load_built_in_parser(self):
        mParser = parser_loader.load_parser('microsemi/designer')
        self.assertEqual('designer', mParser.get_tool_name())

    def test_create_warning_list(self):
        oWarnList = parser_loader.create_warning_list(['Microsemi Libero Software', 'Warning: ID1: Port unused'], 'logfile_name', 'microsemi/designer')
        self.assertEqual(1, oWarnList.get_number_of_warnings())

    def test_create_warning_list_w_wrong_parser(self):
        with self.assertRaises(error.ElfwsError) as oContext:
            parser_loader.create_warning_list(['Not a log file'], 'logfile_name', 'microsemi/designer')

        self.assertEqual(oContext.exception.iExitCode, 2)
        self.assertEqual('ERROR: File logfile_name is not recognized by parser microsemi/designer.', str(oContext.exception))

    def test_unknown_parser_name_lists_available_parsers(self):
        with self.assertRaises(error.ElfwsError) as oContext:
            parser_loader.load_parser('microsemi/designr')

        self.assertEqual(oContext.exception.iExitCode, 2)
        lLines = str(oContext.exception).split('\n')
        self.assertEqual('ERROR: No parser named microsemi/designr.  Available parsers:', lLines[0])
        self.assertIn('  microsemi/designer', lLines)

    def test_names_outside_the_vendor_directory_are_unknown(self):
        for sParserName in ['../parser_loader', 'microsemi', 'microsemi/utils', 'mentor_graphics/utils', 'microsemi/__init__']:
            with self.subTest(parser=sParserName):
                with self.assertRaises(error.ElfwsError) as oContext:
                    parser_loader.load_parser(sParserName)
                self.assertTrue(str(oContext.exception).startswith('ERROR: No parser named ' + sParserName + '.'))
