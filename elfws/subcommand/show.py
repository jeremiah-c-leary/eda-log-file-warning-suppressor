
from elfws import display
from elfws import junit_results
from elfws import suppression_results


def show(oCommandLineArguments):

    oResults = suppression_results.create_results_without_suppression_file(oCommandLineArguments.log_file, oCommandLineArguments.parser)

    display.print_results(oResults)
    junit_results.write_junit_file_if_requested(oCommandLineArguments.junit, oResults)

    return suppression_results.choose_exit_code(oResults, oCommandLineArguments.exit_zero)
