# Changelog

## 0.4.8

- Enforce at least 99% line and 99% branch coverage, checked separately, in the local and GitHub pipelines; the offline suite now reaches 100% of both.
- Publish measured line and branch coverage badges from CI.
- Ship AppStream metadata in the Linux AppImage and validate it during the release build.
- Move supporting documentation and images to `docs/`, fix Markdown lint findings, and record residual third-party findings in `docs/maintenance-deferrals.md`.
- Update the pinned coverage, Pylint, and `softprops/action-gh-release` versions.
