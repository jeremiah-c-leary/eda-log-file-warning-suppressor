import importlib.util
import os
import re
import sys

from elfws import error
from elfws.exit_code import ExitCode

REQUIRED_FUNCTIONS = ['is_logfile', 'extract_warnings']


def create_warning_list(lLogFile, sLogFileName, sParserName):
    '''
    Creates a warning list object from the provided logfile using the named parser.

    Parameters:

      lLogFile : (list of strings)

      sLogFileName : (string) used in error messages

      sParserName : (string) a built-in parser name or the path to a parser file

    Returns:  (warning list object)
    '''
    mParser = load_parser(sParserName)
    raise_if_parser_does_not_recognize_logfile(mParser, sParserName, lLogFile, sLogFileName)

    return mParser.extract_warnings(lLogFile)


def load_parser(sParserName):
    '''
    Finds, imports and checks the named parser.

    Parameters:

      sParserName : (string) a built-in parser name or the path to a parser file

    Returns:  (module)
    '''
    sParserPath = find_parser_path(sParserName)
    mParser = import_parser_module(sParserPath, sParserName)
    raise_if_parser_is_missing_functions(mParser, sParserName)

    return mParser


def find_parser_path(sParserName):
    if is_parser_file_path(sParserName):
        return find_user_parser_path(sParserName)
    return find_built_in_parser_path(sParserName)


def is_parser_file_path(sParserName):
    return sParserName.endswith('.py')


def find_user_parser_path(sParserName):
    if not os.path.isfile(sParserName):
        raise_parser_error('ERROR: Parser file ' + sParserName + ' does not exist.')
    return sParserName


def find_built_in_parser_path(sParserName):
    lParserNames = get_built_in_parser_names()
    if sParserName not in lParserNames:
        sMessage = build_unknown_parser_message(sParserName, lParserNames)
        raise_parser_error(sMessage)
    sParserPath = os.path.join(get_built_in_vendor_directory(), sParserName + '.py')

    return sParserPath


def get_built_in_parser_names():
    '''
    Lists the names of the built-in parsers, such as xilinx/vivado.

    Parameters:

      None

    Returns: (list of strings)
    '''
    lReturn = []
    sVendorDirectory = get_built_in_vendor_directory()
    for sVendor in get_vendors(sVendorDirectory):
        for sTool in get_tools(os.path.join(sVendorDirectory, sVendor)):
            lReturn.append(sVendor + '/' + sTool)

    return lReturn


def get_built_in_vendor_directory():
    return os.path.join(os.path.dirname(__file__), 'vendor')


def get_vendors(sVendorDirectory):
    '''
    Lists the vendor directories.

    Parameters:

      sVendorDirectory : (string)

    Returns: (list of strings) directory names, sorted
    '''
    lReturn = []
    for sListing in sorted(os.listdir(sVendorDirectory)):
        if sListing.startswith('__'):
            continue
        if os.path.isdir(os.path.join(sVendorDirectory, sListing)):
            lReturn.append(sListing)

    return lReturn


def get_tools(sVendorPath):
    '''
    Lists the parser files for a vendor.

    Parameters:

      sVendorPath : (string)

    Returns: (list of strings) file names without the .py extension, sorted
    '''
    lReturn = []
    for sListing in sorted(os.listdir(sVendorPath)):
        if not is_parser_file(sVendorPath, sListing):
            continue
        lReturn.append(remove_extension(sListing))

    return lReturn


def is_parser_file(sVendorPath, sListing):
    if sListing.startswith('__'):
        return False
    if sListing.startswith('.'):
        return False
    if sListing == 'utils.py':
        return False
    if not sListing.endswith('.py'):
        return False
    if not os.path.isfile(os.path.join(sVendorPath, sListing)):
        return False
    return True


def remove_extension(sString):
    return os.path.splitext(sString)[0]


def build_unknown_parser_message(sParserName, lParserNames):
    lLines = ['ERROR: No parser named ' + sParserName + '.  Available parsers:']
    for sName in lParserNames:
        lLines.append('  ' + sName)

    return '\n'.join(lLines)


def import_parser_module(sParserPath, sParserName):
    '''
    Imports a parser from its file.

    Parameters:

      sParserPath : (string)

      sParserName : (string) used in error messages

    Returns : (module)
    '''
    sAbsolutePath = os.path.abspath(sParserPath)
    sModuleName = 'elfws_parser_' + re.sub(r'\W', '_', sAbsolutePath)
    try:
        return execute_parser_module(sModuleName, sAbsolutePath)
    except Exception as e:
        sys.modules.pop(sModuleName, None)
        raise_parser_error('ERROR: Could not load parser ' + sParserName + ' : ' + repr(e))


def execute_parser_module(sModuleName, sAbsolutePath):
    oSpec = importlib.util.spec_from_file_location(sModuleName, sAbsolutePath)
    mParser = importlib.util.module_from_spec(oSpec)
    sys.modules[sModuleName] = mParser
    oSpec.loader.exec_module(mParser)

    return mParser


def raise_if_parser_is_missing_functions(mParser, sParserName):
    lMissing = find_missing_functions(mParser)
    if not has_missing_functions(lMissing):
        return
    raise_parser_error('ERROR: Parser ' + sParserName + ' is missing the required functions: ' + ', '.join(lMissing))


def find_missing_functions(mParser):
    lReturn = []
    for sFunction in REQUIRED_FUNCTIONS:
        if not callable(getattr(mParser, sFunction, None)):
            lReturn.append(sFunction)

    return lReturn


def has_missing_functions(lMissing):
    return len(lMissing) > 0


def raise_if_parser_does_not_recognize_logfile(mParser, sParserName, lLogFile, sLogFileName):
    if mParser.is_logfile(lLogFile):
        return
    raise_parser_error('ERROR: File ' + sLogFileName + ' is not recognized by parser ' + sParserName + '.')


def raise_parser_error(sMessage):
    raise error.ElfwsError(sMessage, ExitCode.NO_MATCHING_PARSER)
