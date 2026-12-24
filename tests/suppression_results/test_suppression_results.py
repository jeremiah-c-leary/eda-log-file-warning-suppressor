
import unittest

from elfws import suppression
from elfws import suppression_list
from elfws import suppression_results
from elfws import warning
from elfws import warning_list


sLogFile = 'tests/vendor/microsemi/designer/warning_messages.log'
sSuppressionFile = 'tests/subcommand/report/suppress_microsemi_designer_logfile.yaml'


class test_suppression_results(unittest.TestCase):

    def test_apply_suppression_rules(self):
        oWarnList = warning_list.WarningList()
        oWarnList.add_warning(warning.LogWarning('A', 'port unused'))
        oWarnList.add_warning(warning.LogWarning('B', 'latch inferred'))
        oSupList = suppression_list.SuppressionList()
        oSupList.add_suppression(suppression.Suppression('A', 'unused'))

        oResults = suppression_results.SuppressionResults('log', 'microchip/designer/base/log', oWarnList, ['sup'], oSupList)
        oResults.apply_suppression_rules()

        self.assertEqual(['B'], [o.get_id() for o in oResults.oWarnList.get_unsuppressed_warnings()])
        self.assertEqual(['A'], [o.get_id() for o in oSupList.get_suppressions()[0].get_suppressed_warnings()])

    def test_apply_suppression_files(self):
        oResults = suppression_results.apply_suppression_files(sLogFile, 'microchip/designer/base/log', [sSuppressionFile])

        self.assertEqual(sLogFile, oResults.sLogFileName)
        self.assertEqual([sSuppressionFile], oResults.lSuppressionFileNames)
        self.assertEqual(5, oResults.oWarnList.get_number_of_warnings())
        self.assertEqual(1, len(oResults.oWarnList.get_unsuppressed_warnings()))

    def test_create_results_without_suppression_file(self):
        oResults = suppression_results.create_results_without_suppression_file(sLogFile, 'microchip/designer/base/log')

        self.assertEqual(['<None>'], oResults.lSuppressionFileNames)
        self.assertEqual(0, oResults.oSupList.get_number_of_suppressions())
        self.assertEqual(5, len(oResults.oWarnList.get_unsuppressed_warnings()))


def build_results(lWarningIds, dRules):
    '''
    Creates results from warning ids and rules, keyed by warning id, with the rules already applied.
    '''
    oWarnList = warning_list.WarningList()
    for sWarningId in lWarningIds:
        oWarnList.add_warning(warning.LogWarning(sWarningId, 'message'))
    oSupList = suppression_list.SuppressionList()
    for sRuleId, lOptions in dRules:
        oSuppression = suppression.Suppression(sRuleId, 'message')
        oSuppression.set_options(lOptions)
        oSupList.add_suppression(oSuppression)
    oResults = suppression_results.SuppressionResults('log', 'microchip/designer/base/log', oWarnList, ['sup'], oSupList)
    oResults.apply_suppression_rules()
    return oResults


class test_calculate_exit_code(unittest.TestCase):

    def test_nothing_found(self):
        self.assertEqual(0, build_results(['A'], [('A', [])]).calculate_exit_code())

    def test_no_warnings_and_no_rules(self):
        self.assertEqual(0, build_results([], []).calculate_exit_code())

    def test_unsuppressed_warnings(self):
        self.assertEqual(7, build_results(['A', 'B'], [('A', [])]).calculate_exit_code())

    def test_multiply_suppressed_warnings(self):
        self.assertEqual(8, build_results(['A'], [('A', []), ('A', [])]).calculate_exit_code())

    def test_unused_suppression_rules(self):
        self.assertEqual(9, build_results(['A'], [('A', []), ('B', [])]).calculate_exit_code())

    def test_unused_rule_allowed_to_be_unused(self):
        self.assertEqual(0, build_results(['A'], [('A', []), ('B', ['suppress_in_json_if_unmatched'])]).calculate_exit_code())

    def test_unsuppressed_takes_priority(self):
        self.assertEqual(7, build_results(['A', 'C'], [('A', []), ('A', []), ('B', [])]).calculate_exit_code())

    def test_multiply_suppressed_takes_priority_over_unused(self):
        self.assertEqual(8, build_results(['A'], [('A', []), ('A', []), ('B', [])]).calculate_exit_code())

    def test_exit_zero_overrides_problems(self):
        oResults = build_results(['A', 'C'], [('A', []), ('A', []), ('B', [])])
        self.assertEqual(0, suppression_results.choose_exit_code(oResults, True))
        self.assertEqual(7, suppression_results.choose_exit_code(oResults, False))
