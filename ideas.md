There is substantial prior art for `AUTHORS` files, including formal ecosystem requirements and published formatting conventions. **There does not appear to be a universal, cross-ecosystem specification for their contents or syntax.**

The strongest precedents are GNU, Debian, and Google's open-source policies.

## **1. Published standards and guidelines**

| Authority                                                                                                                        | Filename               | Contents                                                  | Requirement                        |
| -------------------------------------------------------------------------------------------------------------------------------- | ---------------------- | --------------------------------------------------------- | ---------------------------------- |
| [GNU Automake](https://www.gnu.org/software/automake/manual/html_node/Strictness.html?utm_source=chatgpt.com)                    | `AUTHORS`              | Authorship records                                        | Required in GNU strictness mode    |
| [GNU Maintainer Guidelines §6.3](https://www.gnu.org/prep/maintain/html_node/Recording-Contributors.html?utm_source=chatgpt.com) | `AUTHORS`              | Authors and portions of the project they wrote or revised | GNU project guideline              |
| [Debian Upstream Guide](https://wiki.debian.org/UpstreamGuide?utm_source=chatgpt.com)                                            | `AUTHORS`              | Names, emails, affiliations and contributions             | Optional                           |
| [Google Open Source](https://opensource.google/documentation/reference/releasing/authors?utm_source=chatgpt.com)                 | `AUTHORS`              | Copyright holders and significant contributors            | Organizational policy              |
| [Google Fonts Guide](https://googlefonts.github.io/gf-guide/authors.html?utm_source=chatgpt.com)                                 | `AUTHORS.txt`          | Copyright holders, separate from general contributors     | Required for Google Fonts projects |
| [Python PEP 639](https://peps.python.org/pep-0639/?utm_source=chatgpt.com)                                                       | `AUTHORS` and variants | Recognized as licensing-related documentation             | Optional                           |

[image](https://www.google.com/s2/favicons?domain=https://www.gnu.org\&sz=32)

gnu.org+5

### **GNU — historical precedent**

GNU's *Information for Maintainers of GNU Software*, §6.3, **Recording Contributors**, provides particularly detailed guidance.

It recommends recording:

- Who authored or revised which files or portions of files.
- Authorship of documentation and installation scripts, not just source code.
- Whether bundled files belong to a separate project.
- Contributions significant for copyright purposes.

Minor patches, bug reports and ideas need not be included. This guidance dates back at least two decades.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.gnu.org\&sz=32)

gnu.org+1



Its suggested format is essentially free-form:

```plaintext
Alice Smith    Original implementation.
Bob Jones      Parser and lexer; revisions to runtime.c.
Carol Brown    Documentation and installation scripts.
```

### **Google — copyright-oriented precedent**

Google differentiates authorship and copyright attribution from general contributor recognition. Its guidelines allow organizations to be listed alongside individuals, and do not require every contributor to appear in `AUTHORS`.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://opensource.google\&sz=32)

opensource.google



This is particularly useful when using collective copyright notices such as:

```plaintext
Copyright (c) 2026 The Example Project Authors
```

## **2. Real-world implementations**

| Project                                                                                                     | File                       | Format                                                                 |
| ----------------------------------------------------------------------------------------------------------- | -------------------------- | ---------------------------------------------------------------------- |
| [Chromium](https://chromium.googlesource.com/chromium/src/+/main/AUTHORS?utm_source=chatgpt.com)            | `AUTHORS`                  | Names with email addresses; organizations with email glob patterns     |
| [Go (historical Go 1)](https://go.googlesource.com/go/+/go1/CONTRIBUTORS?utm_source=chatgpt.com)            | `AUTHORS` / `CONTRIBUTORS` | Copyright holders separated from individual contributors               |
| [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono/blob/master/AUTHORS.txt?utm_source=chatgpt.com) | `AUTHORS.txt`              | Individual and organization names with email fields                    |
| [Cookiecutter](https://github.com/cookiecutter/cookiecutter/blob/main/AUTHORS.md?utm_source=chatgpt.com)    | `AUTHORS.md`               | Markdown sections for different contributor groups                     |
| [Fatiando](https://github.com/fatiando/community/blob/main/AUTHORSHIP.md?utm_source=chatgpt.com)            | `AUTHORS.md`               | Authorship and affiliation information for scholarly software releases |

[image](https://www.google.com/s2/favicons?domain=https://chromium.googlesource.com\&sz=32)

Git at Google+4

## **3. De facto file format**

The closest thing to a standard syntax is:

```plaintext
Name <email-address>
```

With one identity per line, optional blank lines, and `#` comments.

For example:

```plaintext
# Authors of the Example Project.
#
# Entries are sorted alphabetically by display name.
# Email addresses are optional.

Alice Smith <alice@example.com>
Bob Jones <bob@example.com>
Carol Brown
Example Corporation <opensource@example.com>
```

Chromium explicitly specifies and enforces a sorted list using this general format. Git's `.mailmap` file also uses the same name-and-email notation, although it serves a different purpose and has its own formal syntax.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://chromium.googlesource.com\&sz=32)

Git at Google+1



### **Fields**

| Field                    | Recommendation                                    |
| ------------------------ | ------------------------------------------------- |
| Name or pseudonym        | Required                                          |
| Email                    | Optional                                          |
| Organization             | Optional; can also be a standalone entry          |
| Website                  | Optional                                          |
| Contribution description | Optional; particularly consistent with GNU        |
| Role                     | Optional                                          |
| Years active             | Optional                                          |
| ORCID                    | Optional; useful for research software            |
| Commit count             | Generally omit                                    |
| Copyright statement      | Keep in dedicated copyright or licensing metadata |

## **4. Choosing the filename**

| Filename      | Advantages                                                                |
| ------------- | ------------------------------------------------------------------------- |
| `AUTHORS`     | Classic Unix convention, GNU compatibility, readily parsed                |
| `AUTHORS.txt` | Explicit plain-text format, recognized by Windows, Google Fonts precedent |
| `AUTHORS.md`  | Rich GitHub rendering, headings, hyperlinks and role descriptions         |

I would default to `AUTHORS` unless Markdown formatting provides meaningful value.

One practical consideration: Python's setuptools automatically includes files matching the `AUTHORS*` pattern in its default selection of license-related distribution files.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://packaging.python.org\&sz=32)

setuptools 84.2.1 documentation



## **5. AUTHORS versus related files**

These files can serve distinct purposes:

| File              | Purpose                                                        |
| ----------------- | -------------------------------------------------------------- |
| `AUTHORS`         | Authorship and attribution                                     |
| `CONTRIBUTORS`    | Broader recognition of people who contributed                  |
| `MAINTAINERS`     | Current responsibility for maintaining the project             |
| `CREDITS`         | Acknowledgments, inspiration, assistance and other recognition |
| `NOTICE`          | Attribution and legal notices accompanying distribution        |
| `COPYRIGHT`       | Copyright ownership information                                |
| `LICENSE`         | Terms governing use and redistribution                         |
| `.mailmap`        | Canonicalization of Git author identities                      |
| `CITATION.cff`    | Machine-readable citation metadata                             |
| `CONTRIBUTING.md` | Instructions for prospective contributors                      |

An `AUTHORS` file should not, by itself, be treated as a definitive determination of copyright ownership.

## **6. Generating an AUTHORS list from Git**

A useful starting point:

```bash
git log --format='%aN <%aE>' | LC_ALL=C sort -u
```

The uppercase `%aN` and `%aE` placeholders respect `.mailmap`, allowing duplicate identities to be consolidated.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://git-scm.com\&sz=32)

pretty-formats Documentation



The output should be reviewed before publication, since commit history can omit non-code contributors, co-authors and people whose work predates the repository. It may also contain bots or email addresses that people prefer not to republish.

## **7. Recommended lightweight specification**

If I were defining a reusable repository standard, I would specify:

- The file SHOULD be named `AUTHORS` and reside at the repository root.
- The file MUST be UTF-8 encoded.
- Each author MUST occupy a separate line.
- Each entry MUST contain a display name.
- Each entry MAY contain an email address enclosed in angle brackets.
- Lines beginning with `#` are comments.
- Blank lines are permitted.
- Entries SHOULD be unique and alphabetically sorted.
- Individuals and organizations MAY both be listed.
- The file SHOULD document its inclusion criteria.
- The file SHOULD NOT imply copyright ownership unless that is explicitly its intended purpose.

That is my proposed synthesis, not an existing formal specification. It borrows from GNU, Chromium, Google, and Git conventions while remaining simple enough for automated tooling.

**If you want the strongest citations to justify a repository-wide&#x20;**`AUTHORS`**&#x20;convention, I'd use GNU's Recording Contributors guideline for semantics and Chromium's&#x20;**`AUTHORS`**&#x20;file for syntax.**
