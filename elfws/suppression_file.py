import re
import yaml

from elfws import error
from elfws import suppression
from elfws import suppression_list
from elfws.exit_code import ExitCode

ALLOWED_RULE_KEYS = ['author', 'comment', 'investigate', 'msg', 'options', 'ticket']


def read_suppression_files(lFileNames):
    '''
    Reads every suppression file and combines their rules into one suppression list.

    When there are several files, each rule and each error is labelled with the file it came from.

    Parameters:

       lFileNames : (list of strings)

    Returns:  suppression list object
    '''
    oExtractor = SuppressionRuleExtractor()
    lRules = []
    for sFileName in lFileNames:
        dSuppression = read_suppression_file(sFileName)
        sFileLabel = choose_file_label(sFileName, lFileNames)
        lRules.extend(oExtractor.extract_rules_from_file(sFileLabel, dSuppression))
    raise_if_suppression_file_has_errors(oExtractor.lErrors)

    return build_suppression_list(lRules)


def read_suppression_file(sFileName):
    '''
    Attempts to read the suppression file and return an list of rules.

    Parameters:

       sFileName : (String)

    Returns:  dictionary
    '''
    try:
        return replace_missing_with_default(load_yaml_file(sFileName), {})
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as e:
        raise_suppression_file_error(e)


def load_yaml_file(sFileName):
    with open(sFileName) as yaml_file:
        return yaml.safe_load(yaml_file)


def raise_suppression_file_error(oError):
    raise error.ElfwsError(str(oError), ExitCode.SUPPRESSION_FILE_ERROR)


def create_suppression_list(dSuppression):
    '''
    Processes a given dictionary and returns a suppression list object.

    If any rule is malformed, every problem found is printed and the
    program exits with code 1 (suppression file error).

    Parameters:

        dSuppression : (dict)

    Returns:  suppression list object
    '''
    oExtractor = SuppressionRuleExtractor()
    lRules = oExtractor.extract_rules(dSuppression)
    raise_if_suppression_file_has_errors(oExtractor.lErrors)
    return build_suppression_list(lRules)


class SuppressionRuleExtractor():
    '''
    Extracts suppression rules from a suppression file.

    Every problem found is recorded in lErrors, so all of them can be
    reported together instead of stopping at the first one.
    '''

    def __init__(self):
        self.lErrors = []
        self.dRuleLocations = {}
        self.sFileLabel = ''

    def extract_rules_from_file(self, sFileLabel, dSuppression):
        self.sFileLabel = sFileLabel
        return self.extract_rules(dSuppression)

    def extract_rules(self, dSuppression):
        if not is_mapping(dSuppression):
            self.add_error([], 'suppression file must contain a mapping with a "suppress" key')
            return []
        if not has_suppress_section(dSuppression):
            return []
        return self.search_group(dSuppression['suppress'], ['suppress'])

    def search_group(self, dGroup, lPath):
        '''
        Searches a group, and the groups nested in it, for rules keys.

        Parameters:

            dGroup : (dict)

            lPath : (list of strings) keys leading to the group, used in error messages

        Returns: list of suppression rules
        '''
        if is_missing(dGroup):
            return []
        if not is_mapping(dGroup):
            self.add_error(lPath, 'expected a group or "rules" key, found ' + repr(dGroup))
            return []

        lReturn = []
        for sKey in list(dGroup.keys()):
            lReturn.extend(self.search_key(dGroup, sKey, lPath))
        return lReturn

    def search_key(self, dGroup, sKey, lPath):
        lKeyPath = lPath + [str(sKey)]
        if is_rules_key(sKey):
            return self.extract_rules_section(dGroup[sKey], lKeyPath)
        return self.search_group(dGroup[sKey], lKeyPath)

    def extract_rules_section(self, dRules, lPath):
        if is_missing(dRules):
            return []
        if not is_mapping(dRules):
            self.add_error(lPath, 'expected warning ids, found ' + repr(dRules))
            return []

        lReturn = []
        for sId in list(dRules.keys()):
            lIdPath = lPath + [str(sId)]
            lReturn.extend(self.extract_rules_for_warning_id(sId, dRules[sId], lIdPath))
        return lReturn

    def extract_rules_for_warning_id(self, sId, lRules, lPath):
        if not is_list(lRules):
            self.add_error(lPath, 'expected a list of rules, found ' + repr(lRules))
            return []

        lReturn = []
        for iIndex, dSup in enumerate(lRules):
            lRulePath = add_index_to_path(lPath, iIndex)
            if self.validate_rule(sId, dSup, lRulePath):
                lReturn.append(self.create_rule(sId, dSup))
        return lReturn

    def validate_rule(self, sId, dSup, lPath):
        if not self.validate_rule_structure(dSup, lPath):
            return False
        if not self.validate_rule_contents(dSup, lPath):
            return False
        if not self.validate_rule_regular_expressions(sId, dSup, lPath):
            return False
        return self.validate_rule_is_unique(sId, dSup, lPath)

    def validate_rule_structure(self, dSup, lPath):
        if not is_mapping(dSup):
            self.add_error(lPath, 'expected a rule with a "msg" key, found ' + repr(dSup))
            return False
        if not has_message(dSup):
            self.add_error(lPath, 'rule is missing the required "msg" key')
            return False
        return True

    def validate_rule_contents(self, dSup, lPath):
        fKeysValid = self.validate_rule_keys(dSup, lPath)
        fValuesValid = self.validate_rule_values(dSup, lPath)
        return fKeysValid and fValuesValid

    def validate_rule_keys(self, dSup, lPath):
        fValid = True
        for sKey in find_unknown_keys(dSup):
            self.add_error(lPath, 'unknown key ' + repr(sKey) + ' (allowed keys: ' + ', '.join(ALLOWED_RULE_KEYS) + ')')
            fValid = False
        return fValid

    def validate_rule_values(self, dSup, lPath):
        lValid = []
        lValid.append(self.validate_text_value(dSup, 'msg', lPath))
        lValid.append(self.validate_text_value(dSup, 'author', lPath))
        lValid.append(self.validate_text_value(dSup, 'comment', lPath))
        lValid.append(self.validate_text_value(dSup, 'ticket', lPath))
        lValid.append(self.validate_investigate_value(dSup, lPath))
        lValid.append(self.validate_options_value(dSup, lPath))
        return all(lValid)

    def validate_text_value(self, dSup, sKey, lPath):
        if not has_key(dSup, sKey):
            return True
        if is_text(dSup[sKey]):
            return True
        self.add_error(lPath, sKey + ' must be text, found ' + repr(dSup[sKey]))
        return False

    def validate_investigate_value(self, dSup, lPath):
        if not has_key(dSup, 'investigate'):
            return True
        if is_boolean(dSup['investigate']):
            return True
        self.add_error(lPath, 'investigate must be true or false, found ' + repr(dSup['investigate']))
        return False

    def validate_options_value(self, dSup, lPath):
        if not has_key(dSup, 'options'):
            return True
        if not is_list(dSup['options']):
            self.add_error(lPath, 'options must be a list, found ' + repr(dSup['options']))
            return False
        return self.validate_each_option(dSup['options'], lPath)

    def validate_each_option(self, lOptions, lPath):
        fValid = True
        for oOption in lOptions:
            if not is_known_option(oOption):
                self.add_error(lPath, 'unknown option ' + repr(oOption) + ' (known options: ' + ', '.join(suppression.KNOWN_OPTIONS) + ')')
                fValid = False
        return fValid

    def validate_rule_regular_expressions(self, sId, dSup, lPath):
        fIdValid = self.validate_regular_expression(str(sId), 'warning id', lPath)
        fMessageValid = self.validate_regular_expression(str(dSup['msg']), 'msg', lPath)
        return fIdValid and fMessageValid

    def validate_regular_expression(self, sRegex, sField, lPath):
        try:
            re.compile(sRegex)
        except re.error as e:
            self.add_error(lPath, 'invalid regular expression in ' + sField + ' ' + repr(sRegex) + ': ' + str(e))
            return False
        return True

    def validate_rule_is_unique(self, sId, dSup, lPath):
        tRuleKey = (str(sId), str(dSup['msg']))
        if not self.has_seen_rule(tRuleKey):
            self.dRuleLocations[tRuleKey] = self.format_location(lPath)
            return True
        self.add_error(lPath, 'duplicate of the rule at ' + self.dRuleLocations[tRuleKey] + ' (same warning id and msg)')
        return False

    def has_seen_rule(self, tRuleKey):
        return tRuleKey in self.dRuleLocations

    def add_error(self, lPath, sMessage):
        lParts = self.build_location_parts(lPath)
        lParts.append(sMessage)
        self.lErrors.append(': '.join(lParts))

    def format_location(self, lPath):
        lParts = self.build_location_parts(lPath)
        return ': '.join(lParts)

    def build_location_parts(self, lPath):
        '''
        Builds the parts describing where in the suppression files a problem was found.

        Parameters:

            lPath : (list of strings) keys leading to the problem

        Returns: (list of strings) the file label, when there is one, and the path, when there is one
        '''
        lReturn = []
        if self.has_file_label():
            lReturn.append(self.sFileLabel)
        if has_path(lPath):
            lReturn.append(format_path(lPath))

        return lReturn

    def has_file_label(self):
        return self.sFileLabel != ''

    def create_rule(self, sId, dSup):
        oSupRule = create_suppression_rule(sId, dSup)
        oSupRule.suppression_file = self.sFileLabel
        return oSupRule


def raise_if_suppression_file_has_errors(lErrors):
    '''
    Raises an error describing every suppression file problem, if there are any.

    Parameters:

        lErrors : (list of strings)

    Returns: Nothing
    '''
    if not has_errors(lErrors):
        return
    sMessage = format_suppression_file_errors(lErrors)
    raise error.ElfwsError(sMessage, ExitCode.SUPPRESSION_FILE_ERROR)


def format_suppression_file_errors(lErrors):
    lLines = []
    for sError in lErrors:
        lLines.append('ERROR: Suppression file: ' + sError)
    return '\n'.join(lLines)


def build_suppression_list(lRules):
    oReturn = suppression_list.SuppressionList()
    for oRule in lRules:
        oReturn.add_suppression(oRule)
    return oReturn


def create_suppression_rule(sId, dSup):
    oSupRule = suppression.Suppression(str(sId), str(dSup['msg']))
    update_suppression_author(oSupRule, dSup)
    update_suppression_comment(oSupRule, dSup)
    update_suppression_ticket(oSupRule, dSup)
    update_suppression_investigate(oSupRule, dSup)
    update_suppression_options(oSupRule, dSup)
    return oSupRule


def choose_file_label(sFileName, lFileNames):
    if not has_several_files(lFileNames):
        return ''
    return sFileName


def has_several_files(lFileNames):
    return len(lFileNames) > 1


def has_path(lPath):
    return len(lPath) > 0


def format_path(lPath):
    return ' -> '.join(lPath)


def add_index_to_path(lPath, iIndex):
    return lPath[:-1] + [lPath[-1] + '[' + str(iIndex) + ']']


def has_errors(lErrors):
    return len(lErrors) > 0


def has_suppress_section(dSuppression):
    return not is_missing(dSuppression.get('suppress'))


def has_message(dSup):
    return not is_missing(dSup.get('msg'))


def is_rules_key(sKey):
    return sKey == 'rules'


def is_mapping(oValue):
    return isinstance(oValue, dict)


def is_list(oValue):
    return isinstance(oValue, list)


def update_suppression_author(oSupRule, dSup):
    oAuthor = dSup.get('author', suppression.NOT_SPECIFIED)
    oSupRule.author = str(oAuthor)


def update_suppression_comment(oSupRule, dSup):
    oComment = dSup.get('comment', suppression.NOT_SPECIFIED)
    oSupRule.comment = str(oComment)


def update_suppression_ticket(oSupRule, dSup):
    oTicket = dSup.get('ticket', '')
    oSupRule.ticket = str(oTicket)


def update_suppression_investigate(oSupRule, dSup):
    '''
    Updates the suppression rule based on the investigate key.

    Parameters:

        oSupRule : (suppression rule object)

        dSup : (dictionary)

    Returns: Nothing
    '''
    oSupRule.investigate = bool(dSup.get('investigate', False))


def update_suppression_options(oSupRule, dSup):
    '''
    Updates the suppression rule based on the option key.

    Parameters:

        oSupRule : (suppression rule object)

        dSup : (dictionary)

    Returns: Nothing
    '''
    oSupRule.set_options(replace_missing_with_default(dSup.get('options'), []))


def replace_missing_with_default(oValue, oDefault):
    if is_missing(oValue):
        return oDefault
    return oValue


def find_unknown_keys(dSup):
    return [sKey for sKey in dSup if sKey not in ALLOWED_RULE_KEYS]


def has_key(dSup, sKey):
    return sKey in dSup


def is_text(oValue):
    if is_boolean(oValue):
        return False
    return isinstance(oValue, (str, int, float))


def is_boolean(oValue):
    return isinstance(oValue, bool)


def is_known_option(oOption):
    return oOption in suppression.KNOWN_OPTIONS


def is_missing(oValue):
    return oValue is None
