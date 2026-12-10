# Maintenance deferrals

Residual dependency, security, and warning findings that could not be fixed
without an unacceptable trade-off. Every entry is rechecked during each
maintenance cycle and closed only after verified remediation.

## MD-001: js2py 0.74 (CVE-2024-28397) via translators

| Field | Value |
| --- | --- |
| Status | Approved residual risk for 0.4.8 by the maintainer on 2026-12-10; recheck next cycle |
| Recorded | 2026-12-10 (release 0.4.x maintenance) |
| Next review | Next maintenance cycle, or when `translators`, `ai-cloudscraper`, or `js2py` release a new version |
| Affected dependency | `js2py==0.74` (latest release on PyPI) |
| Identifiers | CVE-2024-28397, GHSA-h95x-26f3-88hr, PYSEC-2026-1476 |
| Dependency path | `translators==6.0.4` -> `ai-cloudscraper==3.8.4` -> `js2py>=0.74` |
| Severity | Upstream: remote code execution through `js2py.disable_pyimport()` bypass when evaluating attacker-controlled JavaScript |

### Evidence

- `pip-audit` on a fresh resolve of `.[bundle,yaml,dev]` reports this as the
  only known vulnerability. No fixed `js2py` version exists.
- GitHub Dependabot reports no alerts, because `js2py` is not a declared
  dependency of this project.
- `ai-cloudscraper` imports `js2py` only in its challenge interpreter, which
  runs when `translators` uses `http_client='cloudscraper'`.
- CuteLingoExpress calls `translators.translate_text()` with the default
  `requests` client. `import translators` does not load `js2py`
  (`'js2py' in sys.modules` is `False`).

### Attempted remedies

- Upgraded to the latest `translators` release (6.0.4, already pinned).
- Checked the latest `ai-cloudscraper` (3.8.4). It still requires
  `js2py>=0.74`.

### Alternatives

1. Accept the residual risk. The vulnerable code is installed and bundled
   but is not reachable through CuteLingoExpress code paths. (Recommended.)
2. Exclude `js2py` from the PyInstaller bundles with `--exclude-module js2py`.
   This reduces the shipped surface, but the Python package installation still
   pulls it in.
3. Replace `translators` with direct backend clients. This is a large change
   with a high risk of behavior regressions.

## MD-002: Third-party build warnings in the release workflow

| Field | Value |
| --- | --- |
| Status | Approved residual risk for 0.4.8 by the maintainer on 2026-12-10; recheck next cycle |
| Recorded | 2026-12-10 |
| Next review | Next maintenance cycle, or when an affected upstream releases a fix |
| Severity | Low: diagnostics only, with no functional impact on the release assets |

| Warning | Source | Attempted remedy |
| --- | --- | --- |
| `SyntaxWarning: invalid escape sequence '\.'` in `translators/server.py:1051` and `server_async.py:1160` | `translators==6.0.4` (latest), raised while PyInstaller compiles the package | None possible in this repository; it requires an upstream fix |
| `Failed to collect submodules for 'niquests.extensions.pyodide'` | niquests PyInstaller hook; `pyodide` exists only in WebAssembly runtimes | `--exclude-module niquests.extensions.pyodide` does not silence it, because the hook itself probes the module |
| `[DEP0005] DeprecationWarning: Buffer() is deprecated` | Node runtime inside `softprops/action-gh-release` | Updated to the latest release (v3.0.5); recheck on the next release run |

The AppImage AppStream warnings seen in the 0.4.1 release run were fixed by
shipping AppStream metadata and installing `appstreamcli` in the bundle job.
