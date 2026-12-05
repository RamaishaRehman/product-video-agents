# Product access

**Never write passwords, one-time codes, API keys or session cookies in this file or anywhere in the repo.** The project owner signs in by hand in a dedicated Chrome profile; the agents only attach to that window.

| Item | Value |
|---|---|
| Product URL | |
| Role demonstrated | |
| Test account label (not the password) | e.g. "creator demo account #2" |
| Who holds the credentials | |
| Login / signup journey in scope? | yes / no: which screens |
| Permissions verified on | date |
| Production or staging? | Production: read-only rules apply to every click |

## Starting the signed-in Chrome (owner, once per session)
Windows (PowerShell):
```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9333 --user-data-dir="$env:USERPROFILE\video-recording-profile"
```
macOS:
```bash
open -na "Google Chrome" --args --remote-debugging-port=9333 --user-data-dir="$HOME/video-recording-profile"
```
Open the product, sign in with the test account, tick "Remember me" if available, and leave the window open. Use the same port as `cdp_port` in the project config. The dedicated `--user-data-dir` keeps your everyday profile away from the debug port.

## Privacy mask
`mask.config.json` (gitignored) sits next to this file. Copy `mask.config.example.json` and replace every `REAL_*` placeholder with the strings that identify the test account on screen. Live exploration and recording refuse to start without it.
