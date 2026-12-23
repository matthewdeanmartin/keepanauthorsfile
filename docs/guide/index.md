# Keep an AUTHORS File

An AUTHORS file records who made your software. Keep it next to your README
so people can find credits without an account, a network connection or Git history.

## Install from source

Use Python 3.13 or newer. From the [repository](https://github.com/matthewdeanmartin/keepanauthorsfile), run:

```sh
python -m pip install .
```

## Start a list

In a project without an existing file, run:

```sh
authors init --name "@luz"
authors check
```

Edit the policy comment to explain who qualifies. Ask for preferred public
identities and offer a private route for corrections. Include non-code authors
and keep past contributions when maintainers change.

## Already have credits?

[Import an existing file](import.md) into a separate draft. Review every
entry before publishing. See the [format](format.md) for adding contact
information or [CLI reference](cli.md) for generating Markdown and JSON.
