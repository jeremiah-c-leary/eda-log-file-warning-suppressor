import unittest

from elfws import error
from elfws import suppression_file

sIpFile = 'tests/suppression_file/multiple/ip.yaml'
sProjectFile = 'tests/suppression_file/multiple/project.yaml'


class test_read_suppression_files(unittest.TestCase):

    def assert_raises_errors(self, lFileNames, lExpectedErrors):
        with self.assertRaises(error.ElfwsError) as oContext:
            suppression_file.read_suppression_files(lFileNames)
        self.assertEqual(1, oContext.exception.iExitCode)
        sMessage = str(oContext.exception)
        for sError in lExpectedErrors:
            self.assertIn(sError, sMessage)

    def test_rules_from_every_file_are_combined(self):
        oSupList = suppression_file.read_suppression_files([sIpFile, sProjectFile])
        lActual = []
        for oSup in oSupList.get_suppressions():
            lActual.append([oSup.get_suppression_file(), oSup.get_warning_id(), oSup.get_message()])
        self.assertEqual([
            [sIpFile, 'DEF1234', 'This is a warning'],
            [sProjectFile, 'NO_ID', 'This is a warning without an ID'],
            [sProjectFile, 'NO_ID', 'never matches'],
        ], lActual)

    def test_single_file_rules_are_not_labelled(self):
        oSupList = suppression_file.read_suppression_files([sProjectFile])
        for oSup in oSupList.get_suppressions():
            self.assertFalse(oSup.has_suppression_file())

    def test_errors_name_the_file(self):
        self.assert_raises_errors([sIpFile, 'tests/suppression_file/multiple/project_w_errors.yaml'], [
            'ERROR: Suppression file: tests/suppression_file/multiple/project_w_errors.yaml: suppress -> rules -> NO_ID[0]: unknown key \'coment\'',
        ])

    def test_single_file_errors_do_not_name_the_file(self):
        with self.assertRaises(error.ElfwsError) as oContext:
            suppression_file.read_suppression_files(['tests/suppression_file/multiple/project_w_errors.yaml'])
        self.assertTrue(str(oContext.exception).startswith('ERROR: Suppression file: suppress -> rules -> NO_ID[0]: unknown key'))

    def test_duplicate_across_files_is_an_error(self):
        self.assert_raises_errors([sIpFile, 'tests/suppression_file/multiple/project_w_duplicate.yaml'], [
            'tests/suppression_file/multiple/project_w_duplicate.yaml: suppress -> rules -> DEF1234[0]: duplicate of the rule at ' + sIpFile + ': suppress -> rules -> DEF1234[0] (same warning id and msg)',
        ])

    def test_same_file_given_twice_is_reported_as_duplicates(self):
        self.assert_raises_errors([sIpFile, sIpFile], ['duplicate of the rule at ' + sIpFile + ': suppress -> rules -> DEF1234[0]'])

    def test_file_without_a_mapping_is_named(self):
        self.assert_raises_errors([sIpFile, 'tests/suppression_file/multiple/not_a_mapping.yaml'], [
            'ERROR: Suppression file: tests/suppression_file/multiple/not_a_mapping.yaml: suppression file must contain a mapping with a "suppress" key',
        ])

    def test_missing_file_is_an_error(self):
        self.assert_raises_errors([sIpFile, 'tests/suppression_file/multiple/does_not_exist.yaml'], ['does_not_exist.yaml'])
