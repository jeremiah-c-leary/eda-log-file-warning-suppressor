import argparse
import sys

from elfws import error
from elfws import subcommand
from elfws.exit_code import ExitCode


def parse_command_line_arguments():
    '''
    Parses the command line arguments and returns them.
    '''
    top_parser = argparse.ArgumentParser(
        prog='elfws',
        description='''Suppresses Warnings in logfiles.'''
        )

    subparsers = top_parser.add_subparsers()

    build_check_rules_subparser(subparsers)
    build_create_subparser(subparsers)
    build_list_parsers_subparser(subparsers)
    build_report_subparser(subparsers)
    build_show_subparser(subparsers)
    build_suppress_subparser(subparsers)
    build_version_parser(subparsers)

    oArgs = top_parser.parse_args()

    print_help_if_no_command_line_options_given(top_parser)

    return oArgs


def print_help_if_no_command_line_options_given(oParser):
    '''
    Will print the help output if no command line arguments were given.
    '''
    if len(sys.argv) == 1:
        oParser.print_help()
        raise error.ElfwsError('', ExitCode.NO_COMMAND_LINE_ARGUMENTS)


def build_check_rules_subparser(oSubparser):
    parser = oSubparser.add_parser('check-rules', help='Check a suppression file for errors')
    parser.add_argument('suppression_files', nargs='+', metavar='suppression_file', help='YAML formatted warning suppression files')

    parser.set_defaults(run_subcommand=subcommand.check_rules.check_rules)


def build_create_subparser(oSubparser):
    parser = oSubparser.add_parser('create', help='Create suppression file')
    add_parser_argument_to_parser(parser)
    parser.add_argument('log_file', help='Log file with warnings to extract')
    parser.add_argument('output_suppression_file', help='Suppression file to create')
    parser.add_argument('--suppression_file', help='Existing suppression file to filter out existing')

    parser.set_defaults(run_subcommand=subcommand.create.create)


def build_list_parsers_subparser(oSubparser):
    parser = oSubparser.add_parser('list-parsers', help='List the built-in parsers')

    parser.set_defaults(run_subcommand=subcommand.list_parsers.list_parsers)


def build_report_subparser(oSubparser):
    parser = oSubparser.add_parser('report', help='Generate an audit report')
    add_parser_argument_to_parser(parser)
    add_file_arguments_to_parser(parser)
    parser.add_argument('report_file', help='Output report file')
    parser.add_argument('--junit', help='Generate JUnit XML file JUNIT')
    add_exit_zero_argument_to_parser(parser)

    parser.set_defaults(run_subcommand=subcommand.report.report)


def build_suppress_subparser(oSubparser):
    parser = oSubparser.add_parser('suppress', help='Suppresses warnings in logfiles')
    add_parser_argument_to_parser(parser)
    add_file_arguments_to_parser(parser)
    add_exit_zero_argument_to_parser(parser)

    parser.set_defaults(run_subcommand=subcommand.suppress.suppress)


def add_file_arguments_to_parser(oParser):
    oParser.add_argument('log_file', help='Log file to check for warnings')
    oParser.add_argument('suppression_files', nargs='+', metavar='suppression_file', help='YAML formatted warning suppression files')


def build_show_subparser(oSubparser):
    parser = oSubparser.add_parser('show', help='Show warnings in logfiles')
    add_parser_argument_to_parser(parser)
    parser.add_argument('log_file', help='Log file to show warnings')
    parser.add_argument('--junit', help='Generate JUnit XML file JUNIT')
    add_exit_zero_argument_to_parser(parser)

    parser.set_defaults(run_subcommand=subcommand.show.show)


def add_parser_argument_to_parser(oParser):
    oParser.add_argument('--parser', required=True, help='Parser for the log file: a built-in parser name, such as amd/vivado/base/runme, or the path to a parser file')


def add_exit_zero_argument_to_parser(oParser):
    oParser.add_argument('--exit-zero', action='store_true', help='Exit with 0 even when unsuppressed warnings, multiply suppressed warnings or unused suppression rules are found')


def build_version_parser(oSubparser):
    parser = oSubparser.add_parser('version', help='Displays ELFWS version information')

    parser.set_defaults(run_subcommand=subcommand.version.print_version)
