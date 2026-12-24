

import sys
import unittest
from unittest import mock

from elfws import cmd_line_args
from elfws import subcommand
from elfws import error


def get_argparse_options_heading():
    if sys.version_info < (3, 10):
        return 'optional arguments:\n'
    return 'options:\n'


def get_top_level_usage():
    sUsage = 'usage: elfws [-h]\n'
    sUsage += '             {check-rules,create,list-parsers,report,show,suppress,version}'
    if sys.version_info < (3, 13):
        return sUsage + '\n             ...\n'
    return sUsage + ' ...\n'


class testCmdLineArgsModule(unittest.TestCase):

    @mock.patch('sys.stdout')
    @mock.patch('sys.argv', ['elfws'])
    def test_parse_command_line_arguments_w_no_args(self, mockStdout):
        with self.assertRaises(error.ElfwsError) as oContext:
            cmd_line_args.parse_command_line_arguments()

        self.assertEqual(oContext.exception.iExitCode, 3)

        sOutput = get_top_level_usage()
        sOutput += '\n'
        sOutput += 'Suppresses Warnings in logfiles.\n'
        sOutput += '\n'
        sOutput += 'positional arguments:\n'
        sOutput += '  {check-rules,create,list-parsers,report,show,suppress,version}\n'
        sOutput += '    check-rules         Check a suppression file for errors\n'
        sOutput += '    create              Create suppression file\n'
        sOutput += '    list-parsers        List the built-in parsers\n'
        sOutput += '    report              Generate an audit report\n'
        sOutput += '    show                Show warnings in logfiles\n'
        sOutput += '    suppress            Suppresses warnings in logfiles\n'
        sOutput += '    version             Displays ELFWS version information\n'
        sOutput += '\n'
        sOutput += get_argparse_options_heading()
        sOutput += '  -h, --help            show this help message and exit\n'

        mockStdout.write.assert_has_calls([
            mock.call(sOutput)
        ])
        
    @mock.patch('sys.stdout')
    @mock.patch('sys.argv', ['elfws', 'suppress', '-h'])
    def test_parse_command_line_arguments_w_suppress_only_w_dash_h(self, mockStdout):
        with self.assertRaises(SystemExit) as oContext:
            cmd_line_args.parse_command_line_arguments()

        self.assertEqual(oContext.exception.code, 0)

        sOutput = 'usage: elfws suppress [-h] --parser PARSER [--exit-zero]\n'
        sOutput += '                      log_file suppression_file [suppression_file ...]\n'
        sOutput += '\n'
        sOutput += 'positional arguments:\n'
        sOutput += '  log_file          Log file to check for warnings\n'
        sOutput += '  suppression_file  YAML formatted warning suppression files\n'
        sOutput += '\n'
        sOutput += get_argparse_options_heading()
        sOutput += '  -h, --help        show this help message and exit\n'
        sOutput += '  --parser PARSER   Parser for the log file: a built-in parser name, such as\n'
        sOutput += '                    amd/vivado/base/runme, or the path to a parser file\n'
        sOutput += '  --exit-zero       Exit with 0 even when unsuppressed warnings, multiply\n'
        sOutput += '                    suppressed warnings or unused suppression rules are found\n'

        mockStdout.write.assert_has_calls([
            mock.call(sOutput)
        ])

    def test_each_subcommand_dispatches_to_its_function(self):
        dExpected = {
            'check-rules': (['check-rules', 'sup.yaml'], subcommand.check_rules.check_rules),
            'create': (['create', '--parser', 'x/y', 'log', 'out.yaml'], subcommand.create.create),
            'report': (['report', '--parser', 'x/y', 'log', 'sup.yaml', 'report.rpt'], subcommand.report.report),
            'show': (['show', '--parser', 'x/y', 'log'], subcommand.show.show),
            'suppress': (['suppress', '--parser', 'x/y', 'log', 'sup.yaml'], subcommand.suppress.suppress),
            'list-parsers': (['list-parsers'], subcommand.list_parsers.list_parsers),
            'version': (['version'], subcommand.version.print_version),
        }
        for sName, (lArgs, fExpected) in dExpected.items():
            with self.subTest(subcommand=sName):
                with mock.patch('sys.argv', ['elfws'] + lArgs):
                    oCommandLineArguments = cmd_line_args.parse_command_line_arguments()
                self.assertIs(fExpected, oCommandLineArguments.run_subcommand)

    def test_exit_zero_option(self):
        for sSubcommand, lArgs in [('report', ['--parser', 'x/y', 'log', 'sup.yaml', 'report.rpt']), ('suppress', ['--parser', 'x/y', 'log', 'sup.yaml']), ('show', ['--parser', 'x/y', 'log'])]:
            with self.subTest(subcommand=sSubcommand):
                with mock.patch('sys.argv', ['elfws', sSubcommand] + lArgs):
                    self.assertFalse(cmd_line_args.parse_command_line_arguments().exit_zero)
                with mock.patch('sys.argv', ['elfws', sSubcommand] + lArgs + ['--exit-zero']):
                    self.assertTrue(cmd_line_args.parse_command_line_arguments().exit_zero)


    def test_several_suppression_files(self):
        for lArgs, sLogFile, lSuppressionFiles, sReportFile in [
            (['report', '--parser', 'x/y', 'log', 'sup.yaml', 'report.rpt'], 'log', ['sup.yaml'], 'report.rpt'),
            (['report', '--parser', 'x/y', 'log', 'ip.yaml', 'sup.yaml', 'report.rpt'], 'log', ['ip.yaml', 'sup.yaml'], 'report.rpt'),
        ]:
            with mock.patch('sys.argv', ['elfws'] + lArgs):
                oCommandLineArguments = cmd_line_args.parse_command_line_arguments()
            self.assertEqual(sLogFile, oCommandLineArguments.log_file)
            self.assertEqual(lSuppressionFiles, oCommandLineArguments.suppression_files)
            self.assertEqual(sReportFile, oCommandLineArguments.report_file)

        with mock.patch('sys.argv', ['elfws', 'suppress', '--parser', 'x/y', 'log', 'ip.yaml', 'sup.yaml']):
            self.assertEqual(['ip.yaml', 'sup.yaml'], cmd_line_args.parse_command_line_arguments().suppression_files)
        with mock.patch('sys.argv', ['elfws', 'check-rules', 'ip.yaml', 'sup.yaml']):
            self.assertEqual(['ip.yaml', 'sup.yaml'], cmd_line_args.parse_command_line_arguments().suppression_files)
