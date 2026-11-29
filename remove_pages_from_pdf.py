#!/usr/bin/env python3

import argparse
import sys
from io import BytesIO

from pypdf import PdfReader, PdfWriter


class CountingOutput:
    """Supply the PDF writer with byte offsets on a pipe."""

    def __init__(self, stream):
        self.stream = stream
        self.position = 0

    def write(self, data):
        written = self.stream.write(data)
        self.position += written
        return written

    def tell(self):
        return self.position

    def flush(self):
        self.stream.flush()


def remove_pages(input_file, output_file, pages_to_remove):
    pages = PdfReader(input_file).pages
    page_count = len(pages)
    pages_to_remove = [
        number + page_count if number < 0 else number
        for number in pages_to_remove
    ]

    writer = PdfWriter()
    for index, page in enumerate(pages):
        if index not in pages_to_remove:
            writer.add_page(page)
    writer.write(output_file)


def main():
    parser = argparse.ArgumentParser(
        description="Remove pages from a PDF.",
        usage="%(prog)s [-h] [if=FILE] [of=FILE] PAGE [PAGE ...]",
        epilog="if=FILE selects the input PDF (default: stdin). "
               "of=FILE selects the output PDF (default: stdout).",
        allow_abbrev=False,
    )
    parser.add_argument(
        "pages", metavar="PAGE", type=int, nargs="+",
        help="page indices to remove (0 is the first page, -1 is the last)",
    )
    files = {}
    arguments = []
    for argument in sys.argv[1:]:
        name, separator, value = argument.partition("=")
        if separator and name in ("if", "of"):
            files[name] = value
        else:
            arguments.append(argument)
    args = parser.parse_args(arguments)

    input_file = files.get("if")
    if input_file is None:
        input_file = BytesIO(sys.stdin.buffer.read())
    output_file = files.get("of")
    if output_file is None:
        output_file = CountingOutput(sys.stdout.buffer)
    remove_pages(input_file, output_file, args.pages)


if __name__ == "__main__":
    main()
