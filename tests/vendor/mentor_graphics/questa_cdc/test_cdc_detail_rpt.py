
import os
import unittest

from elfws.vendor.siemens.questa_cdc.base import cdc_detail as tool
from tests import test_utils

lLogFile = test_utils.read_file(os.path.join(os.path.dirname(__file__), 'cdc_detail.rpt'))


class testFunctions(unittest.TestCase):

    def test_extract_warnings(self):
        oWarningList = tool.extract_warnings(lLogFile)

        oWarning = oWarningList.warnings[0]
        self.assertEqual('inferred_clock', oWarning.get_id())
        self.assertEqual(' 2. Inferred                      :(1)', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(33, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[1]
        self.assertEqual('inferred_reset', oWarning.get_id())
        self.assertEqual(' 2. Inferred                      :(1)', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(45, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[2]
        self.assertEqual('cdc_violations', oWarning.get_id())
        self.assertEqual('name of first violation cdc check  (2)', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(57, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[3]
        self.assertEqual('cdc_violations', oWarning.get_id())
        self.assertEqual('name of second violation cdc check (1)', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(58, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[4]
        self.assertEqual('cdc_cautions', oWarning.get_id())
        self.assertEqual('name of first caution cdc check  (2)', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(62, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[5]
        self.assertEqual('cdc_cautions', oWarning.get_id())
        self.assertEqual('name of second caution cdc check (1)', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(63, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[6]
        self.assertEqual('cdc_evaluations', oWarning.get_id())
        self.assertEqual('name of first evaluation cdc check  (2)', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(67, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[7]
        self.assertEqual('cdc_evaluations', oWarning.get_id())
        self.assertEqual('name of second evaluation cdc check (1)', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(68, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[8]
        self.assertEqual('empty_modules', oWarning.get_id())
        self.assertEqual('Number of Empty Modules      = 10', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(96, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[9]
        self.assertEqual('unresolved_modules', oWarning.get_id())
        self.assertEqual('Number of Unresolved Modules = 5', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(98, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[10]
        self.assertEqual('non_user_defined_port_domain', oWarning.get_id())
        self.assertEqual('O_B       output                 { domain_b }    QuestaCDC', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(108, oWarning.get_linenumber())

        oWarning = oWarningList.warnings[11]
        self.assertEqual('non_user_defined_port_domain', oWarning.get_id())
        self.assertEqual('I_B       input                  { domain_a }    QuestaCDC', oWarning.get_message())
        self.assertEqual(None, oWarning.get_filename())
        self.assertEqual(109, oWarning.get_linenumber())

        self.assertEqual(12, len(oWarningList.warnings))

    def test_is_logfile(self):
        lLogFile = []
        lLogFile.append('===========================================')
        lLogFile.append('Questa CDC Version')
        lLogFile.append('Clock Domain Crossing Analysis Report.')
        lLogFile.append('')

        self.assertTrue(tool.is_logfile(lLogFile))

        lLogFile = []
        lLogFile.append('===========================================')
        lLogFile.append('Lint Check Report')
        lLogFile.append('uesta Lint  Version')
        lLogFile.append('')

        self.assertFalse(tool.is_logfile(lLogFile))

        lLogFile = []
        lLogFile.append('')
        lLogFile.append('')
        lLogFile.append('')
        lLogFile.append('Questa CDC Version')
        lLogFile.append('')
        lLogFile.append('')
        lLogFile.append('')
        lLogFile.append('')
        lLogFile.append('')
        lLogFile.append('')
        lLogFile.append('')
        lLogFile.append('')
        lLogFile.append('')

        self.assertFalse(tool.is_logfile(lLogFile))


    def test_get_vendor(self):
        self.assertEqual(['Siemens', 'Mentor Graphics'], tool.get_vendor())

    def test_get_tool_name(self):
        self.assertEqual('questa_cdc', tool.get_tool_name())
