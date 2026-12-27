# LinkTrail

Catch broken file links and missing images after moving Markdown docs. LinkTrail runs offline with Python 3.10+ and no dependencies.

Download [linktrail.py](linktrail.py) and run it from your project root.

```sh
python linktrail.py .
```

For example, if line 8 of your README links to a deleted screenshot, the report looks like this.

```text
README.md:8: missing: 'images/setup.png'
1 local links, 1 issues
```

Exit codes are 0 for clean, 1 for link issues and 2 for input or read errors. Point the command at the whole repository so relative links can cross documentation folders.

## Scope

Scans UTF-8 .md files recursively for common inline links and images. Supports percent-encoded paths and angle brackets around paths with spaces. Skips common code spans and fenced blocks, external URLs, absolute paths and fragment-only links. Checks the file portion of links with anchors. Paths outside the scan root are reported.

This is a lightweight pattern matcher. Reference links, HTML, escaped punctuation and complex nested Markdown can be missed or misread. Case sensitivity follows the local filesystem.

## Contributing

Run `python -B -m unittest -v` from this repository. For parser fixes, include a small example in [the tests](test_linktrail.py) with the expected result.

[MIT license](LICENSE)
