Suppression Rules
=================

The suppression rules are a YAML formatted file with the following basic form:

.. code-block:: yaml

   suppress:
     rules:
       <warning_id>:
         - msg: Port I_CLK_A not used
           comment: This port is not used in this design.
           author: jcleary
           ticket: ABC-123
         - msg: Port I_DATA_A not used'
           comment: This port is not used in this design.
           author: jcleary
           investigate : True
       <warning_id>:
         - msg: Signal fifo_enable is tied high
           comment: The FIFO is always enabled in this design to support data throughput.
           author: jcleary
           options:
             - suppress_in_json_if_unmatched


It starts with the **suppress** key and then a **rules** key.
The **rules** key contains one or more suppression rules.
Each **rules** key is further divided into one or more warning ids.

Warning IDs
-----------

Regular expressons are support in warning ids.
This allows for another method of grouping suppressions.
The warning id regular expression must match the **entire** warning id.
For example, a rule with the id **Synth 8-1** will match the warning id **Synth 8-1**, but not **Synth 8-10**.
Use **Synth 8-1.*** to match every id starting with **Synth 8-1**.

In the example below, every ID that starts with **Synth-** and has **flip-flop** in the message will be suppressed.

.. code-block:: yaml

   suppress:
     rules:
       Synth-.*:
         - msg: flip-flop

Suppression Rule Fields
-----------------------

Each suppression rule will have the following fields available:

+--------------------+----------+-------------------------------------------------+
| Option             | Required |  Description                                    |
+====================+==========+=================================================+
| msg                |          | The message to suppress. This will be a regular |
|                    |   Yes    | a regular expression which will match after the |
|                    |          | defined message ID.  LSW will prepend a .* to   |
|                    |          | this field.                                     |
+--------------------+----------+-------------------------------------------------+
| comment            |   No     | While optional, it is strongly recommened to    |
|                    |          | use this field to document why the warning was  |
|                    |          | suppressed.                                     |   
+--------------------+----------+-------------------------------------------------+
| author             |   No     | Document who created the suppression.           |
+--------------------+----------+-------------------------------------------------+
| ticket             |   No     | The issue or review which justifies the         |
|                    |          | suppression, e.g. ABC-123.  Shown in the report |
|                    |          | and the JUnit file.                             |
+--------------------+----------+-------------------------------------------------+
| investigate        |   No     | Boolean(True/False) indicating the warnings the |
|                    |          | rule suppresses need further analysis.          |
|                    |          | This defaults to False.                         |
+--------------------+----------+-------------------------------------------------+
| options            |   No     | A list of options applied to the suppression.   |
+--------------------+----------+-------------------------------------------------+

In addition to the standard warning ID, each tool may have warnings without IDs.
When processing these warnings, ELFWS will use a warning ID of **NO_ID**.
Warning IDs are case sensitive, so the rule must use **NO_ID** exactly.

.. code-block:: yaml

   suppress:
     rules:
       NO_ID:
         - msg: Unused port
           comment: This port is not used.
           author: mpw
       <warning_id>:
         - msg: Port I_CLK not used
           comment: This port is not used.
           author: jcl

If these unique IDs exist, they are listed in the tool section of this documentation.

Grouping Rules
--------------

It can be helpful to group rules based on some criteria.
For example, file names, sections in a log file, design elements or warning types.

.. code-block:: yaml

   suppress:
     <group id>:
       rules:
         <warning_id>:
           - msg: FIFO uses same clock for read and write

Arbitrary levels of groupings are also supported:

.. code-block:: yaml

   suppress:
     <group id>:
       rules:
         <warning_id>:
           - msg: FIFO uses same clock for read and write
     <group id>:
       <group id>:
         rules:
           <warning_id>:
             - msg: RAM address bits [12:3] are unused
       <group id>:
         rules:
           <warning_id>:
             - msg: invalid false path
       rules:
         <warning_id>:
           - msg: UART is blackboxed
     rules:
       <warning_id>:
         - msg:  signal fifo_wr is tied high

Dividing suppression rules into groups helps with maintaining the suppress rules.
ELFWS flattens all the suppression rules into a single list.

Options
-------

Options change the behavior of a suppression.

The following table includes all avialable options:

+-------------------------------+---------------------------------------------------------------+
| Option                        |  Description                                                  |
+===============================+===============================================================+
| suppress_in_json_if_unmatched | The suppression will be suppressed in the json xml file only. |
+-------------------------------+---------------------------------------------------------------+


Using Several Suppression Files
-------------------------------

Reusable IP often generates its own warnings.
The suppression file for those warnings can be kept with the IP, so every design which uses the IP pulls in its suppressions instead of reviewing the same warnings again.

Give each suppression file on the command line, after the log file:

.. code-block:: bash

   $ elfws report --parser amd/vivado/base/runme runme.log ip/uart/elfws.yaml project.yaml report.rpt

The rules from every file are combined and checked against the log file:

* An unused rule is a failure, whichever file it came from.
* Two rules with the same warning id and **msg** are duplicates, even when they are in different files.
* Errors, the report and the JUnit file name the file each rule came from.
  With a single suppression file, the file name is left out.

A rule only knows the warning id and **msg**, not which part of the design a warning came from.
A loosely written IP rule can therefore also suppress the same kind of warning from the design itself.
Write IP rules against the IP's module or instance names:

.. code-block:: yaml

   suppress:
     rules:
       Synth 8-3331:
         - msg: design uart_core has unconnected port (DCD|RI)
           comment: The modem control inputs are not used by the UART.

Checking Suppression Files
--------------------------

ELFWS checks a suppression file every time it reads one.
Every problem is reported with its location in the file, and ELFWS exits with exit code 1.

* Only the fields **msg**, **author**, **comment**, **ticket**, **investigate** and **options** are allowed.
  A misspelled field, such as **coment**, is an error.
* **msg** is required.
* **msg**, **author**, **comment** and **ticket** must be text.
  Numbers are accepted.
  The words *true*, *false*, *yes* and *no* are not: YAML reads them as true or false, so put them in quotes to use them as text.
* **investigate** must be *True* or *False*.
* **options** must be a list of the options described above.
* The warning id and **msg** must be valid regular expressions.
* Two rules with the same warning id and **msg** are duplicates, which is an error, even when they are in different suppression files.

Use the **check-rules** subcommand to check one or more suppression files without a log file.
