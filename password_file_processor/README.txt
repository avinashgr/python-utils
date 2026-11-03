Password File Processor
=======================

Functionality
-------------
pwd_file_process.py reads an input CSV file and writes a filtered CSV file.
For each data row, it searches the combined contents of all columns for the
expressions you provide. Matching is case-insensitive and uses substring
matches. If a row contains any expression, that row is omitted; all other
rows are preserved. The CSV header is included in the output.

After processing, the script prints the expressions and the total, removed,
and preserved row counts, along with the output file path.

How to run
----------
Run the command from this directory:

    python3 pwd_file_process.py <input.csv> <output.csv> <expression> [<expression> ...]

Provide at least one expression. For example:

    python3 pwd_file_process.py passwords.csv passwords_filtered.csv admin guest

This example removes any row containing "admin" or "guest", regardless of
letter case. Quote an expression if it contains spaces:

    python3 pwd_file_process.py passwords.csv passwords_filtered.csv "shared account"

The script uses only Python's standard library. The output file is created or
overwritten, so choose an output path distinct from the input file.
