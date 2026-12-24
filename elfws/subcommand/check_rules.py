
from elfws import display
from elfws import suppression_file
from elfws.exit_code import ExitCode


def check_rules(oCommandLineArguments):
    oSupList = suppression_file.read_suppression_files(oCommandLineArguments.suppression_files)
    lLines = display.build_check_rules_lines(oCommandLineArguments.suppression_files, oSupList)
    display.print_lines(lLines)
    return ExitCode.SUCCESS
