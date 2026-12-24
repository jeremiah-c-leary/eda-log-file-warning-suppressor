Adding Vendor Tools
-------------------

To add a new vendor tool, you must understand the ELFWS vendor directory structure.

Directory Structure
~~~~~~~~~~~~~~~~~~~

ELFWS uses the following directory structure for vendors and their tools:

.. code-block:: text

   elfws
    |
    +-- vendor
         |
         +-- <vendor name>
              |
              +-- <tool name>
                   |
                   +-- <parser version>
                        |
                        +-- <artifact>.py

where:

* **vendor name** is the current name of the company, such as *amd* or *siemens*.
* **tool name** is the tool, such as *vivado* or *questa_cdc*.
* **parser version** is *base* for the format the parser was originally written for, or *v* followed by the tool release where the format changed, using underscores, such as *v2026_3*.
* **artifact** is the kind of file the parser reads, such as *runme* for a :code:`runme.log`.

For example, the Vivado and Questa CDC parsers are in this directory structure:

.. code-block:: text

   elfws
    |
    +-- vendor
         |
         +-- amd
         |    |
         |    +-- vivado
         |         |
         |         +-- base
         |              |
         |              +-- methodology.py
         |              +-- runme.py
         |
         +-- siemens
              |
              +-- questa_cdc
                   |
                   +-- base
                        |
                        +-- cdc_detail.py
                        +-- cdc_run.py
                        +-- utils.py

Each artifact file is a parser, named by its path without the extension.
For example, *amd/vivado/base/runme* is the parser in :code:`elfws/vendor/amd/vivado/base/runme.py`.
Every directory contains an empty :code:`__init__.py` file.

The **--parser** option names the parser to use.
ELFWS asks the parser whether it recognizes the log file, and stops with exit code 2 if it does not.
Otherwise it uses the extract_warnings function to parse out the warnings in the file.

Helpers Shared by a Tool's Parsers
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Code shared by the parsers of one tool goes in a :code:`utils.py` file in the same version directory, and is imported relative to it:

.. code-block:: python

   from . import utils as cdc_utils

A :code:`utils.py` file is not a parser, so it is not listed by **elfws list-parsers**.
Parsers do not share code with other tools or vendors.

Adding a Parser Version
~~~~~~~~~~~~~~~~~~~~~~~

When a tool changes the format of one of its files:

1. Copy the whole latest version directory to a new version directory, such as :code:`v2026_3`.
2. Update the parser for the changed file in the new directory.

Every version directory is complete on its own, including unchanged parsers and :code:`utils.py`.
Existing version directories are never changed or removed, so anyone using them is not affected.
