import csv
import argparse

def main():
    parser = argparse.ArgumentParser(
        description="Remove CSV rows containing specified expressions."
    )

    parser.add_argument(
        "input",
        help="Input CSV file"
    )

    parser.add_argument(
        "output",
        help="Output CSV file"
    )

    parser.add_argument(
        "expressions",
        nargs="+",
        help="Expressions to search for (case-insensitive)"
    )

    args = parser.parse_args()

    expressions = [expr.lower() for expr in args.expressions]

    total_rows = 0
    removed_rows = 0
    kept_rows = 0

    with open(args.input, "r", newline="", encoding="utf-8-sig") as infile:
        reader = csv.DictReader(infile)
        headers = reader.fieldnames

        with open(args.output, "w", newline="", encoding="utf-8") as outfile:
            writer = csv.DictWriter(outfile, fieldnames=headers)
            writer.writeheader()

            for row in reader:
                total_rows += 1

                # Combine all column values into one searchable string
                row_content = " ".join(
                    str(value).lower() for value in row.values()
                    if value is not None
                )

                # Remove row if any expression matches
                if any(expr in row_content for expr in expressions):
                    removed_rows += 1
                    continue

                writer.writerow(row)
                kept_rows += 1

    print("\nFiltering completed!")
    print(f"Expressions: {args.expressions}")
    print(f"Total rows: {total_rows}")
    print(f"Rows removed: {removed_rows}")
    print(f"Rows preserved: {kept_rows}")
    print(f"Output file: {args.output}")


if __name__ == "__main__":
    main()