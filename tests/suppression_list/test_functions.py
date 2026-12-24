
import unittest

from elfws import suppression
from elfws import suppression_list

class testSuppressionListClassMethods(unittest.TestCase):

    def test_empty_suppression_list_creation(self):
        oSuppressionList = suppression_list.SuppressionList()
        self.assertEqual([], oSuppressionList.suppressions)

    def test_add_suppression_method(self):
        oSuppressionList = suppression_list.SuppressionList()

        oSuppressionList.add_suppression(suppression.Suppression('WID1'))
        oSuppressionList.add_suppression(suppression.Suppression('WID2'))

        self.assertEqual('WID1', oSuppressionList.suppressions[0].warning_id)
        self.assertEqual('WID2', oSuppressionList.suppressions[1].warning_id)

    def test_get_number_of_suppressions(self):

        oSuppressionList = suppression_list.SuppressionList()

        self.assertEqual(0, oSuppressionList.get_number_of_suppressions())

        oSuppressionList.add_suppression(suppression.Suppression('WID1'))

        self.assertEqual(1, oSuppressionList.get_number_of_suppressions())

        oSuppressionList.add_suppression(suppression.Suppression('WID2'))

        self.assertEqual(2, oSuppressionList.get_number_of_suppressions())

    def test_get_suppressions_which_suppressed_a_warning(self):

        oSuppressionList = suppression_list.SuppressionList()

        oSuppression = suppression.Suppression()
        oSuppression.add_suppressed_warning('Hello')
        oSuppression.add_suppressed_warning('Hello 2')
        oSuppressionList.add_suppression(oSuppression)

        oSuppression = suppression.Suppression()
        oSuppression.add_suppressed_warning('Goodbye')
        oSuppressionList.add_suppression(oSuppression)

        oSuppression = suppression.Suppression()
        oSuppressionList.add_suppression(oSuppression)

        lActual = oSuppressionList.get_suppressions_which_suppressed_a_warning()

        self.assertEqual(2, len(lActual))

        self.assertEqual('Hello', lActual[0].get_suppressed_warnings()[0])
        self.assertEqual('Hello 2', lActual[0].get_suppressed_warnings()[1])
        self.assertEqual('Goodbye', lActual[1].get_suppressed_warnings()[0])

    def test_get_suppressions_which_did_not_suppress_a_warning(self):

        oSuppressionList = suppression_list.SuppressionList()

        oSuppression = suppression.Suppression('Sup0')
        oSuppression.add_suppressed_warning('Hello')
        oSuppression.add_suppressed_warning('Hello 2')
        oSuppressionList.add_suppression(oSuppression)

        oSuppression = suppression.Suppression('Sup1')
        oSuppression.add_suppressed_warning('Goodbye')
        oSuppressionList.add_suppression(oSuppression)

        oSuppression = suppression.Suppression('Sup2')
        oSuppressionList.add_suppression(oSuppression)

        lActual = oSuppressionList.get_suppressions_which_did_not_suppress_a_warning()

        self.assertEqual(1, len(lActual))

        self.assertEqual('Sup2', lActual[0].get_warning_id())

    def test_get_investigate_suppression_rules(self):

        oSuppressionList = suppression_list.SuppressionList()

        oSuppression = suppression.Suppression('Sup0')
        oSuppression.add_suppressed_warning('Hello')
        oSuppression.add_suppressed_warning('Hello 2')
        oSuppressionList.add_suppression(oSuppression)

        oSuppression = suppression.Suppression('Sup1')
        oSuppression.add_suppressed_warning('Goodbye')
        oSuppression.investigate = 'Investigate1'
        oSuppressionList.add_suppression(oSuppression)

        oSuppression = suppression.Suppression('Sup2')
        oSuppression.add_suppressed_warning('Morning')
        oSuppression.investigate = 'Investigate2'
        oSuppressionList.add_suppression(oSuppression)

        lActual = oSuppressionList.get_investigate_suppression_rules()

        self.assertEqual(2, len(lActual))

        self.assertEqual('Sup1', lActual[0].get_warning_id())
        self.assertEqual('Sup2', lActual[1].get_warning_id())

    def test_get_suppressions_which_suppressed_a_warning_w_investigate_rules(self):

        oSuppressionList = suppression_list.SuppressionList()

        oSuppression = suppression.Suppression('Sup0')
        oSuppression.add_suppressed_warning('Hello')
        oSuppression.add_suppressed_warning('Hello 2')
        oSuppressionList.add_suppression(oSuppression)

        oSuppression = suppression.Suppression('Sup1')
        oSuppression.add_suppressed_warning('Goodbye')
        oSuppression.investigate = 'Investigate1'
        oSuppressionList.add_suppression(oSuppression)

        oSuppression = suppression.Suppression('Sup2')
        oSuppression.add_suppressed_warning('Tomorrow')
        oSuppression.investigate = 'Investigate2'
        oSuppressionList.add_suppression(oSuppression)

        oSuppression = suppression.Suppression('Sup3')
        oSuppression.add_suppressed_warning('Today')
        oSuppressionList.add_suppression(oSuppression)

        lActual = oSuppressionList.get_suppressions_which_suppressed_a_warning()

        self.assertEqual(2, len(lActual))

        self.assertEqual('Sup0', lActual[0].get_warning_id())
        self.assertEqual('Sup3', lActual[1].get_warning_id())

    def test_get_unexpectedly_unused_suppressions(self):
        oUsed = suppression.Suppression('A', 'used')
        oUsed.add_suppressed_warning('warning')
        oUnused = suppression.Suppression('B', 'unused')
        oAllowedToBeUnused = suppression.Suppression('C', 'allowed to be unused')
        oAllowedToBeUnused.set_options(['suppress_in_json_if_unmatched'])
        oSupList = suppression_list.SuppressionList()
        for oSuppression in [oUsed, oUnused, oAllowedToBeUnused]:
            oSupList.add_suppression(oSuppression)

        self.assertEqual([oUnused], oSupList.get_unexpectedly_unused_suppressions())

    def test_get_suppressions_without_a_comment(self):
        oCommented = suppression.Suppression('A', 'x', 'jcl', 'This is fine because...')
        oNoComment = suppression.Suppression('B', 'x', 'jcl', suppression.NOT_SPECIFIED)
        oPlaceholder = suppression.Suppression('C', 'x', 'elfws', suppression.COMMENT_PLACEHOLDER)
        oSupList = suppression_list.SuppressionList()
        for oSuppression in [oCommented, oNoComment, oPlaceholder]:
            oSupList.add_suppression(oSuppression)

        self.assertEqual([oNoComment, oPlaceholder], oSupList.get_suppressions_without_a_comment())
