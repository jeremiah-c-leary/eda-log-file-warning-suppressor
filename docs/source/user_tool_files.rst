User Tool Files
---------------

ELFWS allows the user to write their own tool files, for tools ELFWS does not support or log formats which differ from the built-in parsers.

A user tool file follows the same rules as a built-in one (see Vendor Tool File), and can be kept anywhere, for example in the project which uses it.

Using a User Tool File
~~~~~~~~~~~~~~~~~~~~~~

Give the path to the tool file with the **--parser** option.
A path is recognized by its :code:`.py` extension:

.. code-block:: bash

   $ elfws report --parser ./elfws_parsers/questa_lint.py lint.rpt project.yaml report.rpt

ELFWS exits with exit code 2 when:

* the file does not exist,
* the file cannot be imported,
* the file is missing the :code:`is_logfile` or :code:`extract_warnings` function, or
* its :code:`is_logfile` function does not recognize the log file.
