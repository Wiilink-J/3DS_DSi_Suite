# Security Policy

## Supported Versions

Only the latest release of **3DS DSi Suite** is actively maintained and receives security updates. **v2.0.0** is the current recommended version. Earlier versions (`1.0.3` – `1.3.0`) are no longer maintained, and versions `<= 1.0.2` are deprecated and no longer functional.

| Version        | Supported          |
| -------------- | ------------------ |
| 2.0.0 (latest) | :white_check_mark: |
| 1.0.3 – 1.3.0  | :x:                |
| <= 1.0.2       | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability in any component of **3DS DSi Suite**—including the Python desktop script (`3dsdsisuite.py`), Windows EXE builds (`onefile` / `onedir`), the Web & Mobile edition (`3DS_DSi_Suite.html`), the local LAN QR server, or the Universal-Updater UniStore—please do **not** open a public issue with exploit details.

Instead, please report it privately using GitHub's **Private vulnerability reporting** feature:
1. Go to the **Security** tab of this repository.
2. Click **Report a vulnerability**.
3. Provide a clear description of the issue, the affected version/edition, steps to reproduce, and potential impact.

Alternatively, you can contact `@Wiilink-J` directly on GitHub.

### Scope Notes
- Please do **not** include copyrighted binaries (`.cia`, `.nds`, or dumped system files) in your report.
- Only test against your own hardware, local network, and files.
