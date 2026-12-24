
import unittest

from elfws import suppression
from elfws import suppression_file


def build_rule(dSup):
    oSupRule = suppression.Suppression('ID', 'msg')
    suppression_file.update_suppression_author(oSupRule, dSup)
    suppression_file.update_suppression_comment(oSupRule, dSup)
    suppression_file.update_suppression_ticket(oSupRule, dSup)
    suppression_file.update_suppression_investigate(oSupRule, dSup)
    suppression_file.update_suppression_options(oSupRule, dSup)
    return oSupRule


class test_update_suppression(unittest.TestCase):

    def test_missing_keys_use_defaults(self):
        oSupRule = build_rule({'msg': 'msg'})
        self.assertEqual('<None>', oSupRule.get_author())
        self.assertEqual('<None>', oSupRule.get_comment())
        self.assertFalse(oSupRule.get_investigate())
        self.assertEqual([], oSupRule.options)

    def test_present_keys_are_used(self):
        oSupRule = build_rule({'msg': 'msg', 'author': 'jcl', 'comment': 'why', 'investigate': True, 'options': ['opt']})
        self.assertEqual('jcl', oSupRule.get_author())
        self.assertEqual('why', oSupRule.get_comment())
        self.assertTrue(oSupRule.get_investigate())
        self.assertEqual(['opt'], oSupRule.options)

    def test_numbers_are_stored_as_text(self):
        oSupRule = build_rule({'msg': 'msg', 'author': 3, 'comment': 4.5})
        self.assertEqual('3', oSupRule.get_author())
        self.assertEqual('4.5', oSupRule.get_comment())

    def test_investigate_false_and_empty_options(self):
        oSupRule = build_rule({'msg': 'msg', 'investigate': False, 'options': []})
        self.assertFalse(oSupRule.get_investigate())
        self.assertEqual([], oSupRule.options)

    def test_ticket_defaults_to_no_ticket(self):
        oSupRule = build_rule({'msg': 'msg'})
        self.assertEqual('', oSupRule.get_ticket())
        self.assertFalse(oSupRule.has_ticket())

    def test_ticket_is_stored_as_text(self):
        oSupRule = build_rule({'msg': 'msg', 'ticket': 42})
        self.assertEqual('42', oSupRule.get_ticket())
        self.assertTrue(oSupRule.has_ticket())

