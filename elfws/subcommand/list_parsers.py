
from elfws import display
from elfws import parser_loader
from elfws.exit_code import ExitCode


def list_parsers(oCommandLineArguments):
    lParserNames = parser_loader.get_built_in_parser_names()
    display.print_lines(lParserNames)
    return ExitCode.SUCCESS
