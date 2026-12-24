Exit Codes
==========

ELFWS provides the following exit codes to report execution status.

+------+---------------------------------------------+
| Code | Description                                 |
+======+=============================================+
|  0   | Success                                     |
+------+---------------------------------------------+
|  1   | Suppression file error                      |
+------+---------------------------------------------+
|  2   | Parser error: the parser does not exist,    |
|      | could not be loaded, or does not recognize  |
|      | the log file                                |
+------+---------------------------------------------+
|  3   | No command line arguments given             |
+------+---------------------------------------------+
|  4   | Could not write report file                 |
+------+---------------------------------------------+
|  5   | Could not write junit file                  |
+------+---------------------------------------------+
|  6   | Could not read log file                     |
+------+---------------------------------------------+
|  7   | Unsuppressed warnings found                 |
+------+---------------------------------------------+
|  8   | Warnings suppressed by multiple rules found |
+------+---------------------------------------------+
|  9   | Unused suppression rules found              |
+------+---------------------------------------------+

Exit codes 1 to 6 report errors.

Exit codes 7, 8 and 9 report problems found by the **report**, **show** and **suppress** subcommands:

* When more than one of these problems is found, the lowest exit code is returned.
* Errors take priority over these problems.
* Unused suppression rules with the **suppress_in_json_if_unmatched** option do not cause exit code 9.
* The report and JUnit files are written before ELFWS exits.

Use the **--exit-zero** option to exit with 0 even when these problems are found.
