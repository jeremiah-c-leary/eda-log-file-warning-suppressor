from elfws import deprecation


class SuppressionList():

    def __init__(self):
        self.suppressions = []

    def add_suppression(self, oSuppression):
        self.suppressions.append(oSuppression)

    def get_number_of_suppressions(self):
        return len(self.suppressions)

    def get_suppressions(self):
        return self.suppressions

    def get_suppressions_which_suppressed_a_warning(self):
        lReturn = []
        for oSup in self.suppressions:
            if oSup.has_suppressed_a_warning() and not oSup.is_investigation_rule():
                lReturn.append(oSup)
        return lReturn

    def get_unexpectedly_unused_suppressions(self):
        lReturn = []
        for oSup in self.get_suppressions_which_did_not_suppress_a_warning():
            if not oSup.is_allowed_to_be_unused():
                lReturn.append(oSup)
        return lReturn

    def get_suppressions_which_did_not_suppress_a_warning(self):
        lReturn = []
        for oSup in self.suppressions:
            if not oSup.has_suppressed_a_warning():
                lReturn.append(oSup)
        return lReturn

    def get_suppressions_without_a_comment(self):
        lReturn = []
        for oSup in self.suppressions:
            if not oSup.has_comment():
                lReturn.append(oSup)
        return lReturn

    def get_investigate_suppression_rules(self):
        lReturn = []
        for oSup in self.suppressions:
            if oSup.is_investigation_rule() and oSup.has_suppressed_a_warning():
                lReturn.append(oSup)
        return lReturn


__getattr__ = deprecation.build_module_getattr(__name__, {'create': SuppressionList})
