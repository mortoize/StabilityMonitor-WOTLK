## RC16 interrupted trace retention

`python -X utf8 -B Development/test_interrupted_run.py` runs actual Monitor/Startup modules with saved data installed before their first ADDON_LOADED callback in fresh Lua 5.1 VMs. It checks unfinished/zero-frame/repeated reloads, completed/manual/default-off behavior, 128/129 event and 96/97 phase boundaries, independent samples/traffic, and data-only serialization. The optional `interruptedRun` field retains at most one prior unfinished bounded trace; `lastRun` stays the current measurement. Missing stop markers also occur after normal exits/reloads while measuring. No native DC/crash persistence or cause is inferred.

## Carbonite cached-event diagnostics RC15

The two CachedCarboniteEventTests methods in Development/test_startup_trace.py verify dynamic dispatch into cached registry slots, independent guild/friend costs, late attachment, original errors/nil tuples, payload-free observations and foreign ownership. MONITOR_TEST_ARCHIVE selects exact installer bytes. Private exact-XML/engine composition evidence is outside the public inputs. Native callback cost and FPS remain separate.

## WA readiness regression

Bounded read-only WA startup observations distinguish DBM timer/stage registration, trigger readiness and sound readiness. At most 2048 polls at 50ms minimum intervals and 16 transitions; polling stops after readiness. Timestamps are first observations, not exact transition times. Missing or failed producers do not imply readiness. `python -X utf8 -B Development/test_wa_readiness.py` also accepts `MONITOR_TEST_ARCHIVE` for immutable installer bytes. Native combat reconnect, actual sounds and FPS still require client acceptance.

## GRM direct worker diagnostics RC13

`python -X utf8 -B Development/test_grm_workers.py` checks synchronous nested costs, nil tuples/receivers, coroutine yields across frames, excluded inter-frame waits, missing/protected/late targets, eight script slots and error/foreign-hook preservation. MONITOR_TEST_ARCHIVE selects exact installer runtime. Existing full CI remains required; no native FPS result follows from mocks.

## Guild consumer diagnostics RC12

`python -X utf8 -B Development/test_guild_consumers.py` validates first8-frame/consumer32/discovery64 limits, callbacks created after world entry, source metadata32/64bit, return tuples, error identity, protected/foreign callbacks and capture ownership. MONITOR_TEST_ARCHIVE selects actual installer bytes. Costs are inclusive; source owner of a shared library is not necessarily its logical consumer. Native startup/FPS/DC acceptance stays separate.

## RaidHelper diagnostics RC11

`python -X utf8 -B Development/test_startup_trace.py` also verifies exact nested RaidHelper event/roster/hash/transport costs, event-only labels, nil returns, errors, protected frames, late attachment and foreign hook ownership. MONITOR_TEST_ARCHIVE selects the installer. Existing phase96/script8 bounds remain. Native attribution requires a new capture with scriptProfile off.

## First-frame addon CPU diagnostics RC10

`python -X utf8 -B Development/test_cpu_frames.py` verifies manual profiler opt-in, name-keyed counter deltas around a freeze, read overhead, missing/invalid counters, late loads and the 8-frame/256-index limits. `MONITOR_TEST_ARCHIVE` selects the exact installer. No native attribution/FPS claim follows from mocks.

The cold-event composite suite `Development/WotLK_StabilityFix/Development/test_startup_dispatch.py` uses original fingerprinted WotLK LibStub/CallbackHandler/AceEvent/AceTimer bodies. MST_LIBRARY_FIXTURE_ZIP selects the explicit immutable library input archive; MONITOR_TEST_ARCHIVE selects the installer runtime.

## Startup diagnostic RC9

`python -B Development/test_startup_trace.py` verifies dual clocks, retained gaps, readiness snapshots, protected/cached callback ownership and late attachment. The external composite suite is `D:/WotLK/Addons/Development/WotLK_StabilityFix/Development/test_startup_diagnostics.py`; archive inputs use MONITOR_TEST_ARCHIVE and STABILITY_OVERLAY_ZIP. Native root-cause/FPS acceptance remains separate.

# Testing

Python 3.13 and the Lupa Lua 5.1 backend are used for portable checks.

```text
python -m pip install -r requirements-ci.txt
python Development/publication.py dependencies
python Development/publication.py ci
```

CI checks explicit publication inputs, installer roots, original-client TOCs, XML closure, Lua 5.1 syntax, deterministic/immutable archives and the behavioral commands declared in release-manifest.json. Cross-addon inputs are pinned by commit. Dependencies are checked out beside this repository under their canonical addon names.

Historical/native suites may additionally need the original WotLK ElvUI/FrameXML, old archives or private external data; these inputs are not bundled. Native UI cursor/render, protected combat behavior, cold login and raid/FPS acceptance remain separate checks. The publication workflow does not claim these from mocks.

Local performance RC: `python -B -m unittest discover -s Development -p test_lazy_documentation.py` proves cold metadata-only help, ten-language content and package failure/combat states. Additional behavior suites are listed in release-manifest.json. No native render/FPS/taint/server acceptance is inferred.

Capped source-identity regressions: `python -X utf8 -B Development/test_capped_phase_sources.py`. Set `MONITOR_TEST_ARCHIVE` for actual installer bytes. Nested attribution, ring eviction, existing counts/timing/details,64char/96phase/128event bounds, negative-clock/stale/stopped/default-idle paths are checked.

GRM cost breakdown RC18: `python -X utf8 -B Development/test_grm_cost_breakdown.py`; MONITOR_TEST_ARCHIVE selects exact installer bytes. Checks nested costs, argument/nil tuples/order, no private details, errors, stale generations, foreign ownership, absent/late/default-off targets and owned restoration. Native spans are inclusive and profiling has overhead.

## Required interoperability regressions and independent releases

`python Development/regression.py` runs affected installer-to-installer contracts first, then this product's declared regressions. `publication.py ci` uses the same runner before packaging. `--integration-only` runs only the affected integration baseline. Missing/failed/skipped/empty checks block; successful evidence is bound to the exact candidate addon/ZIP, selected peers and architecture. The publisher validates it before release-service access.

Compatibility depends on API/capability/data contracts, never equality of addon release labels. `integration-lock.json` hashes are reproducible test inputs, not runtime version requirements. Each release tests its own affected routes against the reviewed peer installers; unrelated addons are not fetched or required to pass their separate product regressions. Producers and consumers can be developed/released independently while incompatible protocol/schema changes still fail. The candidate's own root/dependency/SavedVariables scopes must match `integration-architecture.json`; historical peer TOCs need not equal a newer architecture snapshot.

`python Development/release_integration.py --all-contracts` audits the complete16-product reference cohort. `--cohort map.json` audits16 explicit local candidate ZIPs. Complete audits do not certify a single-addon release. External Cell changes are tested with the actual scoped source in their repair report; unrelated own releases do not depend on Cell release labels.

All16 own products and their internal modules/storage/communication/absence decisions are documented in the maintained `D:/WotLK/Addons/_Knowledge/ADDON_ARCHITECTURE.md` and the checked-in machine architecture. Changed contracts require updates to the affected product's contract snapshot, the canonical architecture and actual producer/consumer, partner absence and recovery tests. Explicit RUIS presentation adapters and MRC private paladin hand-back remain the only documented task takeovers; no implicit foreign SavedVariables writes.

Shared InspectData snapshots/metrics reach GRM without a second inspect or foreign native talent read. Fresh GUID/class/snapshot identity, complete/reliable active talents, inactive tuple preservation, stable gear, combat/native permissions/opt-in/note ACK still apply. Ready Check's response window is mandatory even with legacy settings. RaidFails packs use payload ABI1 plus full catalog validation, not matching RC numbers. Native raid/UI/font/caret/combat/taint/server ACK/FPS/Swatter acceptance remains separate from offline PASS.

Required compiler compatibility: the exact installer payload and inline XML scripts are checked by both pinned Lupa Lua 5.1 and LuaJIT 2.1 backends. Missing backends fail validation. Every LuaJIT function has a separate GC/numeric constant budget of 32768. Run `python -B -m unittest discover -s Development -p test_lua_compat.py` for the focused publisher regression. Native acceptance on both game clients remains separate.

## Hungarian localization review — 2026-12-26

Run `python -X utf8 -B -m unittest discover -s Development -p test_hungarian_review.py`. Both Lua 5.1 and LuaJIT backends are mandatory. The tests execute actual locale selection and presentation functions; native rendering/raid acceptance remains separate. Set `HU_LOCALIZATION_ARCHIVE` to the actual installer ZIP to verify its locale code against the reviewed source oracle. The compiler validates `docs/hungarian-review.json` before generating output; stale cache values and excluded data/native-alias bindings fail closed. Update reviewed values only after source, meaning and call-site review, never by copying a failing catalog into the oracle.
