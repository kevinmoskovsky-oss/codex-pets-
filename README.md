# Codex Pet

A small animated mascot plugin for Telegram clients with the Python plugin runtime. Project branding, maintenance, and publication: **@Kevin_Tinkoffm**.

## Project status

This repository is an early development snapshot, not a verified release. Static checks do not load Android/Telegram classes and do not prove that the plugin runs in the app. Runtime verification is required on the exact AyuGram and/or exteraGram builds intended for support.

## Installation and testing

For exteraGram, enable the plugin engine in **Preferences → Plugins**, enable developer mode on the plugin information screen, then import `plugins/codex_pet/codex_pet.plugin`. Test on the actual installed build.

Before calling this ready for use, test enabling/disabling, chat switching, settings, movement, touch interactions, background/foreground transitions, and cleanup after unload.

## Credits and attribution

Project branding, maintenance, and publication: **@Kevin_Tinkoffm**.

The original Clawd-inspired concept and upstream plugin work are credited to **@itskotovski**. This repository contains modifications. The original creator is credited here in the project documentation; the plugin's displayed publisher is the maintainer above.

No separate license file is currently present in this repository. Attribution is not a substitute for permission: confirm the upstream license and redistribution terms before distributing modified copies.
