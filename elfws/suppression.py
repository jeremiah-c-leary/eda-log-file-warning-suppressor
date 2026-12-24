from elfws import deprecation


NOT_SPECIFIED = '<None>'
COMMENT_PLACEHOLDER = '<Add justification why this warning can be suppressed.>'
SUPPRESS_IN_JSON_IF_UNMATCHED = 'suppress_in_json_if_unmatched'
KNOWN_OPTIONS = [SUPPRESS_IN_JSON_IF_UNMATCHED]


class Suppression():

    def __init__(self, warning_id=None, message=None, author=None, comment=None):
        self.warning_id = warning_id
        self.message = message
        self.author = author
        self.comment = comment
        self.ticket = ''
        self.suppression_file = ''
        self.investigate = False
        self.suppressed_warnings = []
        self.options = []

    def add_suppressed_warning(self, oWarning):
        self.suppressed_warnings.append(oWarning)

    def get_author(self):
        return self.author

    def get_comment(self):
        return self.comment

    def get_investigate(self):
        return self.investigate

    def get_message(self):
        return self.message

    def get_suppressed_warnings(self):
        return self.suppressed_warnings

    def get_warning_id(self):
        return self.warning_id

    def has_suppressed_a_warning(self):
        return len(self.suppressed_warnings) > 0

    def is_investigation_rule(self):
        return self.investigate

    def is_allowed_to_be_unused(self):
        return self.has_option(SUPPRESS_IN_JSON_IF_UNMATCHED)

    def has_comment(self):
        return self.comment not in [NOT_SPECIFIED, COMMENT_PLACEHOLDER]

    def get_ticket(self):
        return self.ticket

    def has_ticket(self):
        return self.ticket != ''

    def get_suppression_file(self):
        return self.suppression_file

    def has_suppression_file(self):
        return self.suppression_file != ''

    def has_option(self, sOption):
        return sOption in self.options

    def set_options(self, lOptions):
        self.options = lOptions


__getattr__ = deprecation.build_module_getattr(__name__, {'create': Suppression})
