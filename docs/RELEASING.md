# Releasing

Releases are fully automatic. You never edit the version number or write the changelog by hand.

## How it works

The workflow in `.github/workflows/release.yml` runs on every push and pull request:

1. **test**: runs `pytest` on Windows and macOS.
2. **release** (pushes to `main` only): [python-semantic-release](https://python-semantic-release.readthedocs.io/) reads the commit messages since the last tag. If any of them call for a release, it:
   - works out the next version,
   - writes it into `stagetimer/__init__.py` (`__version__`) and updates `CHANGELOG.md`,
   - commits that as `chore(release): <version>`, tags it `v<version>` and pushes both,
   - creates a GitHub Release with the notes.
3. **build** (only when a release was made): builds the app with PyInstaller on three machines and attaches the files to the release:

   | File | For |
   |---|---|
   | `StageCountdown-<version>-windows-x64-setup.exe` | Windows 10/11 installer |
   | `StageCountdown-<version>-macos-arm64.dmg` | Apple Silicon Macs |
   | `StageCountdown-<version>-macos-x86_64.dmg` | Intel Macs |

   Each file is also attached without the version in its name (`StageCountdown-windows-x64-setup.exe`, `StageCountdown-macos-arm64.dmg`, `StageCountdown-macos-x86_64.dmg`). The download buttons at the top of the README link to `releases/latest/download/<those names>`, so don't rename them without updating the README.

Before packaging, each build job starts the built app headless with `STAGETIMER_SELF_TEST` set (see `stagetimer/self_test.py`). The app checks that its control sections, font, alert sounds and web view all loaded, writes a JSON report and exits. If anything is missing, the job fails and nothing is uploaded. Run the same check on a local build:

```
STAGETIMER_SELF_TEST=self-test.json QT_QPA_PLATFORM=offscreen "dist/Stage Countdown/Stage Countdown.exe"
```

The build leaves out parts of Qt the app never uses (Qt Quick, PDF, the FFmpeg codecs, translations, extra image and platform plugins); the list is in `_unused()` in `packaging/stagecountdown.spec`. If a new feature needs one of them, take it off that list and the self-test will confirm the build still works.

Configuration lives in `pyproject.toml` under `[tool.semantic_release]`.

## Commit messages

Commits merged into `main` must follow [Conventional Commits](https://www.conventionalcommits.org/). The type decides the release:

| Commit | Release | Example |
|---|---|---|
| `fix: ...` or `perf: ...` | patch (1.2.3 -> 1.2.4) | `fix: keep output on the chosen screen after sleep` |
| `feat: ...` | minor (1.2.3 -> 1.3.0) | `feat: add a +30 seconds jog button` |
| `feat!: ...`, or a `BREAKING CHANGE:` line in the body | major (1.2.3 -> 2.0.0) | `feat!: new settings file format` |
| `docs:`, `chore:`, `ci:`, `refactor:`, `test:`, `style:`, `build:` | no release | `docs: explain the web view port` |

A scope is optional: `fix(web): ...`.

If you squash-merge pull requests, the squash commit takes the PR title, so give PRs a conventional title.

The first release from `main` is `1.0.0`.

## Trying a build without releasing

Every pull request builds all three installers. Open the PR's **Checks** tab (or the run in the Actions tab), and the installers are listed as downloadable artifacts at the bottom of the run's summary page (named `...-dev.<commit>`). Nothing is tagged or released.

You can also open **Actions > CI and release > Run workflow** and pick any branch. That button only exists once the workflow file is on `main`.

## Building locally

Run these from the repository root, inside a virtual environment.

1. Install the build tools:

```
python -m pip install -r requirements-build.txt
```

2. Make the icon files (skipped with a notice if there is no icon yet):

```
python packaging/make_icons.py
```

3. Build the app. The result is `dist/Stage Countdown/` on Windows or `dist/Stage Countdown.app` on macOS:

```
pyinstaller --noconfirm --clean packaging/stagecountdown.spec
```

4. Windows installer (needs [Inno Setup 6](https://jrsoftware.org/isdl.php)); the setup file lands in `dist/`:

```
iscc /DAppVersion=1.0.0 /DFileVersion=1.0.0 packaging\windows\installer.iss
```

5. macOS disk image:

```
bash packaging/macos/make_dmg.sh "dist/Stage Countdown.app" dist/StageCountdown-local.dmg
```

## App icon

Put a square PNG (1024x1024 is best) at `stagetimer/views/theme/assets/app-icon.png`. The build turns it into the Windows `.ico` and macOS `.icns` files, and the app uses it as its window icon. Until it exists, builds use the default PyInstaller icon.

## Code signing (optional)

Builds are unsigned by default, so Windows SmartScreen and macOS Gatekeeper show a warning on first launch (the README explains how users get past it). To remove the warnings, add these repository secrets (**Settings > Secrets and variables > Actions**). The signing steps switch on automatically once the secrets exist.

macOS (needs an Apple Developer Program membership):

| Secret | Value |
|---|---|
| `MACOS_CERT_P12` | Your "Developer ID Application" certificate exported as .p12, base64-encoded (`base64 -i cert.p12 \| pbcopy`) |
| `MACOS_CERT_PASSWORD` | The password you set when exporting the .p12 |
| `APPLE_ID` | The Apple ID email of your developer account |
| `APPLE_TEAM_ID` | Your 10-character team ID |
| `APPLE_APP_PASSWORD` | An app-specific password from appleid.apple.com |

With only the certificate secrets the app is signed; with all five it is also notarized, and opens without any warning.

Windows:

| Secret | Value |
|---|---|
| `WINDOWS_CERT_PFX` | Your code-signing certificate as .pfx, base64-encoded |
| `WINDOWS_CERT_PASSWORD` | The .pfx password |

## Branch protection

The release job pushes a commit and a tag to `main` using the workflow's built-in token. The workflow file grants that token `contents: write` itself, so the repository's default **Workflow permissions** setting can stay at read-only. Branch protection is separate: if `main` is protected so that changes must come through pull requests, allow GitHub Actions to bypass that rule, or the release job fails at the push.
