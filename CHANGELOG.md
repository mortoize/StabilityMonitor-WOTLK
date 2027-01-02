## 0.3.5 — 2027-01-02

- Stable release based on 0.3.5-RC1. Includes the tested addon behavior with updated version metadata and installation links.

## 0.3.4-RC1 - 2026-12-17

## 0.3.5-RC1 — 2026-12-26

- Repair audited Hungarian authoring text; preserve original English game names, technical tokens and user/native data.
- Verify actual locale routes in Lua 5.1 and LuaJIT; reject stale reviewed translations and invalid extraction bindings where a catalog is used.
- Native rendering and live raid/server acceptance remain separate.

- Adapt EC navigation and topic pages to ElvUI 7; retain setting owners and operational controls.
- Reviewed core: 2026.12.17-Mortoize-RC4; capability-based fallback. Native acceptance pending.

## 0.3.3-RC1

ElvUI7 cohort adapters and compatibility documentation. Ingame acceptance pending.

## 0.3.2-RC1 - 2026-12-14

Adds mandatory Lua 5.1 and LuaJIT 2.1 compiler checks for installer Lua and inline XML scripts, with separate per-function constant budgets and required compiler backends. Existing gameplay behavior, data ownership and runtime compatibility contracts are preserved. This release carries the accepted compatibility task's build safeguards; no new native raid/server or quantitative performance acceptance is claimed.

## 0.3.1 - 2026-12-09

Stable release of the latest maintained 0.3.0-RC20 candidate, with audited documentation and installer metadata. Original-WotLK APIs, storage ownership, protocols and optional capability contracts are preserved; addon release labels may differ. Required interoperability and product regressions are rerun for this release. Native server/raid/render acceptance is documented separately.

## 0.3.0-RC20 (local candidate)

Unified product display colors in configuration, runtime headings and addon labels; preserve original names, locales and profile fonts.

Validation: portable Lua 5.1 and product CI; native-client rendering remains separate.

## 0.3.0-RC19 — 2026-12-09 (local RC)

Hungarian terminology and help corrections; preserve English WoW terms and multilingual aliases. Bound addon-owned button captions without changing the profile font. Existing gameplay/data/protocol contracts remain unchanged. Offline checks and native-client acceptance are separate.

## 0.3.0-RC18 - 2026-12-08 (local, unpublished)

Opt-in inclusive GRM cost phases for Adler32, Permissions.Refresh, Store.EndBatch and Emit. No note/event arguments are retained. The existing wrapper preserves arguments, nil tuples, errors and owned restoration; absent and late providers remain optional. Nested durations overlap and must not be added. Detailed profiling, especially per-hash calls, adds overhead; use this measurement for attribution rather than FPS comparison. Default-off gameplay, GRM business code,96phase/128event bounds, network and GC behavior are unchanged. Native combat/reconnect/raid acceptance remains separate.

## 0.3.0-RC17 - 2026-12-08 (local, unpublished)

Preserve the original source name of capped `other` maximum spans and slow/clock-error ring events. Existing timing records,96phase/128event bounds, opt-in lifecycle, callbacks, network and GC behavior stay unchanged. These identities apply to new measurements; missing old names cannot be recovered retroactively. Native startup attribution remains a separate control.

## 0.3.0-RC16 - 2026-12-08

- Preserve one prior unfinished opt-in trace across automatic startup, without copying it or adding per-frame work.
- Keep completed/manual restarts separate; reject malformed or oversized prior event/phase maps.
- Add actual saved-data reload regression checks. An unfinished trace can also result from a normal exit or reload, and does not prove a disconnect.

## 0.3.0-RC15 (local, unpublished)

Measure the cached Carbonite guild/friend registry callbacks missed by XML source discovery. Preserve callback ownership, errors, tuples and existing gameplay behavior.

## 0.3.0-RC14 (local, unpublished)

Bounded read-only WA startup observations distinguish DBM timer/stage registration, trigger readiness and sound readiness. At most 2048 polls at 50ms minimum intervals and 16 transitions; polling stops after readiness. Timestamps are first observations, not exact transition times. Missing or failed producers do not imply readiness. `python -X utf8 -B Development/test_wa_readiness.py` also accepts `MONITOR_TEST_ARCHIVE` for immutable installer bytes. Native combat reconnect, actual sounds and FPS still require client acceptance.

## 0.3.0-RC13 (local, unpublished)

- Time GRM roster/personal refresh and personal index/reference worker callbacks directly while tracing. Preserve coroutine yields, return tuples, error identity and hook ownership; reserve the existing limited script slots before Carbonite map frames.
- No gameplay scheduling or profiler policy changes; native attribution pending.

# 0.3.0-RC12 — 2026-12-08, local only

Opt-in observations for the first eight heartbeat frames identify allowlisted unprotected guild-event callback sources and inclusive costs. Source metadata comes from Lua5.1 dump headers; dumped code is never executed or retained. Native profiler stays off. Existing callbacks retain arguments, nil returns, errors and foreign-hook ownership. No gameplay policy or network changes. Native attribution awaits the new capture.

## 0.3.0-RC11 (local, unpublished)

- Time the actual owned RaidHelper event frame, roster refresh, SHA256 and transport tick. Keep only event names, never hash inputs or packet contents. These observations work with scriptProfile off.
- Preserve all existing limits, callback ownership and addon behavior.

## 0.3.0-RC10 (local, unpublished)

- Read original-client addon CPU counters on the first eight heartbeats only if the user manually enabled scriptProfile. Limit each scan to 256 addon indices and keep names, missing values, truncation, clock boundaries and read overhead.
- Never enable/reset the native profiler, write CVar, collect payloads or change addon policy. Counter deltas provide attribution under profiling, not baseline FPS proof.

## 0.3.0-RC9 (local, unpublished)

- Observe shared event/timer frame dispatch and DataStore PLAYER_ALIVE methods.
- Keep event names, owner names and first-alive state, with readonly bounded registry observations. Never save callback payloads or alter scheduling.

## 0.3.0-RC8 (local, unpublished)

- Keep wrappers and suspended tokens from earlier measurement generations inactive after a new start. Preserve foreign callback ownership and avoid duplicate accounting.

## 0.3.0-RC7 (local, unpublished)

- Record both startup clocks and preserve the first and worst frame gaps.
- Persist start/PEW/stop readiness, frame statistics and callback attachment boundaries.
- Observe full ElvUI, Carbonite and RoleUISync startup paths without changing their policy.

## 0.3.0-RC6 - 2026-12-07 (local, unpublished)

Opt-in Carbonite slices, whole RUIS phases, WA resumes and WorldFrame snapshot/scan evidence. Bounded aggregate outgoing prefix/byte/packet and inspect-source observations; no payload logging.

Cold startup retains help chapter metadata; complete help bodies load on first read from an optional addon. All ten languages, saved choices, search and EC help remain supported. Message tables instantiate only on first access per locale. Keep all installer folders together.

## 0.3.0-RC3 — local locale display fix

## 0.3.0-RC5 — 2026-12-07

README and visual identity RC for original WoW 3.3.5a.

- Product-specific gold/blue logo and wordmark, with light/dark artwork and local PNG/SVG assets.
- Centered README header with live CI, prerelease version, client, language, issue and support badges.
- Short features and quick start, direct installer links, ten-language manual navigation and collapsible folder/developer details.
- Existing original screenshots, accepted emblems and upstream credits are retained. The complete logo assets accompany the installable documentation.

This is an RC prerelease. This revision changes documentation, artwork and release-version metadata; gameplay behavior, saved-data schemas and integration ownership are unchanged. Existing localization and searchable EC help are retained. No additional native-client acceptance or live installation is claimed.


## 0.3.0-RC4 — 2026-12-07

Documentation and localization RC for original WoW 3.3.5a.

- Ten selectable UI/help languages: enUS, deDE, frFR, esES, esMX, ruRU, koKR, zhCN, zhTW and huHU; enGB uses enUS. New installations follow the client language and manual choices persist.
- Complete Markdown manuals and chapter-based help inside the native ElvUI /ec tree, with a language selector and cross-chapter search.
- Language names follow the selected UI language and include stable locale codes. This avoids foreign-script-only labels in the selector.
- Addon identities remain unchanged in every language. Hungarian retains English WoW names and established game terminology.
- Buy Me a Coffee support link in the documentation and generated in-game guide: https://buymeacoffee.com/mortoize.
- Existing character/guild data, native client locale, user font settings and integration ownership are preserved. No new automatic financial action is introduced.

This remains an RC prerelease. Additional language catalogs contain machine translation and welcome native-speaker review. Asian-language content requires appropriate font coverage; readable language labels alone do not provide CJK/Hangul glyphs. Native renderer/combat/server acceptance is separate from offline CI. Close WoW, back up your own SavedVariables, install every addon folder from the ZIP, and restart the entire client. Do not copy someone else's WTF files.


Language names follow the selected UI language and include ASCII locale IDs. Addon names and colored version headers retain their original English identity in every locale. No font/profile, GetLocale, protocol or SavedVariables change.

## 0.3.0-RC2 — local documentation packaging

Bundle all public root Markdown referenced by the manual. Repository source/license links remain usable from the installer. Previous unpublished candidate archives are retained. Runtime behavior is unchanged.

# Changelog

## 0.3.0-RC1 — local, unpublished

- Added all original WotLK client locales plus Hungarian, automatic client matching and manual selection.
- Added complete multilingual Markdown guides and EC chapter/search readers.
- Kept native data, player text, original dependencies and English WoW terminology in Hungarian.
- Offline verification and local packages only; no GitHub publication or live deployment.

## 0.2.0-RC2 — 2026-12-06

Publication packaging release: documented source, explicit installer manifest, component notices, portable regression checks and automatic prereleases. Existing gameplay behavior and saved-data ownership are preserved.

## Additional release context moved from the README

## Local 0.3.0-RC16 interrupted trace retention (unpublished)

A fresh opt-in measurement retains at most one bounded unfinished prior trace as `interruptedRun`. Existing `lastRun` readers and completed measurements stay compatible. An unfinished trace can also result from exiting or reloading while measuring; it does not prove a disconnect. Native saving on a crash or disconnect is not guaranteed.

## Local 0.3.0-RC15 Carbonite cached-event diagnostics (unpublished)

Opt-in phases measure only the two existing Nx.Eve guild/friend handlers. XML callback source filtering remains strict; Carbonite and WeakAuras behavior is unchanged. Elapsed timings include nested/native work and are not exclusive CPU. Native attribution remains pending.

## Local 0.3.0-RC13 GRM worker diagnostics (unpublished)

Opt-in direct phases for GRM roster scans, personal refresh and the two coroutine worker OnUpdate callbacks. Worker time excludes inter-frame waits; yielding job methods stay untouched. Costs can overlap when synchronous refresh runs inside a worker. Existing guild-consumer observations and phase96/script8 bounds remain. Native attribution needs a fresh capture.

## Local 0.3.0-RC12 guild consumer diagnostics (unpublished)

Opt-in observations for the first eight heartbeat frames identify allowlisted unprotected guild-event callback sources and inclusive costs. Source metadata comes from Lua5.1 dump headers; dumped code is never executed or retained. Native profiler stays off. Existing callbacks retain arguments, nil returns, errors and foreign-hook ownership. No gameplay policy or network changes. Native attribution awaits the new capture.

> Local diagnostic candidate: **0.3.0-RC11**, installed only by explicit local deployment. The GitHub download below still describes the last published release. Startup traces preserve two clocks, first/worst gaps and readiness. RC11 also times the actual RaidHelper event/roster/hash/transport paths with scriptProfile off. Optional tracing reads native addon CPU counters on the first eight heartbeats when scriptProfile was enabled manually; it never changes the profiler setting.
