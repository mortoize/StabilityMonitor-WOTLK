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
