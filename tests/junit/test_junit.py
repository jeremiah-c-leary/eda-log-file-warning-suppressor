
import os
from pathlib import Path
import unittest
from unittest import mock

from elfws import __main__
from elfws import log_file

sWarningFile = os.path.join(Path(__file__).parent, 'warning_messages.rpt')

sXmlFile = 'deleteme.xml'

class test_arguments(unittest.TestCase):

    def setUp(self):
        if os.path.isfile(sXmlFile):
            os.remove(sXmlFile)
    
    def tearDown(self):
        if os.path.isfile(sXmlFile):
            os.remove(sXmlFile)

    @mock.patch('sys.argv', ['elfws', 'show', '--parser', 'microchip/designer/base/log', sWarningFile, '--junit', sXmlFile])
    @mock.patch('sys.stdout')
    def test_report_w_junit_output(self, mockStdout):
        with self.assertRaises(SystemExit) as oContext:
            __main__.main()

        self.assertEqual(oContext.exception.code, 7)

        lExpected = log_file.read_log_file(os.path.join(os.path.dirname(__file__), 'junit_output.xml'))
        lActual = log_file.read_log_file(sXmlFile)

        self.assertEqual(len(lExpected), len(lActual))
        for iIndex, sLine in enumerate(lExpected):
            if not iIndex == 1:
                self.assertEqual(sLine, lActual[iIndex])

