
import io
import os
import tempfile
import unittest
from unittest import mock

from elfws import __main__
from elfws import version
from elfws import log_file

sWarningFile = 'tests/vendor/microsemi/designer/warning_messages.log'
sSupFile = 'tests/subcommand/suppress/suppress_microsemi_designer_logfile.yaml'
sUserWarningFile = 'tests/vendor/mentor_graphics/questa_lint/user_warning_messages.rpt'
sUserParserFile = 'tests/user_defined_tools/vendor/mentor_graphics/questa_lint.py'

sYamlFile = 'deleteme.yaml'
sReportFile = 'deleteme.rpt'
sXmlFile = 'deleteme.xml'

class test_arguments(unittest.TestCase):

    def setUp(self):
        if os.path.isfile(sYamlFile):
            os.remove(sYamlFile)
        if os.path.isfile(sReportFile):
            os.remove(sReportFile)
        if os.path.isfile(sXmlFile):
            os.remove(sXmlFile)
    
    def tearDown(self):
        if os.path.isfile(sYamlFile):
            os.remove(sYamlFile)
        if os.path.isfile(sReportFile):
            os.remove(sReportFile)
        if os.path.isfile(sXmlFile):
            os.remove(sXmlFile)

    @mock.patch('sys.argv', ['elfws', 'version'])
    @mock.patch('sys.stdout')
    def test_version(self, mockStdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)

        mockStdout.write.assert_has_calls([
            mock.call('EDA Log File Warning Suppressor (ELFWS) version ' + version.version), mock.call('\n')
        ])

    @mock.patch('sys.argv', ['elfws', 'show', '--parser', 'microchip/designer/base/log', sWarningFile])
    @mock.patch('elfws.version.version', '0.1')
    @mock.patch('sys.stdout')
    @mock.patch('elfws.display.datetime')
    def test_show(self, mock_datetime, mock_stdout):
        mock_datetime.now.return_value = 'Some Date'

        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)

        lLogFile = log_file.read_log_file('tests/elfws/show_output.txt')
        
        lExpected = []
        for sLine in lLogFile:
            lExpected.append(mock.call(sLine))
            lExpected.append(mock.call('\n'))

        mock_stdout.write.assert_has_calls(lExpected)

    @mock.patch('sys.argv', ['elfws', 'create', '--parser', 'microchip/designer/base/log', sWarningFile, sYamlFile])
    @mock.patch('elfws.version.version', '0.1')
    def test_create_without_suppression_file(self):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)

        lExpected = log_file.read_log_file('tests/elfws/create_yaml_wo_suppression.yaml')
        lActual = log_file.read_log_file(sYamlFile)

        self.assertEqual(lExpected, lActual)

    @mock.patch('sys.argv', ['elfws', 'create', '--parser', 'microchip/designer/base/log', sWarningFile, sYamlFile, '--suppression_file', sSupFile])
    @mock.patch('elfws.version.version', '0.1')
    def test_create_with_suppression_file(self):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)

        lExpected = log_file.read_log_file('tests/elfws/create_yaml_with_suppression.yaml')
        lActual = log_file.read_log_file(sYamlFile)

        self.assertEqual(lExpected, lActual)

    @mock.patch('sys.argv', ['elfws', 'suppress', '--parser', 'microchip/designer/base/log', sWarningFile, sSupFile])
    @mock.patch('elfws.version.version', '0.1')
    @mock.patch('sys.stdout')
    @mock.patch('elfws.display.datetime')
    def test_suppress(self, mock_datetime, mock_stdout):
        mock_datetime.now.return_value = 'Some Date'

        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)

        lLogFile = log_file.read_log_file('tests/elfws/suppress_output.txt')
        
        lExpected = []
        for sLine in lLogFile:
            lExpected.append(mock.call(sLine))
            lExpected.append(mock.call('\n'))

        mock_stdout.write.assert_has_calls(lExpected)

    @mock.patch('sys.stdout', new_callable=io.StringIO)
    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', sWarningFile, 'tests/subcommand/report/suppress_microsemi_designer_logfile.yaml', sReportFile])
    @mock.patch('elfws.version.version', '0.1')
    @mock.patch('elfws.display.datetime')
    def test_report(self, mock_datetime, mock_stdout):
        mock_datetime.now.return_value = 'Some Date'

        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)
        self.assertEqual('ELFWS: 1 unsuppressed warning, 3 warnings suppressed by multiple rules, 1 unused suppression rule. See deleteme.rpt\n', mock_stdout.getvalue())

        lExpected = log_file.read_log_file('tests/elfws/report_output.txt')
        lActual = log_file.read_log_file(sReportFile)

        self.assertEqual(lExpected, lActual)

    @mock.patch('sys.stdout', new_callable=io.StringIO)
    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', sWarningFile, 'tests/elfws/suppress_all_microsemi_designer_warnings.yaml', sReportFile])
    @mock.patch('elfws.version.version', '0.1')
    @mock.patch('elfws.display.datetime')
    def test_report_all_warnings_suppressed(self, mock_datetime, mock_stdout):
        mock_datetime.now.return_value = 'Some Date'

        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 8)

        lExpected = log_file.read_log_file('tests/elfws/report_output_all_warnings_suppressed.txt')
        lActual = log_file.read_log_file(sReportFile)

        self.assertEqual(lExpected, lActual)

    @mock.patch('sys.stdout', new_callable=io.StringIO)
    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', 'tests/elfws/no_warnings/warning_messages.rpt', 'tests/elfws/no_warnings/suppression_file.yaml', sReportFile])
    @mock.patch('elfws.version.version', '0.1')
    @mock.patch('elfws.display.datetime')
    def test_report_no_warnings(self, mock_datetime, mock_stdout):
        mock_datetime.now.return_value = 'Some Date'

        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 9)

        lExpected = log_file.read_log_file('tests/elfws/no_warnings/report_output.txt')
        lActual = log_file.read_log_file(sReportFile)

        self.assertEqual(lExpected, lActual)

    @mock.patch('sys.stdout', new_callable=io.StringIO)
    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', 'tests/vendor/microsemi/designer/warning_messages_w_long_id.rpt', 'tests/subcommand/report/suppress_microsemi_designer_logfile_w_long_id.yaml', sReportFile])
    @mock.patch('elfws.version.version', '0.1')
    @mock.patch('elfws.display.datetime')
    def test_report_w_long_id(self, mock_datetime, mock_stdout):
        mock_datetime.now.return_value = 'Some Date'

        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)

        lExpected = log_file.read_log_file('tests/elfws/report_output_long_id.txt')
        lActual = log_file.read_log_file(sReportFile)

        self.assertEqual(lExpected, lActual)

    @mock.patch('sys.stdout', new_callable=io.StringIO)
    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', 'tests/vendor/microsemi/designer/warning_messages.log', 'tests/elfws/investigate/suppression.yaml', sReportFile])
    @mock.patch('elfws.version.version', '0.1')
    @mock.patch('elfws.display.datetime')
    def test_report_w_investigate(self, mock_datetime, mock_stdout):
        mock_datetime.now.return_value = 'Some Date'

        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 8)

        lExpected = log_file.read_log_file('tests/elfws/investigate/report_output.txt')
        lActual = log_file.read_log_file(sReportFile)

        self.assertEqual(lExpected, lActual)

    @mock.patch('sys.stdout', new_callable=io.StringIO)
    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', 'tests/vendor/microsemi/designer/warning_messages.log', 'tests/subcommand/report/suppress_for_junit_xml.yaml', sReportFile, '--junit', sXmlFile])
    def test_report_w_junit_output(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)

        lExpected = log_file.read_log_file('tests/subcommand/report/junit_output.xml')
        lActual = log_file.read_log_file(sXmlFile)

        self.assertEqual(len(lExpected), len(lActual))
        for iIndex, sLine in enumerate(lExpected):
            if not iIndex == 1:
                self.assertEqual(sLine, lActual[iIndex])

    @mock.patch('sys.argv', ['elfws', 'show', '--parser', 'microchip/designer/base/log', 'tests/vendor/microsemi/designer/warning_messages.log', '--junit', sXmlFile])
    @mock.patch('sys.stdout')
    def test_show_w_junit_output(self, mockStdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)

        lExpected = log_file.read_log_file('tests/subcommand/show/junit_output.xml')
        lActual = log_file.read_log_file(sXmlFile)

        self.assertEqual(len(lExpected), len(lActual))
        for iIndex, sLine in enumerate(lExpected):
            if not iIndex == 1:
                self.assertEqual(sLine, lActual[iIndex])

    @mock.patch('sys.argv', ['elfws', 'show', '--parser', sUserParserFile, sUserWarningFile])
    @mock.patch('elfws.version.version', '0.1')
    @mock.patch('sys.stdout')
    @mock.patch('elfws.display.datetime')
    def test_user_defined_tool(self, mock_datetime, mock_stdout):
        mock_datetime.now.return_value = 'Some Date'

        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)

        lLogFile = log_file.read_log_file('tests/elfws/show_user_output.txt')
        
        lExpected = []
        for sLine in lLogFile:
            lExpected.append(mock.call(sLine))
            lExpected.append(mock.call('\n'))

        mock_stdout.write.assert_has_calls(lExpected)

    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', sWarningFile, 'tests/subcommand/report/suppress_microsemi_designer_logfile.yaml', sReportFile, '--junit', sXmlFile, '--exit-zero'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_report_w_exit_zero(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)
        self.assertEqual('', mock_stdout.getvalue())
        self.assertTrue(os.path.isfile(sReportFile))
        self.assertTrue(os.path.isfile(sXmlFile))

    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', sWarningFile, 'tests/subcommand/report/suppress_microsemi_designer_logfile.yaml', sReportFile, '--junit', sXmlFile])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_report_writes_files_before_failing(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)
        self.assertTrue(os.path.isfile(sReportFile))
        self.assertTrue(os.path.isfile(sXmlFile))

    @mock.patch('sys.argv', ['elfws', 'suppress', '--parser', 'microchip/designer/base/log', sWarningFile, sSupFile, '--exit-zero'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_suppress_w_exit_zero(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)

    @mock.patch('sys.argv', ['elfws', 'show', '--parser', 'microchip/designer/base/log', sWarningFile, '--exit-zero'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_show_w_exit_zero(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)

    @mock.patch('sys.argv', ['elfws', 'show', '--parser', 'microchip/designer/base/log', 'tests/elfws/no_warnings/warning_messages.rpt'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_show_without_warnings(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)

    @mock.patch('sys.argv', ['elfws', 'check-rules', 'tests/elfws/investigate/suppression.yaml'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_check_rules_valid_file(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)
        self.assertTrue(mock_stdout.getvalue().startswith('ELFWS: tests/elfws/investigate/suppression.yaml is valid: 7 rules.\n'))
        self.assertIn('Rules without a comment:', mock_stdout.getvalue())

    @mock.patch('sys.argv', ['elfws', 'check-rules', 'tests/suppression_file/suppress.yaml'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_check_rules_invalid_file(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 1)
        self.assertIn("unknown key 'error'", mock_stdout.getvalue())

    @mock.patch('sys.argv', ['elfws', 'check-rules', 'does/not/exist.yaml'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_check_rules_missing_file(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 1)

    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_report_w_numeric_author_and_comment(self, mock_stdout):
        with tempfile.TemporaryDirectory() as sDir:
            sSuppressionFile = os.path.join(sDir, 'numbers.yaml')
            with open(sSuppressionFile, 'w') as oFile:
                oFile.write('suppress:\n  rules:\n    DEF1234:\n      - msg: This is a warning\n        author: 3\n        comment: 42\n')
            with mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', sWarningFile, sSuppressionFile, sReportFile]):
                with self.assertRaises(SystemExit) as oContext:
                    __main__.main()

        self.assertEqual(oContext.exception.code, 7)
        lReport = log_file.read_log_file(sReportFile)
        self.assertIn('  Suppression Author  : 3', lReport)
        self.assertIn('  Suppression Comment : 42', lReport)

    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_report_w_ticket(self, mock_stdout):
        with tempfile.TemporaryDirectory() as sDir:
            sSuppressionFile = os.path.join(sDir, 'ticket.yaml')
            with open(sSuppressionFile, 'w') as oFile:
                oFile.write('suppress:\n  rules:\n    DEF1234:\n      - msg: This is a warning\n        ticket: ABC-123\n      - msg: never matches\n        ticket: ABC-456\n')
            with mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', sWarningFile, sSuppressionFile, sReportFile, '--junit', sXmlFile]):
                with self.assertRaises(SystemExit):
                    __main__.main()

        lReport = log_file.read_log_file(sReportFile)
        self.assertIn('  Suppression Ticket  : ABC-123', lReport)
        self.assertIn('  Ticket     : ABC-456', lReport)
        self.assertIn('[DEF1234][&lt;None&gt;][never matches][&lt;None&gt;][ABC-456]', '\n'.join(log_file.read_log_file(sXmlFile)))

    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'microchip/designer/base/log', sWarningFile, 'tests/suppression_file/multiple/ip.yaml', 'tests/suppression_file/multiple/project.yaml', sReportFile, '--junit', sXmlFile])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_report_w_several_suppression_files(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)
        lReport = log_file.read_log_file(sReportFile)
        self.assertIn('Suppression Rule File : tests/suppression_file/multiple/ip.yaml', lReport)
        self.assertIn('                        tests/suppression_file/multiple/project.yaml', lReport)
        self.assertIn('  Suppression File    : tests/suppression_file/multiple/ip.yaml', lReport)
        self.assertIn('  File       : tests/suppression_file/multiple/project.yaml', lReport)
        sJUnit = '\n'.join(log_file.read_log_file(sXmlFile))
        self.assertIn('[tests/suppression_file/multiple/project.yaml][NO_ID][&lt;None&gt;][never matches][Left over.]', sJUnit)

    @mock.patch('sys.argv', ['elfws', 'suppress', '--parser', 'microchip/designer/base/log', sWarningFile, 'tests/suppression_file/multiple/ip.yaml', 'tests/suppression_file/multiple/project.yaml'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_suppress_w_several_suppression_files(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)
        self.assertIn('Suppression Rule File : tests/suppression_file/multiple/ip.yaml\n                        tests/suppression_file/multiple/project.yaml\n', mock_stdout.getvalue())

    @mock.patch('sys.argv', ['elfws', 'check-rules', 'tests/suppression_file/multiple/ip.yaml', 'tests/suppression_file/multiple/project.yaml'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_check_rules_w_several_files(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)
        self.assertEqual('ELFWS: tests/suppression_file/multiple/ip.yaml, tests/suppression_file/multiple/project.yaml are valid: 3 rules.\n', mock_stdout.getvalue())

    @mock.patch('sys.argv', ['elfws', 'check-rules', 'tests/suppression_file/multiple/ip.yaml', 'tests/suppression_file/multiple/project_w_duplicate.yaml'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_check_rules_w_duplicate_across_files(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 1)
        self.assertIn('project_w_duplicate.yaml: suppress -> rules -> DEF1234[0]: duplicate of the rule at tests/suppression_file/multiple/ip.yaml', mock_stdout.getvalue())

    @mock.patch('sys.argv', ['elfws', 'report', '--parser', 'amd/vivado/base/runme', sWarningFile, sSupFile, sReportFile])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_report_w_parser_for_another_tool(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 2)
        self.assertEqual('ERROR: File ' + sWarningFile + ' is not recognized by parser amd/vivado/base/runme.\n', mock_stdout.getvalue())

    @mock.patch('sys.argv', ['elfws', 'report', sWarningFile, sSupFile, sReportFile])
    @mock.patch('sys.stderr', new_callable=io.StringIO)
    def test_report_without_parser(self, mock_stderr):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 2)
        self.assertIn('the following arguments are required: --parser', mock_stderr.getvalue())

    @mock.patch('sys.argv', ['elfws', 'list-parsers'])
    @mock.patch('sys.stdout', new_callable=io.StringIO)
    def test_list_parsers(self, mock_stdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 0)
        lExpected = [
            'amd/vivado/base/methodology',
            'amd/vivado/base/runme',
            'microchip/designer/base/log',
            'siemens/precision/base/log',
            'siemens/questa_cdc/base/cdc_detail',
            'siemens/questa_cdc/base/cdc_run',
            'siemens/questa_lint/base/lint_run',
            'synopsys/synplify_pro/base/srr',
        ]
        self.assertEqual('\n'.join(lExpected) + '\n', mock_stdout.getvalue())

