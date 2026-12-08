"""One bounded unfinished diagnostic survives an actual fresh-VM load path.

This does not prove that the game saves variables on every disconnect or crash.
A missing stop marker can also mean a normal exit or reload while measuring.
"""
import unittest
from lupa.lua51 import lua_type, LuaError
from test_phase_trace import env as fresh_env

class CheckedVM:
    def __init__(self,vm):self.vm=vm
    def globals(self):return self.vm.globals()
    def execute(self,code):
        try:return self.vm.execute(code)
        except LuaError as error:
            if 'assertion failed!' in str(error):raise AssertionError(str(error))from error
            raise


def machine(saved=None):
    return CheckedVM(fresh_env(saved_source=saved))


def literal(value):
    if lua_type(value)=='table':return '{'+','.join('['+literal(k)+']='+literal(v)for k,v in value.items())+'}'
    if value is None:return 'nil'
    if isinstance(value,bool):return 'true'if value else 'false'
    if isinstance(value,(int,float)):return repr(value)
    if isinstance(value,str):
        return '"'+''.join(chr(b)if 32<=b<127 and b not in (34,92)else '\\%03d'%b for b in value.encode('utf-8'))+'"'
    raise TypeError('Saved data must contain only serializable values: '+str(type(value)))


def saved(vm):return 'MortoizeStabilityMonitorDB='+literal(vm.globals().MortoizeStabilityMonitorDB)


class InterruptedRunTests(unittest.TestCase):
    def test_unfinished_fresh_vm_reload_retains_prior_metrics_and_separates_current_trace(self):
        first=machine();first.execute("""M:Start();M:Mark('beforeDisconnect');M:CountTraffic('DBMv4-PT','private payload')
          Clock=50;Now=100.05;F.OnUpdate(F,.05);MortoizeStabilityMonitorDB.unrelatedSetting=7""")
        replay=saved(first);self.assertNotIn('private payload',replay)
        vm=machine(replay)
        vm.execute("""local db=MortoizeStabilityMonitorDB
          assert(M.running and db.lastRun==M.trace and db.lastRun~=BeforeReload)
          assert(db.interruptedRun==BeforeReload and db.interruptedRun.samples.frames==1)
          assert(db.interruptedRun.traffic.packets==1 and db.lastRun.traffic.packets==0)
          local found=false;for _,e in pairs(db.interruptedRun.events)do if e.name=='beforeDisconnect'then found=true end end
          assert(found and db.unrelatedSetting==7)
          M:CountTraffic('NOW','current');assert(db.interruptedRun.traffic.packets==1 and db.lastRun.traffic.packets==1)
          Clock=100;Now=100.1;F.OnUpdate(F,.1)
          assert(db.interruptedRun.samples.frames==1 and db.lastRun.samples.frames==1)
        """)

    def test_zero_frame_startup_and_repeated_interruptions_keep_only_latest_prior_trace(self):
        vm=machine();vm.execute("M:Start();M:Mark('A')")
        vm=machine(saved(vm))
        vm.execute("""assert(MortoizeStabilityMonitorDB.interruptedRun and MortoizeStabilityMonitorDB.interruptedRun.samples.frames==0)
          M:Mark('B');M:CountTraffic('B','x')""")
        vm=machine(saved(vm))
        vm.execute("""local db=MortoizeStabilityMonitorDB;local seen={}
          for _,event in pairs(db.interruptedRun.events)do seen[event.name]=true end
          assert(seen.B and not seen.A and db.interruptedRun==BeforeReload)
          assert(db.interruptedRun.interruptedRun==nil and db.lastRun.interruptedRun==nil)
          assert(db.interruptedRun.traffic.packets==1 and db.lastRun.traffic.packets==0)
        """)

    def test_completed_opt_out_and_manual_restart_do_not_archive_false_interruptions(self):
        vm=machine();vm.execute('M:Start();M:Stop()');vm=machine(saved(vm))
        vm.execute("""assert(not M.running and F.OnUpdate==nil and MortoizeStabilityMonitorDB.interruptedRun==nil)
          M:Start();local first=M.trace;M:Start()
          assert(first.states.stop and M.trace~=first and M.running)
          assert(MortoizeStabilityMonitorDB.interruptedRun==nil)
        """)
        # A completed run should also be excluded if enabled was separately re-armed.
        vm.execute('M:Stop();MortoizeStabilityMonitorDB.enabled=true')
        vm=machine(saved(vm));vm.execute('assert(M.running and MortoizeStabilityMonitorDB.interruptedRun==nil)')

    def test_malformed_or_oversized_saved_traces_do_not_prevent_current_start(self):
        for change in ["db.lastRun=false", "db.lastRun.schema=1", "db.lastRun.states=nil",
                       "db.lastRun.states.start=false", "db.lastRun.events='invalid'",
                       "db.lastRun.phases=false",
                       "for i=1,129 do db.lastRun.events[i]={name='x'}end",
                       "for i=1,97 do db.lastRun.phases['p'..i]={count=1}end"]:
            first=machine();first.execute('M:Start();local db=MortoizeStabilityMonitorDB;'+change)
            vm=machine(saved(first))
            vm.execute('assert(M.running and MortoizeStabilityMonitorDB.lastRun==M.trace and MortoizeStabilityMonitorDB.interruptedRun==nil)')

    def test_saved_roundtrip_and_existing_event_phase_traffic_caps_stay_bounded(self):
        first=machine();first.execute("""M:Start()
          for i=1,1000 do M:Mark('event'..i);local token=M:Begin('phase'..i);Clock=Clock+3;M:Finish(token);M:CountTraffic('P'..i,'secret')end
          assert(M.trace.count==128 and M.trace.phaseCount==96 and M.trace.traffic.count==32)
        """)
        vm=machine(saved(first));vm.execute("""local old=MortoizeStabilityMonitorDB.interruptedRun
          assert(old and old.count==128 and old.phaseCount==96 and old.traffic.count==32 and old.traffic.packets==1000)
          local phases,events=0,0;for _ in pairs(old.phases)do phases=phases+1 end;for _ in pairs(old.events)do events=events+1 end
          assert(phases==96 and events==128)
          for _,p in pairs(old.traffic.prefixes)do assert(p.payload==nil and p.target==nil)end
          M:Stop();assert(old==MortoizeStabilityMonitorDB.interruptedRun and old.states.stop==nil)
        """)
        # Full saved data must roundtrip again after current measurement stops.
        vm=machine(saved(vm));vm.execute('assert(not M.running and MortoizeStabilityMonitorDB.interruptedRun.count==128)')


if __name__=='__main__':unittest.main()
