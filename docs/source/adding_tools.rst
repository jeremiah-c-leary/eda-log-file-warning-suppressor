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
              +-- <tool_name>.py

For example, for our example the tools Microsemi Designer and Mentor Graphics Precision are in this directory structure:

.. code-block:: text

   elfws
    |
    +-- vendor
         |
         +-- mentor_graphics
         |    |
         |    +-- precision.py
         |
         +-- microsemi
              |
              +-- designer.py

The vendor directories and tool files expand as they are added:

.. code-block:: text

   elfws
    |
    +-- vendor
         |
         +-- mentor_graphics
         |    |
         |    +-- precision.py
         |    +-- questa_sim.py
         |
         +-- microsemi
         |    |
         |    +-- designer.py
         |
         +-- synopsys
              |
              +-- synplify_pro.py
              +-- design_compiler.py 

Each tool file is a parser, named by its vendor directory and file name without the extension.
For example, *microsemi/designer* is the parser in :code:`elfws/vendor/microsemi/designer.py`.

The **--parser** option names the parser to use.
ELFWS asks the parser whether it recognizes the log file, and stops with exit code 2 if it does not.
Otherwise it uses the extract_warnings function to parse out the warnings in the file.
