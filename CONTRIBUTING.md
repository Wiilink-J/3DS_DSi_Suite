# Contributing to 3DS DSi Suite

Thank you for your interest in contributing to **3DS DSi Suite**! Bug reports, suggestions, translations, and Pull Requests are always welcome.

## How Can You Contribute?

### 1. Reporting Bugs
Before opening a new issue, please check the **Help & Troubleshooting** section in the `README.md` and search existing issues to make sure the problem hasn't already been reported.

When reporting a bug using the **Bug Report** template, please include:
- The version of **3DS DSi Suite** you are using (make sure you are on the latest release, **v2.0.0** or newer — versions `<= 1.0.2` are deprecated and unsupported).
- Which edition you are using:
  - Windows EXE (`onefile` or `onedir`)
  - Python desktop script (`3dsdsisuite.py`)
  - Web & Mobile Edition (`3DS_DSi_Suite.html`)
  - Universal-Updater UniStore (directly on 3DS)
- Your operating system / browser and console family/model (Old/New 3DS/2DS, DSi, or DS Lite).
- Your selected region (`EU`, `US`, `JP`, `AU`), language, and workflow/installation method.
- Clear steps to reproduce the issue and any terminal output or error messages shown.

### 2. Suggesting Features or Improvements
Have an idea to improve the tool, UI, or supported workflows? Open an issue describing:
- What you would like to see added or changed.
- How it would improve the user experience for 3DS or DSi/DS users.

### 3. Improving Translations
**3DS DSi Suite** supports 12 languages. If you notice a typo, awkward phrasing, or missing string—or if you want to refine an existing translation—feel free to open an issue or submit a Pull Request with your suggested changes.

### 4. Submitting Pull Requests
If you want to contribute code, fixes, or documentation:
1. Fork the repository and create a new branch for your changes.
2. Keep your changes focused, clean, and tested on the relevant edition(s).
3. If you modify the Python desktop script (`3dsdsisuite.py`), verify compatibility with its dependencies (`qrcode[pil]`, `Pillow`, `requests`, `av`, `pycryptodome`).
4. Do not commit generated build artifacts, temporary files, local caches, or downloaded files (see `.gitignore`).
5. Open a Pull Request clearly explaining what you changed, why, and how you tested it.

## Guidelines
- Keep discussions respectful, clear, and constructive.
- **Do not** submit or attach copyrighted binaries (such as `.cia`, `.nds`, or dumped system files) in Pull Requests or Issues.
- Stay on topic and avoid linking to piracy sites or unauthorized ROM archives.
