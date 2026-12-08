## 0.3.0-RC18 - 2026-12-08 (local, unpublished)

Opt-in inclusive GRM cost phases for Adler32, Permissions.Refresh, Store.EndBatch and Emit. No note/event arguments are retained. The existing wrapper preserves arguments, nil tuples, errors and owned restoration; absent and late providers remain optional. Nested durations overlap and must not be added. Detailed profiling, especially per-hash calls, adds overhead; use this measurement for attribution rather than FPS comparison. Default-off gameplay, GRM business code,96phase/128event bounds, network and GC behavior are unchanged. Native combat/reconnect/raid acceptance remains separate.

## 0.3.0-RC17 - 2026-12-08 (local, unpublished)

Preserve the original source name of capped `other` maximum spans and slow/clock-error ring events. Existing timing records,96phase/128event bounds, opt-in lifecycle, callbacks, network and GC behavior stay unchanged. These identities apply to new measurements; missing old names cannot be recovered retroactively. Native startup attribution remains a separate control.

## Local 0.3.0-RC16 interrupted trace retention (unpublished)

A fresh opt-in measurement retains at most one bounded unfinished prior trace as `interruptedRun`. Existing `lastRun` readers and completed measurements stay compatible. An unfinished trace can also result from exiting or reloading while measuring; it does not prove a disconnect. Native saving on a crash or disconnect is not guaranteed.

## Local 0.3.0-RC15 Carbonite cached-event diagnostics (unpublished)

Opt-in phases measure only the two existing Nx.Eve guild/friend handlers. XML callback source filtering remains strict; Carbonite and WeakAuras behavior is unchanged. Elapsed timings include nested/native work and are not exclusive CPU. Native attribution remains pending.

## Local 0.3.0-RC14 WA readiness diagnostics (unpublished)

Bounded read-only WA startup observations distinguish DBM timer/stage registration, trigger readiness and sound readiness. At most 2048 polls at 50ms minimum intervals and 16 transitions; polling stops after readiness. Timestamps are first observations, not exact transition times. Missing or failed producers do not imply readiness. `python -X utf8 -B Development/test_wa_readiness.py` also accepts `MONITOR_TEST_ARCHIVE` for immutable installer bytes. Native combat reconnect, actual sounds and FPS still require client acceptance.

## Local 0.3.0-RC13 GRM worker diagnostics (unpublished)

Opt-in direct phases for GRM roster scans, personal refresh and the two coroutine worker OnUpdate callbacks. Worker time excludes inter-frame waits; yielding job methods stay untouched. Costs can overlap when synchronous refresh runs inside a worker. Existing guild-consumer observations and phase96/script8 bounds remain. Native attribution needs a fresh capture.

## Local 0.3.0-RC12 guild consumer diagnostics (unpublished)

Opt-in observations for the first eight heartbeat frames identify allowlisted unprotected guild-event callback sources and inclusive costs. Source metadata comes from Lua5.1 dump headers; dumped code is never executed or retained. Native profiler stays off. Existing callbacks retain arguments, nil returns, errors and foreign-hook ownership. No gameplay policy or network changes. Native attribution awaits the new capture.

> Local diagnostic candidate: **0.3.0-RC11**, installed only by explicit local deployment. The GitHub download below still describes the last published release. Startup traces preserve two clocks, first/worst gaps and readiness. RC11 also times the actual RaidHelper event/roster/hash/transport paths with scriptProfile off. Optional tracing reads native addon CPU counters on the first eight heartbeats when scriptProfile was enabled manually; it never changes the profiler setting.

<div align="center">

# Mortoize's Stability Monitor

[![CI](https://github.com/mortoize/StabilityMonitor-WOTLK/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/mortoize/StabilityMonitor-WOTLK/actions/workflows/ci.yml) [![RC release](https://img.shields.io/github/v/release/mortoize/StabilityMonitor-WOTLK?include_prereleases&sort=semver&label=release&style=flat)](https://github.com/mortoize/StabilityMonitor-WOTLK/releases) [![Original WoW 3.3.5a](https://img.shields.io/badge/WoW-3.3.5a-d7b56d?style=flat)](#install-and-update) [![Ten languages](https://img.shields.io/badge/languages-10-76b8e7?style=flat)](#documentation-and-languages)

[![GitHub issues](https://img.shields.io/github/issues/mortoize/StabilityMonitor-WOTLK?style=flat)](https://github.com/mortoize/StabilityMonitor-WOTLK/issues) [![Buy Me a Coffee](https://img.shields.io/badge/Buy_Me_a_Coffee-support-ffdd00?style=flat&logo=buymeacoffee&logoColor=000)](https://buymeacoffee.com/mortoize)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/branding/logo-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/branding/logo-light.png">
  <img src="docs/branding/logo-light.png" alt="Mortoize&#x27;s Stability Monitor logo" width="720">
</picture>

**Collect bounded, opt-in diagnostics for frame gaps, addon phases and library state.**

[Download RC](https://github.com/mortoize/StabilityMonitor-WOTLK/releases/download/v0.3.0-RC5/StabilityMonitor-WOTLK-0.3.0-RC5.zip) · [Documentation](docs/README.md) · [Report an issue](https://github.com/mortoize/StabilityMonitor-WOTLK/issues) · [Support development](https://buymeacoffee.com/mortoize)

[Features](#features) · [Quick start](#quick-start) · [Install](#install-and-update) · [Languages](#documentation-and-languages) · [Help](#help-and-support)

</div>

## Features

- Start and stop diagnostic collection explicitly.
- Inspect frame-gap counters and supported phase traces.
- Keep bounded event and phase buffers instead of unlimited history.
- Review supported library diagnostics with their actual identity/version.
- Export focused evidence for troubleshooting.

## Quick start

1. Open `/mst` and review the available diagnostic controls.
2. Enable only the collection needed for the problem you are investigating.
3. Stop collection after reproducing the issue and review/export the evidence.

## Install and update

**Original World of Warcraft 3.3.5a · build 12340 · Interface 30300 · Lua 5.1.**

<!-- installer-download:start -->
**Download the installable ZIP:** [StabilityMonitor-WOTLK-0.3.0-RC5.zip](https://github.com/mortoize/StabilityMonitor-WOTLK/releases/download/v0.3.0-RC5/StabilityMonitor-WOTLK-0.3.0-RC5.zip)

Current version: **0.3.0-RC5** — RC prerelease. [Release notes and SHA256 checksums](https://github.com/mortoize/StabilityMonitor-WOTLK/releases/tag/v0.3.0-RC5). Use this installer; GitHub's automatic **Source code (zip)** archive is the development checkout.
<!-- installer-download:end -->

Close WoW completely, extract every addon folder from the ZIP directly into `Interface/AddOns`, enable the addon and its dependencies, then restart the entire client. Keep your own WTF/SavedVariables when updating.

No separate mandatory addon dependency. ElvUI is optional for the integrated help reader.

<details>
<summary>Included addon folders</summary>

- `MortoizeStabilityMonitor`

</details>

## Documentation and languages

[English](docs/enUS/README.md) · [Magyar](docs/huHU/README.md) · [Deutsch](docs/deDE/README.md) · [Français](docs/frFR/README.md) · [Español (España)](docs/esES/README.md) · [Español (Latinoamérica)](docs/esMX/README.md) · [Русский](docs/ruRU/README.md) · [한국어](docs/koKR/README.md) · [简体中文](docs/zhCN/README.md) · [繁體中文](docs/zhTW/README.md)

Read the [complete manual index](docs/README.md) for settings, examples and troubleshooting. Fresh installations follow the original client language; enGB uses enUS. A manual selection is saved. Hungarian keeps English WoW names and terminology. Additional language catalogs include machine translation; native-speaker review is welcome. CJK/Hangul content requires suitable in-game font coverage.

Open `/ec` → this addon → **Help** for the menu-based guide, language selector and search. Without ElvUI, the Markdown manual remains available; ElvUI is not required for the addon's main function.

## Integrations

Runs as a standalone diagnostic addon; ElvUI is optional for the integrated help reader. Collected timing evidence helps investigation and does not by itself prove a server, driver or hardware cause.

## Help and support

[Report a reproducible issue](https://github.com/mortoize/StabilityMonitor-WOTLK/issues) with the addon version, steps and a focused Lua error. See [SUPPORT.md](SUPPORT.md) and [CONTRIBUTING.md](CONTRIBUTING.md) for reporting and translation contributions.

If the addons help you, [Buy Me a Coffee](https://buymeacoffee.com/mortoize) supports their development. Donations are optional.

<details>
<summary>For developers: source layout and validation</summary>

Runtime sources are in `Source/`; portable test/build helpers are in `Development/`. See [TESTING.md](TESTING.md), [CHANGELOG.md](CHANGELOG.md) and [the visual identity assets](docs/branding/README.md).

CI checks original Lua 5.1, the explicit TOC/XML/asset manifest and selected behavioral regressions. Its badge shows workflow status; native rendering, combat/taint and server/raid acceptance are separate checks.

</details>

## Credits and licenses

Original Mortoize code, publication tooling and new artwork use MIT. Inherited code, data, fonts, media and bundled libraries retain their own terms. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

### Local performance RC 0.3.0-RC6

This local candidate is not published to GitHub. Install every folder from the installer ZIP, including the optional `MortoizeStabilityMonitor_Documentation` folder. Help content loads on first reading; chapter names remain available in the ElvUI tree. All ten languages and saved choices are preserved. Keep existing WTF/SavedVariables. A full client restart discovers the added data folders. Offline checks do not replace native client acceptance.
