
from elfws import log_file
from elfws import rule_matching
from elfws import suppression
from elfws import suppression_file
from elfws import suppression_list
from elfws.exit_code import ExitCode


def apply_suppression_files(sLogFileName, sParserName, lSuppressionFileNames):
    oSupList = suppression_file.read_suppression_files(lSuppressionFileNames)
    oWarnList = log_file.read_warning_list(sLogFileName, sParserName)
    oResults = SuppressionResults(sLogFileName, sParserName, oWarnList, lSuppressionFileNames, oSupList)
    oResults.apply_suppression_rules()
    return oResults


def choose_exit_code(oResults, fExitZero):
    '''
    Returns the exit code for the results, or SUCCESS when --exit-zero was given.

    Parameters:

      oResults : (SuppressionResults object)

      fExitZero : (boolean)

    Returns: (ExitCode)
    '''
    if fExitZero:
        return ExitCode.SUCCESS
    return oResults.calculate_exit_code()


def create_results_without_suppression_file(sLogFileName, sParserName):
    oWarnList = log_file.read_warning_list(sLogFileName, sParserName)
    oSupList = suppression_list.SuppressionList()
    return SuppressionResults(sLogFileName, sParserName, oWarnList, [suppression.NOT_SPECIFIED], oSupList)


class SuppressionResults():
    '''
    The warnings in a log file after the suppression files have been applied to them.
    '''

    def __init__(self, sLogFileName, sParserName, oWarnList, lSuppressionFileNames, oSupList):
        self.sLogFileName = sLogFileName
        self.sParserName = sParserName
        self.oWarnList = oWarnList
        self.lSuppressionFileNames = lSuppressionFileNames
        self.oSupList = oSupList

    def apply_suppression_rules(self):
        for oWarning in self.oWarnList.get_warnings():
            for oSuppression in self.oSupList.get_suppressions():
                rule_matching.suppress_warning_with_rule(oWarning, oSuppression)

    def calculate_exit_code(self):
        '''
        Returns the exit code for the most serious problem found.

        Returns: (ExitCode)
        '''
        if self.has_unsuppressed_warnings():
            return ExitCode.UNSUPPRESSED_WARNINGS
        if self.has_multiply_suppressed_warnings():
            return ExitCode.MULTIPLY_SUPPRESSED_WARNINGS
        if self.has_unexpectedly_unused_suppressions():
            return ExitCode.UNUSED_SUPPRESSION_RULES
        return ExitCode.SUCCESS

    def has_unsuppressed_warnings(self):
        return len(self.oWarnList.get_unsuppressed_warnings()) > 0

    def has_multiply_suppressed_warnings(self):
        return len(self.oWarnList.get_warnings_suppressed_by_multiple_rules()) > 0

    def has_unexpectedly_unused_suppressions(self):
        return len(self.oSupList.get_unexpectedly_unused_suppressions()) > 0
