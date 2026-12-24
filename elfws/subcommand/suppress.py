
from elfws import display
from elfws import suppression_results


def suppress(oCommandLineArguments):

    oResults = suppression_results.apply_suppression_files(oCommandLineArguments.log_file, oCommandLineArguments.parser, oCommandLineArguments.suppression_files)

    display.print_results(oResults)

    return suppression_results.choose_exit_code(oResults, oCommandLineArguments.exit_zero)
