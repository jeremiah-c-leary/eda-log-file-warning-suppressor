
import unittest
from unittest import mock


from elfws import display
from elfws import version
from elfws import log_file
from elfws import parser_loader
from elfws import suppression_results
from elfws import suppression
from elfws import suppression_list
from elfws import warning
from elfws import warning_list


class test_functions(unittest.TestCase):

    def test_build_header(self):
        lExpected = []
        lExpected.append('='*80)
        lExpected.append('ELFWS version         : ' + version.version)
        lExpected.append('Date                  : ')
        lExpected.append('Log file              : some_log_file.log')
        lExpected.append('Parser                : some/parser')
        lExpected.append('Suppression Rule File : some_rule_file.yaml')
        lExpected.append('')

        oResults = suppression_results.SuppressionResults('some_log_file.log', 'some/parser', None, ['some_rule_file.yaml'], None)
        lActual = display.build_header(oResults)

        for iIndex, sLine in enumerate(lExpected):
            if iIndex == 2:
                self.assertEqual(sLine[:23], lActual[iIndex][:23])
            else:
                self.assertEqual(sLine, lActual[iIndex])

    def test_build_warning_table_with_warnings(self):
        lExpected = []
        lExpected.append('-'*17 + '+' + '-'*8 + '+' + '-'*(80 - 20 - 1 - 5 - 1))
        lExpected.append(' ID              | Line # | Warning Message')
        lExpected.append('-'*17 + '+' + '-'*8 + '+' + '-'*(80 - 20 - 1 - 5 - 1))
        lExpected.append(' DEF1234         |      8 | This is a warning')
        lExpected.append(' NO_ID           |     11 | This is a warning without an ID')
        lExpected.append(' NO_ID           |     12 | This is a warning with a : that does not have an ID')
        lExpected.append(' MULTI546        |     15 | This is the first line of the warning This is the second line of the warning This is the last line of the warning.')
        lExpected.append(' NO_ID           |     20 | This is the first line : of the message This is the second line of the message This is the third line of the message This is the last line of the message.')
        lExpected.append('-'*17 + '+' + '-'*8 + '+' + '-'*(80 - 20 - 1 - 5 - 1))
        lExpected.append('')

        lLogFile = log_file.read_log_file('tests/vendor/microsemi/designer/warning_messages.log')

        mTool = parser_loader.load_parser('microchip/designer/base/log')
        oWarnList = mTool.extract_warnings(lLogFile)
        lWarnList = oWarnList.get_warnings()

        lActual = display.build_warning_table(lWarnList)

        self.assertEqual(len(lExpected), len(lActual))

        for iIndex, sLine in enumerate(lExpected):
            self.assertEqual(sLine, lActual[iIndex])

    def test_build_warning_table_with_no_warnings(self):
        lExpected = []

        oWarnList = warning_list.WarningList()
        lWarnList = oWarnList.get_warnings()

        lActual = display.build_warning_table(lWarnList)

        self.assertEqual(len(lExpected), len(lActual))

        for iIndex, sLine in enumerate(lExpected):
            self.assertEqual(sLine, lActual[iIndex])

    def test_build_table_of_contents(self):
        lExpected = []
        lExpected.append('Table of Contents:')
        lExpected.append('')
        lExpected.append('  1.  Unsuppressed Warnings')
        lExpected.append('  2.  Suppressed Warnings')
        lExpected.append('  3.  Unused Suppression Rules')
        lExpected.append('  4.  Warnings Under Investigation')
        lExpected.append('  5.  Warnings Suppressed by Multiple Rules')
        lExpected.append('  6.  Summary')
        lExpected.append('')

        self.assertEqual(lExpected, display.build_table_of_contents())

    def test_build_report_section_divider(self):
        lExpected = []
        lExpected.append('-'*80)
        lExpected.append(' 1. Unsuppressed Warnings')
        lExpected.append('-'*80)
        lExpected.append('')

        self.assertEqual(lExpected, display.build_report_section_divider('1. Unsuppressed Warnings'))


    def test_build_suppressed_warning_header(self):
        lExpected = []
        lExpected.append('~'*80)
        lExpected.append('Suppression Author  : jcleary')
        lExpected.append('Suppression Comment : This is fine because...')
        lExpected.append('Suppression Rule    : Some warning mess')
        lExpected.append('')

        oSup = suppression.Suppression(None, 'Some warning mess', 'jcleary', 'This is fine because...')

        self.assertEqual(lExpected, display.build_suppressed_warning_header(oSup))

    def test_build_suppressed_warning_table(self):
        lExpected = []
        lExpected.append('-'*17 + '+' + '-'*8 + '+' + '-'*(80 - 20 - 1 - 5 - 1))
        lExpected.append(' ID              | Line # | Warning Message')
        lExpected.append('-'*17 + '+' + '-'*8 + '+' + '-'*(80 - 20 - 1 - 5 - 1))
        lExpected.append(' CMP001          |      1 | message 1')
        lExpected.append(' CMP002          |      2 | message 2')
        lExpected.append(' CMP003          |      3 | message 3')
        lExpected.append(' CMP004          |      4 | message 4')
        lExpected.append(' CMP005          |      5 | message 5')
        lExpected.append('-'*17 + '+' + '-'*8 + '+' + '-'*(80 - 20 - 1 - 5 - 1))
        lExpected.append('')

        oSup = suppression.Suppression()
        oSup.add_suppressed_warning(warning.LogWarning('CMP001', 'message 1', None, 1))
        oSup.add_suppressed_warning(warning.LogWarning('CMP002', 'message 2', None, 2))
        oSup.add_suppressed_warning(warning.LogWarning('CMP003', 'message 3', None, 3))
        oSup.add_suppressed_warning(warning.LogWarning('CMP004', 'message 4', None, 4))
        oSup.add_suppressed_warning(warning.LogWarning('CMP005', 'message 5', None, 5))

        lActual = display.build_suppressed_warning_table(oSup)

        for iIndex, sLine in enumerate(lExpected):
            self.assertEqual(sLine, lActual[iIndex])


    def test_build_suppression_item(self):
        lExpected = []
        lExpected.append('Warning ID : CMD001')
        lExpected.append('Author     : jcleary')
        lExpected.append('Rule       : .*Some.*')
        lExpected.append('Comment    : This is good because...')
        lExpected.append('')

        oSup = suppression.Suppression('CMD001', 'Some', 'jcleary', 'This is good because...')

        lActual = display.build_suppression_item(oSup, 0)

        for iIndex, sLine in enumerate(lExpected):
            self.assertEqual(sLine, lActual[iIndex])


    def test_build_multiply_suppressed_warning_header(self):
        lExpected = []
        lExpected.append('~'*80)
        lExpected.append('Warning ID  : SYN001')
        lExpected.append('Line Number : 54')
        lExpected.append('Message     : Some warning message')
        lExpected.append('')

        oWarning = warning.LogWarning('SYN001', 'Some warning message', None, 54)

        lActual = display.build_multiply_suppressed_warning_header(oWarning)

        for iIndex, sLine in enumerate(lExpected):
            self.assertEqual(sLine, lActual[iIndex])


    def test_build_report_summary_section(self):
        lExpected = []
        lExpected.append('  Suppression Rules')
        lExpected.append('    Total                  :     6')
        lExpected.append('    Unused                 :     1')
        lExpected.append('')
        lExpected.append('  Warnings')
        lExpected.append('    Total                  :     5')
        lExpected.append('    Suppressed             :     4')
        lExpected.append('    Unsuppressed           :     1')
        lExpected.append('    Under Investigation    :     0')
        lExpected.append('    Multiply Suppressed    :     3')
        lExpected.append('')
        lExpected.append('='*80)

        oResults = suppression_results.apply_suppression_files('tests/vendor/microsemi/designer/warning_messages.log', 'microchip/designer/base/log', ['tests/subcommand/report/suppress_microsemi_designer_logfile.yaml'])

        lActual = display.build_report_summary_section(oResults)

        for iIndex, sLine in enumerate(lExpected):
            self.assertEqual(sLine, lActual[iIndex])

    def test_find_maximum_id_length(self):
        self.assertEqual(0, display.find_maximum_id_length([]))
        self.assertEqual(1, display.find_maximum_id_length([warning.LogWarning('1')]))
        self.assertEqual(13, display.find_maximum_id_length([warning.LogWarning('11111'), warning.LogWarning('1111111111111'), warning.LogWarning('1')]))

    @mock.patch('elfws.version.version', '0.1')
    @mock.patch('elfws.display.datetime')
    def test_build_results_lines(self, mock_datetime):
        mock_datetime.now.return_value = 'Some Date'
        oResults = suppression_results.create_results_without_suppression_file('tests/vendor/microsemi/designer/warning_messages.log', 'microchip/designer/base/log')

        lExpected = log_file.read_log_file('tests/elfws/show_output.txt')

        self.assertEqual(lExpected, display.build_results_lines(oResults))

    @mock.patch('sys.stdout')
    def test_print_lines(self, mock_stdout):
        display.print_lines(['first', 'second'])

        mock_stdout.write.assert_has_calls([mock.call('first'), mock.call('\n'), mock.call('second'), mock.call('\n')])

    def test_build_failure_summary(self):
        oResults = suppression_results.apply_suppression_files('tests/vendor/microsemi/designer/warning_messages.log', 'microchip/designer/base/log', ['tests/subcommand/report/suppress_microsemi_designer_logfile.yaml'])
        sExpected = 'ELFWS: 1 unsuppressed warning, 3 warnings suppressed by multiple rules, 1 unused suppression rule. See report.rpt'
        self.assertEqual(sExpected, display.build_failure_summary(oResults, 'report.rpt'))

    def test_describe_count(self):
        self.assertEqual([], display.describe_count(0, 'rule', 'rules'))
        self.assertEqual(['1 rule'], display.describe_count(1, 'rule', 'rules'))
        self.assertEqual(['2 rules'], display.describe_count(2, 'rule', 'rules'))

    def test_build_check_rules_lines_all_commented(self):
        oSupList = suppression_list.SuppressionList()
        oSupList.add_suppression(suppression.Suppression('A', 'x', 'jcl', 'why'))
        self.assertEqual(['ELFWS: sup.yaml is valid: 1 rule.'], display.build_check_rules_lines(['sup.yaml'], oSupList))

    def test_build_check_rules_lines_lists_rules_without_a_comment(self):
        oSupList = suppression_list.SuppressionList()
        oSupList.add_suppression(suppression.Suppression('A', 'x', 'jcl', 'why'))
        oSupList.add_suppression(suppression.Suppression('B', 'port unused', 'elfws', suppression.COMMENT_PLACEHOLDER))
        lExpected = ['ELFWS: sup.yaml is valid: 2 rules.', '', 'Rules without a comment:', '  B : port unused']
        self.assertEqual(lExpected, display.build_check_rules_lines(['sup.yaml'], oSupList))

    def test_ticket_lines_appear_only_when_rule_has_a_ticket(self):
        oSuppression = suppression.Suppression('A', 'port unused', 'jcl', 'why')
        self.assertNotIn('Suppression Ticket', '\n'.join(display.build_suppressed_warning_header(oSuppression)))
        self.assertNotIn('Ticket', '\n'.join(display.build_suppression_item(oSuppression)))

        oSuppression.ticket = 'ABC-123'
        lHeader = display.build_suppressed_warning_header(oSuppression, 2)
        self.assertEqual(['  Suppression Author  : jcl', '  Suppression Comment : why', '  Suppression Ticket  : ABC-123', '  Suppression Rule    : port unused'], lHeader[1:5])
        lItem = display.build_suppression_item(oSuppression, 4)
        self.assertEqual(['    Comment    : why', '    Ticket     : ABC-123'], lItem[3:5])

    def test_header_lists_every_suppression_file(self):
        oResults = suppression_results.SuppressionResults('some_log_file.log', 'some/parser', None, ['ip.yaml', 'project.yaml'], None)
        lActual = display.build_header(oResults)
        self.assertEqual(['Suppression Rule File : ip.yaml', '                        project.yaml'], lActual[5:7])

    def test_suppression_file_lines_appear_only_when_rule_has_one(self):
        oSuppression = suppression.Suppression('A', 'port unused', 'jcl', 'why')
        self.assertNotIn('File', '\n'.join(display.build_suppressed_warning_header(oSuppression)))
        self.assertNotIn('File', '\n'.join(display.build_suppression_item(oSuppression)))

        oSuppression.suppression_file = 'ip.yaml'
        lHeader = display.build_suppressed_warning_header(oSuppression, 2)
        self.assertEqual(['  Suppression File    : ip.yaml', '  Suppression Author  : jcl'], lHeader[1:3])
        lItem = display.build_suppression_item(oSuppression, 4)
        self.assertEqual(['    File       : ip.yaml', '    Warning ID : A'], lItem[0:2])

    def test_build_check_rules_lines_w_several_files(self):
        oSupList = suppression_list.SuppressionList()
        oSuppression = suppression.Suppression('A', 'port unused', suppression.NOT_SPECIFIED, suppression.NOT_SPECIFIED)
        oSuppression.suppression_file = 'ip.yaml'
        oSupList.add_suppression(oSuppression)
        lExpected = ['ELFWS: ip.yaml, project.yaml are valid: 1 rule.', '', 'Rules without a comment:', '  ip.yaml: A : port unused']
        self.assertEqual(lExpected, display.build_check_rules_lines(['ip.yaml', 'project.yaml'], oSupList))
