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
    Imports and checks the named parser.

    Parameters:

      sParserName : (string) a built-in parser name or the path to a parser file

    Returns:  (module)
    '''
    mParser = import_parser(sParserName)
    raise_if_parser_is_missing_functions(mParser, sParserName)

    return mParser


def import_parser(sParserName):
    if is_parser_file_path(sParserName):
        return import_user_parser(sParserName)
    return import_built_in_parser(sParserName)


def is_parser_file_path(sParserName):
    return sParserName.endswith('.py')


def import_user_parser(sParserName):
    '''
    Imports a user parser from its file.

    Parameters:

      sParserName : (string) the path to the parser file

    Returns : (module)
    '''
    if not os.path.isfile(sParserName):
        raise_parser_error('ERROR: Parser file ' + sParserName + ' does not exist.')
    sAbsolutePath = os.path.abspath(sParserName)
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


def import_built_in_parser(sParserName):
    '''
    Imports a built-in parser as a package module, so it can import the helpers in its own version directory.

    Parameters:

      sParserName : (string) for example amd/vivado/base/runme

    Returns : (module)
    '''
    lParserNames = get_built_in_parser_names()
    if sParserName not in lParserNames:
        sMessage = build_unknown_parser_message(sParserName, lParserNames)
        raise_parser_error(sMessage)
    sModuleName = 'elfws.vendor.' + sParserName.replace('/', '.')

    return importlib.import_module(sModuleName)


def get_built_in_parser_names():
    '''
    Lists the names of the built-in parsers: vendor/tool/version/artifact, such as amd/vivado/base/runme.

    Parameters:

      None

    Returns: (list of strings) sorted
    '''
    lReturn = []
    for sToolName in find_built_in_tool_names():
        for sVersion in get_directories(build_built_in_path(sToolName)):
            sVersionName = sToolName + '/' + sVersion
            lReturn.extend(build_parser_names(sVersionName))

    return lReturn


def find_built_in_tool_names():
    lReturn = []
    sVendorDirectory = get_built_in_vendor_directory()
    for sVendor in get_directories(sVendorDirectory):
        for sTool in get_directories(os.path.join(sVendorDirectory, sVendor)):
            lReturn.append(sVendor + '/' + sTool)

    return lReturn


def get_directories(sDirectory):
    '''
    Lists the directories in a directory, ignoring Python's own, such as __pycache__.

    Parameters:

      sDirectory : (string)

    Returns: (list of strings) directory names, sorted
    '''
    lReturn = []
    for sListing in sorted(os.listdir(sDirectory)):
        if sListing.startswith('__'):
            continue
        if os.path.isdir(os.path.join(sDirectory, sListing)):
            lReturn.append(sListing)

    return lReturn


def build_parser_names(sVersionName):
    lReturn = []
    for sArtifact in get_parser_files(build_built_in_path(sVersionName)):
        lReturn.append(sVersionName + '/' + sArtifact)

    return lReturn


def build_built_in_path(sName):
    lParts = sName.split('/')
    return os.path.join(get_built_in_vendor_directory(), *lParts)


def get_built_in_vendor_directory():
    return os.path.join(os.path.dirname(__file__), 'vendor')


def get_parser_files(sDirectory):
    '''
    Lists the parser files in a version directory.

    Parameters:

      sDirectory : (string)

    Returns: (list of strings) file names without the .py extension, sorted
    '''
    lReturn = []
    for sListing in sorted(os.listdir(sDirectory)):
        if not is_parser_file(sDirectory, sListing):
            continue
        lReturn.append(remove_extension(sListing))

    return lReturn


def is_parser_file(sDirectory, sListing):
    if sListing.startswith('__'):
        return False
    if sListing.startswith('.'):
        return False
    if sListing == 'utils.py':
        return False
    if not sListing.endswith('.py'):
        return False
    if not os.path.isfile(os.path.join(sDirectory, sListing)):
        return False
    return True


def remove_extension(sString):
    return os.path.splitext(sString)[0]


def build_unknown_parser_message(sParserName, lParserNames):
    lLines = ['ERROR: No parser named ' + sParserName + '.  Available parsers:']
    for sName in lParserNames:
        lLines.append('  ' + sName)

    return '\n'.join(lLines)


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
