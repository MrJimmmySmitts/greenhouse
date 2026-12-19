# Greenhouse

Grow crops in pots over real time. Seven stands, each with a pot: plant seeds, keep
them watered and fed, pull the weeds and spray the bugs, and harvest what ripens. The
greenhouse grows while you're away, but nothing dies: a neglected plant just stops
growing and waits. Each harvest teaches your gardener, and levels open more stands and
new seeds.

Free, offline and private: no accounts, servers or tracking. For Windows, Linux and
Android. It's also the Greenhouse in [Number Go Up](https://github.com/MrJimmmySmitts/number-go-up),
which imports it. The design: [docs/design.md](docs/design.md).

## Play

- **Desktop:** download the zip (Windows) or tar.gz (Linux) from the
  [releases](https://github.com/MrJimmmySmitts/greenhouse/releases), unpack it anywhere,
  and run `Greenhouse`. Or, with Python 3.11+, `python -m pip install -r requirements/app.txt -e .`
  then `python -m greenhouse` (`--light` for the light theme).
- **Android:** install the APK from the releases (allow installing from your browser
  or files app when asked).

Click a supply on the bench to pick it up, then click pots to use it on them; with
empty hands, click a pot to look at it, or to harvest it once it's ripe. A right-click
puts down what's in hand; Esc quits. On the phone, tap instead: the bench is the
buttons below the stands.

Your greenhouse is kept in `save.json`: `%APPDATA%\Greenhouse` on Windows,
`~/.local/share/greenhouse` on Linux, the app's own storage on Android.

## Work on it

The tasks are in `Taskfile.yml` ([taskfile.dev](https://taskfile.dev)): `task --list`.

| When | Task |
| --- | --- |
| Once | `task setup` (the greenhouse editable, the libraries at their tag, the tools) |
| Changing a library too | `task setup:kits` (alloworld-kits beside this repository, editable) |
| While working | `task fix`, `task test -- -k name`, `task preview` (a throwaway save), `task phone` (the phone's screen in a window) |
| Before every commit | `task check` |
| Builds | `task build:desktop`, `task build:android` (on Windows, an administrator's PowerShell) |

### Layout of the `greenhouse` package

| Module | What's in it |
| --- | --- |
| `crops`, `pot` | The crops and nutrients; one pot's rules: health, growth, water, weeds and bugs (no toolkit, like everything but the apps) |
| `record`, `greenhouse` | What's done, recorded; the greenhouse worked out by playing the records through in time |
| `levels` | The gardener: experience from harvests, and the stands and seeds each level opens |
| `tracker` | Keeps the greenhouse up to date as time passes and records come, working it out again only for one from before |
| `save`, `keeper` | The save file (checked as it's read); the host over it that records what's done |
| `host` | What a screen needs from whoever shows it (the keeper here, Number Go Up there) |
| `words`, `palette` | What's said; the light and dark themes |
| `embed` | All another app (Number Go Up) takes, in one place: the rules and words without the standalone save, keeper or apps (`tests/test_embed.py` checks it loads no toolkit) |
| `drawing/` | Drawn through sketchkit's `Sketch`: `layout` (the computer's and the phone's), `draw` |
| `desktop/` | The Qt app: `view`, `panel` (what Number Go Up shows too), `style`, `window`, `main` |
| `phone/` | The Flet app: `screen` (what Number Go Up shows too), `app` |

The libraries are from [alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits),
asked for by version range in `pyproject.toml` (any release in it will do, so an app
takes a kits fix without waiting for this game) and pinned by tag in
`requirements/libs.txt`, the one tested here (v0.29.0): `sketchkit` (drawing)
and `savekit` (the save: where it's kept, written whole, checked when read).

### Releases

Bump the version in `pyproject.toml` and `mobile/pyproject.toml` (a test checks they
agree), commit, then push a tag such as `v0.2.0`: the Release workflow builds the
downloads and makes a draft release to check and publish. The APK is signed with the
upload key in the repository's Actions secrets (`ANDROID_UPLOAD_KEYSTORE_BASE64`,
`ANDROID_UPLOAD_KEY_ALIAS`, `ANDROID_UPLOAD_KEYSTORE_PASSWORD`,
`ANDROID_UPLOAD_KEY_PASSWORD`); without them it's debug-signed, which phones install
all the same.

## Licence

Proprietary: © 2026 AlloWorld, all rights reserved. See [LICENSE](LICENSE) for the end-user licence.
