# Skport_Signin release checklist

[Packaging](./packaging.md) · [Repository description](./repo-metadata.md) · [Release history](../CHANGELOG.md)

## Before publishing

1. Match the version in `pyproject.toml` and `skport_signin/__init__.py`. Record user-visible changes and upgrade instructions in the changelog and both READMEs.
2. Run the [developer checks](../CONTRIBUTING.md) and review GitHub Actions for the intended commit.
3. [Build and verify both ZIPs](./packaging.md). Confirm both executables, wrappers, settings example, READMEs, license and security notes are included. Check that no real configuration, profiles, logs or session data are present.
4. Test system language detection, switch dashboard languages and verify the selection after reopening. Check the English CLI separately. Use an isolated data directory and avoid replacing an existing scheduled task during testing.

## Release assets

| Asset | Purpose |
| --- | --- |
| `Skport_Signin-Windows-onedir.zip` | Default Windows download. Keep the folder intact. |
| `Skport_Signin-Windows-onefile.zip` | Each executable extracts its own runtime on startup. |
| `Skport_Signin-SHA256.txt` | SHA-256 hashes of the two ZIPs. |

Keep the filenames stable because the README links to the latest onedir download. Compare the uploaded hashes with local files and confirm that the tag resolves to the tested commit.

## Release notes

For most users, recommend **onedir** first. Explain which interface languages are available, how to install Chromium and capture a session, and when existing users should register the task again. State that the dashboard can be closed after registration. Include links to both guides and mention that SKPORT changes can affect this unofficial tool.

For documentation-only corrections, update the public description and link to the current guides. Keep existing release archives and their checksums unchanged.
