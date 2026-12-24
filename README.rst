EDA Log File Warning Suppressor (ELFWS)
=======================================

**Suppresses warnings in EDA logfiles.**

.. image:: https://img.shields.io/github/tag/jeremiah-c-leary/eda-log-file-warning-suppressor.svg?style=flat-square
   :target: https://github.com/jeremiah-c-leary/eda-log-file-warning-suppressor
   :alt: Github Release
.. image:: https://img.shields.io/pypi/v/elfws.svg?style=flat-square
   :target: https://pypi.python.org/pypi/elfws
   :alt: PyPI Version
.. image:: https://img.shields.io/github/actions/workflow/status/jeremiah-c-leary/eda-log-file-warning-suppressor/main.yml?branch=master&style=flat-square
   :target: https://github.com/jeremiah-c-leary/eda-log-file-warning-suppressor/actions/workflows/main.yml
   :alt: Build Status
.. image:: https://img.shields.io/codecov/c/github/jeremiah-c-leary/eda-log-file-warning-suppressor/master.svg?style=flat-square
   :target: https://codecov.io/github/jeremiah-c-leary/eda-log-file-warning-suppressor
   :alt: Test Coverage
.. image:: https://img.shields.io/readthedocs/eda-log-file-warning-suppressor.svg?style=flat-square
   :target: http://eda-log-file-warning-suppressor.readthedocs.io/en/latest/index.html
   :alt: Read The Docs
.. image:: https://api.codacy.com/project/badge/Grade/3ecbff706c6640fcae47b003b74c71dd
   :target: https://www.codacy.com/manual/jeremiah-c-leary/eda-log-file-warning-suppressor?utm_source=github.com&amp;utm_medium=referral&amp;utm_content=jeremiah-c-leary/eda-log-file-warning-suppressor&amp;utm_campaign=Badge_Grade
   :alt: Codacy
.. image:: https://api.codeclimate.com/v1/badges/6d41bcbece1f25056bdb/maintainability
   :target: https://codeclimate.com/github/jeremiah-c-leary/logfile-warning-suppressor/maintainability
   :alt: Maintainability



Table of Contents
-----------------

*  `Overview`_
*  `Key Benefits`_
*  `Key Features`_
*  `Installation`_
*  `Usage`_
*  `Documentation`_
*  `Contributing`_

Overview
--------

ELFWS was created after going through warning triage for an FPGA design.
The synthesis tool provided the ability to suppress warnings, but only at the warning id level.
The place and route tool did not supply any ability to suppress warnings.
Eventually a design change induced a new warning.
Unfortunately, it was not detected until much later in the design process.
A design change was required to resolve the warning.
The change was minor, but could have resulted in major design changes if it could not have been resolved.

Key Benefits
------------

* Standardizes warning suppression definition
* Provides warning suppression for tools that do not support suppressions

Key Features
------------

* Warning definition

  * Uses YAML to define suppression rules
  * Can include justifications for warning suppression

* Continuous Integration tool support

  * command line tool
  * outputs JUnit XML files

* Audit Reports

  * which rules suppressed which warnings
  * rules which did not suppress any warnings
  * warnings which were suppressed by multiple rules

Installation
------------

ELFWS requires Python 3.9 or newer.

You can get the latest released version of ELFWS via **pip**.

.. code-block:: bash

    pip install elfws

The latest development version can be cloned...

.. code-block:: bash

    git clone https://github.com/jeremiah-c-leary/eda-log-file-warning-suppressor.git

...and then installed locally...

.. code-block:: bash

    pip install .


Usage
-----

ELFWS can be invoked using **elfws** at the command line prompt:

.. code-block:: bash

   $ elfws
   usage: elfws [-h]
                {check-rules,create,list-parsers,report,show,suppress,version}
                ...

   Suppresses Warnings in logfiles.

   positional arguments:
     {check-rules,create,list-parsers,report,show,suppress,version}
       check-rules         Check a suppression file for errors
       create              Create suppression file
       list-parsers        List the built-in parsers
       report              Generate an audit report
       show                Show warnings in logfiles
       suppress            Suppresses warnings in logfiles
       version             Displays ELFWS version information

   options:
     -h, --help            show this help message and exit

ELFWS has seven subcommands:  check-rules, create, list-parsers, report, show, suppress and version.

The create, report, show and suppress subcommands read a log file, and need the **--parser** option to say which parser reads it.
Give either the name of a built-in parser, such as *amd/vivado/base/runme* (see list-parsers), or the path to a parser file of your own (see Adding Vendor Tools and User Tool Files in the documentation).
ELFWS checks that the parser recognizes the log file, and exits with exit code 2 if it does not.

.. code-block:: bash

   $ elfws report --parser amd/vivado/base/runme runme.log project.yaml report.rpt

check-rules
-----------

Use the check-rules subcommand to check a suppression file for errors without needing a log file.
Several suppression files can be given, for example one for each IP used in the design along with the design's own (see Using Several Suppression Files in the documentation).
This is useful in a pre-commit hook, or as a quick step in a continuous integration (CI) flow.

It runs the same checks as every subcommand which reads a suppression file (see Checking Suppression Files in the documentation).
If the file is valid, it reports the number of rules and lists any rules without a comment, and exits with 0.
Otherwise it lists every problem with its location and exits with 1.

The arguments for the subcommand can be listed using the *-h* option:

.. code-block:: bash

   $ elfws check-rules -h

   usage: elfws check-rules [-h] suppression_file [suppression_file ...]

   positional arguments:
     suppression_file  YAML formatted warning suppression files

   options:
     -h, --help        show this help message and exit

create
------

Use the create subcommand to generate a suppression rule file from a given warning file.

This can be used as a starting point for a suppression file.
Regular expression characters in the warning messages are escaped, so each rule matches its warning exactly.
Every rule gets a placeholder comment to replace with the justification for the suppression.

The arguments for the subcommand can be listed using the *-h* option:

.. code-block:: bash

   $ elfws create -h

   usage: elfws create [-h] --parser PARSER [--suppression_file SUPPRESSION_FILE]
                       log_file output_suppression_file

   positional arguments:
     log_file              Log file with warnings to extract
     output_suppression_file
                           Suppression file to create

   options:
     -h, --help            show this help message and exit
     --parser PARSER       Parser for the log file: a built-in parser name, such
                           as amd/vivado/base/runme, or the path to a parser file
     --suppression_file SUPPRESSION_FILE
                           Existing suppression file to filter out existing

list-parsers
------------

Use the list-parsers subcommand to list the names of the built-in parsers, for use with the **--parser** option.

Each name is made of the vendor, the tool, the parser version and the kind of file the parser reads.
The parser version *base* is the format each parser was originally written for.
When a tool changes its format, a new version is added alongside it, and existing versions are kept.

.. code-block:: bash

   $ elfws list-parsers

   amd/vivado/base/methodology
   amd/vivado/base/runme
   microchip/designer/base/log
   siemens/precision/base/log
   siemens/questa_cdc/base/cdc_detail
   siemens/questa_cdc/base/cdc_run
   siemens/questa_lint/base/lint_run
   synopsys/synplify_pro/base/srr

report
------

Use the report subcommand to generate detailed output of suppression warnings.

The report will show the following information:

* Unsuppressed warnings
* Which suppression rules suppressed which warnings
* Unused suppression rules
* Warnings that were suppressed by multiple suppression rules
* Summary of suppression rules and warnings

The report can be used during reviews to ensure the suppressions are valid.
Several suppression files can be given, for example one for each IP used in the design along with the design's own (see Using Several Suppression Files in the documentation).

This command has the option argument **--junit**, which will output a JUnit XML file.
This file can be used with continuous integration tools to check for new warnings.

When problems are found, report exits with a non-zero exit code (see Exit Codes in the documentation) and prints a one-line summary.
Use **--exit-zero** to always exit with 0.

The arguments for the subcommand can be listed using the *-h* option:

.. code-block:: bash

   $ elfws report -h

   usage: elfws report [-h] --parser PARSER [--junit JUNIT] [--exit-zero]
                       log_file suppression_file [suppression_file ...]
                       report_file

   positional arguments:
     log_file          Log file to check for warnings
     suppression_file  YAML formatted warning suppression files
     report_file       Output report file

   options:
     -h, --help        show this help message and exit
     --parser PARSER   Parser for the log file: a built-in parser name, such as
                       amd/vivado/base/runme, or the path to a parser file
     --junit JUNIT     Generate JUnit XML file JUNIT
     --exit-zero       Exit with 0 even when unsuppressed warnings, multiply
                       suppressed warnings or unused suppression rules are found

show
----

Use the show subcommand to list all the warnings in a logfile.

This can be useful when first starting out suppressing warnings and a suppression rule file does not exist.

Without a suppression file every warning is unsuppressed, so show exits with a non-zero exit code (see Exit Codes in the documentation) when the log file contains any warnings.
Use **--exit-zero** to always exit with 0.

The arguments for the subcommand can be listed using the *-h* option:

.. code-block:: bash

   $ elfws show -h

   usage: elfws show [-h] --parser PARSER [--junit JUNIT] [--exit-zero] log_file

   positional arguments:
     log_file         Log file to show warnings

   options:
     -h, --help       show this help message and exit
     --parser PARSER  Parser for the log file: a built-in parser name, such as
                      amd/vivado/base/runme, or the path to a parser file
     --junit JUNIT    Generate JUnit XML file JUNIT
     --exit-zero      Exit with 0 even when unsuppressed warnings, multiply
                      suppressed warnings or unused suppression rules are found

suppress
--------

Use the suppress subcommand to suppress warnings in a logfile.

This can be useful when creating a suppression rule file.
It reports the results to the screen and only shows warnings which have not been suppressed.
Several suppression files can be given, for example one for each IP used in the design along with the design's own (see Using Several Suppression Files in the documentation).

This subcommand can also be used in a continuous integration (CI) flow:
when problems are found, suppress exits with a non-zero exit code (see Exit Codes in the documentation).
Use **--exit-zero** to always exit with 0.

The arguments for the subcommand can be listed using the *-h* option:

.. code-block:: bash

   $ elfws suppress -h

   usage: elfws suppress [-h] --parser PARSER [--exit-zero]
                         log_file suppression_file [suppression_file ...]

   positional arguments:
     log_file          Log file to check for warnings
     suppression_file  YAML formatted warning suppression files

   options:
     -h, --help        show this help message and exit
     --parser PARSER   Parser for the log file: a built-in parser name, such as
                       amd/vivado/base/runme, or the path to a parser file
     --exit-zero       Exit with 0 even when unsuppressed warnings, multiply
                       suppressed warnings or unused suppression rules are found

version
-------

Use the version subcommand to report the installed version of ELFWS.

There are no arguments for this subcommand.

.. code-block:: bash

   $ elfws version

   EDA Log File Warning Suppressor (ELFWS) version 1.0.0


Documentation
-------------

All documentation for ELFWS is hosted at `read-the-docs <http://eda-log-file-warning-suppressor.readthedocs.io/en/latest/index.html>`_.

Contributing
------------

I welcome any contributions to this project.
No matter how small or large.

There are several ways to contribute:

* Bug reports
* Code base improvements
* Feature requests

Please refer to the documentation hosted at `read-the-docs <http://eda-log-file-warning-suppressor.readthedocs.io/en/latest/index.html>`_ for more details on contributing.
