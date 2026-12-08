"""Bounded observations separate trigger readiness from sound readiness."""
import unittest
from test_phase_trace import env

class WAReadinessTests(unittest.TestCase):
    def test_dbm_trigger_and_sound_milestones_are_separate_and_stop_is_idle(self):
        l=env();l.execute('''Calls=0;State={phase='loading',loginFinished=false,paused=true,squelch=true,
          dbmAvailable=true,dbmTimerReady=true,dbmStageReady=true,bridgeErrors=0,earlyEncounterEvents=1,pendingEncounter=true}
          WeakAuras={MortoizePerformance={StartupStatus=function()Calls=Calls+1;return State end}}
          M:Start();F.OnUpdate(F,.016);local r=M.trace.waReadiness
          assert(r.dbmReady and not r.triggersReady and not r.soundReady)
          Now=Now+.1;State.phase='ready';State.loginFinished=true;State.paused=false;State.pendingEncounter=false;F.OnUpdate(F,.1)
          assert(r.triggersReady and not r.soundReady)
          Now=Now+.1;State.squelch=false;F.OnUpdate(F,.1);assert(r.soundReady and r.complete)
          assert(r.triggersReady.at<r.soundReady.at and r.last.earlyEncounterEvents==1)
          local calls=Calls;for i=1,10 do Now=Now+.1;F.OnUpdate(F,.1)end;assert(Calls==calls)
          M:Stop();calls=Calls;assert(F.OnUpdate==nil);M:CaptureWAReadiness();assert(Calls==calls)
        ''')

    def test_missing_failed_and_untrusted_fields_never_report_readiness(self):
        l=env();l.execute('''M:Start();F.OnUpdate(F,.016);assert(M.trace.waReadiness.reason=='api-unavailable')
          WeakAuras={MortoizePerformance={StartupStatus=function()error('optional probe error')end}}
          Now=Now+.1;F.OnUpdate(F,.1);assert(not M.trace.waReadiness.triggersReady)
          WeakAuras.MortoizePerformance.StartupStatus=function()return {phase='private character name',loginFinished=1,
           paused=false,squelch=false,bridgeErrors=-1,earlyEncounterEvents=math.huge,secret='payload'}end
          Now=Now+.1;F.OnUpdate(F,.1);local s=M.trace.waReadiness.last
          assert(s.phase==nil and s.loginFinished==nil and s.bridgeErrors==nil and s.earlyEncounterEvents==nil and s.secret==nil)
          assert(not M.trace.waReadiness.triggersReady and not M.trace.waReadiness.soundReady)
          WeakAuras.MortoizePerformance.StartupStatus=function()return setmetatable({},{__index=function()error('must not inspect hidden fields')end})end
          Now=Now+.1;F.OnUpdate(F,.1);assert(not M.trace.waReadiness.triggersReady)
        ''')

    def test_poll_and_transition_caps_and_restart_ownership_are_bounded(self):
        l=env();l.execute('''Calls=0;Toggle=false;WeakAuras={MortoizePerformance={StartupStatus=function()
           Calls=Calls+1;Toggle=not Toggle;return {phase=Toggle and 'loading'or 'callbacks',loginFinished=false,paused=true,squelch=true}end}}
          M:Start();for i=1,2200 do Now=Now+.1;F.OnUpdate(F,.1)end
          local r=M.trace.waReadiness;assert(r.reads==2048 and #r.transitions==16 and r.capped and not r.complete)
          local old=r;M:Start();Now=Now+.1;F.OnUpdate(F,.1);assert(M.trace.waReadiness~=old and old.reads==2048)
        ''')

if __name__=='__main__':unittest.main()
