
import os
import sys
import tempfile
import unittest

from elfws import error
from elfws import parser_loader


sParserTemplate = '''
from elfws import warning
from elfws import warning_list


def get_vendor():
    return ['Test']


def get_tool_name():
    return '{name}'


def is_logfile(lFile):
    return lFile[0].startswith('{banner}')


def extract_warnings(lFile):
    oReturn = warning_list.WarningList()
    oReturn.add_warning(warning.LogWarning('{name}', 'parsed by {name}', None, 1))
    return oReturn
'''


def write_file(sPath, sContent):
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    with open(sPath, 'w') as oFile:
        oFile.write(sContent)


class test_parser_loading(unittest.TestCase):

    def setUp(self):
        self.oTempDir = tempfile.TemporaryDirectory()
        self.sVendorDir = self.oTempDir.name

    def tearDown(self):
        self.oTempDir.cleanup()

    def test_get_parser_files_only_returns_python_files(self):
        sToolDir = os.path.join(self.sVendorDir, 'test_vendor')
        write_file(os.path.join(sToolDir, 'parser.py'), '')
        write_file(os.path.join(sToolDir, 'README.md'), '')
        write_file(os.path.join(sToolDir, 'parser.py~'), '')
        write_file(os.path.join(sToolDir, 'notes.txt'), '')
        write_file(os.path.join(sToolDir, 'subdir.py', 'x.py'), '')
        self.assertEqual(['parser'], parser_loader.get_parser_files(sToolDir))

    def write_parser(self, sFileName, sContent):
        sPath = os.path.join(self.sVendorDir, sFileName)
        write_file(sPath, sContent)
        return sPath

    def test_user_parser_is_loaded_by_path(self):
        sParser = self.write_parser('my_parser.py', sParserTemplate.format(name='mine', banner='Microsemi Libero Software'))
        oWarnList = parser_loader.create_warning_list(['Microsemi Libero Software'], 'logfile', sParser)
        self.assertEqual('mine', oWarnList.get_warnings()[0].get_id())

    def test_user_parser_does_not_need_vendor_or_tool_name(self):
        sContent = sParserTemplate.format(name='mine', banner='Log').split('def is_logfile')[1]
        sParser = self.write_parser('minimal.py', 'from elfws import warning\nfrom elfws import warning_list\n\n\ndef is_logfile' + sContent)
        oWarnList = parser_loader.create_warning_list(['Log'], 'logfile', sParser)
        self.assertEqual(1, oWarnList.get_number_of_warnings())

    def test_missing_user_parser_file(self):
        sParser = os.path.join(self.sVendorDir, 'does_not_exist.py')
        with self.assertRaises(error.ElfwsError) as oContext:
            parser_loader.load_parser(sParser)
        self.assertEqual(2, oContext.exception.iExitCode)
        self.assertEqual('ERROR: Parser file ' + sParser + ' does not exist.', str(oContext.exception))

    def test_broken_parser_is_an_error(self):
        sParser = self.write_parser('broken.py', 'def is_logfile(:\n')
        with self.assertRaises(error.ElfwsError) as oContext:
            parser_loader.load_parser(sParser)
        self.assertEqual(2, oContext.exception.iExitCode)
        self.assertTrue(str(oContext.exception).startswith('ERROR: Could not load parser ' + sParser + ' : SyntaxError('))

    def test_parser_missing_required_functions_is_an_error(self):
        for sContent, sMissing in [('def is_logfile(lFile):\n    return True\n', 'extract_warnings'),
                                   ('extract_warnings = 1\n', 'is_logfile, extract_warnings')]:
            with self.subTest(missing=sMissing):
                sParser = self.write_parser('partial.py', sContent)
                with self.assertRaises(error.ElfwsError) as oContext:
                    parser_loader.load_parser(sParser)
                self.assertEqual(2, oContext.exception.iExitCode)
                self.assertEqual('ERROR: Parser ' + sParser + ' is missing the required functions: ' + sMissing, str(oContext.exception))

    def test_user_parser_that_does_not_recognize_the_log_is_an_error(self):
        sParser = self.write_parser('other.py', sParserTemplate.format(name='other', banner='Something Else'))
        with self.assertRaises(error.ElfwsError) as oContext:
            parser_loader.create_warning_list(['Microsemi Libero Software'], 'logfile', sParser)
        self.assertEqual('ERROR: File logfile is not recognized by parser ' + sParser + '.', str(oContext.exception))

    def test_parsers_are_registered_under_unique_module_names(self):
        sToolA = self.write_parser(os.path.join('vendor_a', 'tool.py'), sParserTemplate.format(name='a', banner='A'))
        sToolB = self.write_parser(os.path.join('vendor_b', 'tool.py'), sParserTemplate.format(name='b', banner='B'))
        mToolA = parser_loader.load_parser(sToolA)
        mToolB = parser_loader.load_parser(sToolB)
        self.assertNotEqual(mToolA.__name__, mToolB.__name__)
        self.assertIs(sys.modules[mToolA.__name__], mToolA)
        self.assertIs(sys.modules[mToolB.__name__], mToolB)
        self.assertEqual('a', mToolA.get_tool_name())
        self.assertEqual('b', mToolB.get_tool_name())
