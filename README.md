# Codex Pet

A small animated mascot plugin for Telegram clients with the Python plugin runtime. The current source contains two selectable characters: **Codex Cat** and **Codex Ghost**.

## Project status

This repository is an early development snapshot, not a verified release.

- The Python file passes static syntax parsing.
- The repository includes standard-library tests for source integrity and plugin structure.
- These checks do **not** load Android/Telegram classes and do not prove that the plugin runs in the app.
- Runtime verification is still required on the exact AyuGram and/or exteraGram builds intended for support.

The current exteraGram plugin documentation describes a Python 3.11 runtime and SDK 1.4.4.3 baseline, with exteraGram 12.5.1+ recommended. AyuGram is an exteraGram-based fork, but that relationship alone does not prove that every plugin API and UI behavior is compatible across builds.

## Static checks

Run from the repository root:

```bash
python -m unittest discover -s tests -v
```

The 11 checks cover syntax, metadata, lifecycle cleanup, mascot options, bounds caching, RecyclerView exclusions, rollback after failed animations, and pure color/position helpers. They are intentionally not presented as Android runtime tests.

## Device test installation

For exteraGram, first enable the plugin engine in **exteraGram Preferences → Plugins**, then enable developer mode on the plugin information screen. Import `codex_pet.py` through the plugin UI and enable it. The filename matches the plugin ID (`codex_pet`).

The current documented SDK baseline is Python 3.11, SDK 1.4.4.3, and exteraGram 12.5.1+. Test on the actual installed build; a successful static check does not guarantee Java/Android API compatibility. AyuGram is based on exteraGram, but this plugin still needs a separate real-device check there.

For a first smoke test, only enable the pet and confirm it appears. Then test settings, movement, chat switching, background/foreground, and finally unload/reload. If anything crashes or the plugin disables itself, capture the plugin error/traceback and stop testing until it is reviewed.

## Runtime test checklist

Before calling this ready for use, test on a real device:

1. Enable the plugin and open/close several chats.
2. Switch accounts, rotate the screen, and return from background.
3. Change mascot, size, palette, and visibility settings.
4. Check touch, drag, bubble placement, and restoration of any hidden interface elements.
5. Disable and re-enable the plugin; confirm all views and sensor listeners are cleaned up.
6. Repeat separately on every client/version listed as supported.

## Credits and attribution

The source currently identifies **@itskotovski** as its author. That attribution is preserved in `codex_pet.py`; do not remove it. Confirm the original source's license and redistribution terms before publishing binaries or distributing modified copies.
