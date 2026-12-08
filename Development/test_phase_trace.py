"""Bounded opt-in phase diagnostics preserve return values, errors and hooks."""
from pathlib import Path
import os,unittest,zipfile
from lupa.lua51 import LuaRuntime
ROOT=Path(__file__).resolve().parents[1]/'Source/MortoizeStabilityMonitor'
def env(enabled=False, saved_source=None):
    l=LuaRuntime(unpack_returned_tuples=True)
    l.execute('''Now=100;Clock=0;SlashCmdList={};function print()end
      function GetTime()return Now end;function debugprofilestop()return Clock end
      function GetNumAddOns()return 0 end;function GetBuildInfo()return '3.3.5','12340'end
      function CreateFrame()F={events={}};function F:Hide()self.hidden=true end;function F:Show()self.hidden=false end
       function F:SetScript(k,v)self[k]=v end;function F:RegisterEvent(e)self.events[e]=true end
       function F:UnregisterEvent(e)self.events[e]=nil end;function F:UnregisterAllEvents()self.events={}end;return F end
      DBM={StartCombat=function(a)Clock=Clock+3;return a,nil,7 end}
      Original=DBM.StartCombat''')
    if saved_source is None:l.globals().MortoizeStabilityMonitorDB=l.table(enabled=enabled)
    else:l.execute(saved_source)
    l.execute('BeforeReload=MortoizeStabilityMonitorDB.lastRun')
    archive=os.environ.get('MONITOR_TEST_ARCHIVE')
    if archive:
        with zipfile.ZipFile(archive)as z:
            s=z.read('MortoizeStabilityMonitor/Monitor.lua').decode('utf-8-sig')
            startup=z.read('MortoizeStabilityMonitor/Startup.lua').decode('utf-8-sig')
    else:
        s=(ROOT/'Monitor.lua').read_text('utf-8-sig');startup=(ROOT/'Startup.lua').read_text('utf-8-sig')
    l.execute(s);l.execute(startup);l.execute("M=MortoizeStabilityMonitor;F.OnEvent(F,'ADDON_LOADED','MortoizeStabilityMonitor')");return l
class PhaseTraceTests(unittest.TestCase):
    def test_default_is_idle_and_opt_in_survives_reload_without_unbounded_state(self):
        l=env();l.execute('''assert(not M.running and F.OnUpdate==nil and DBM.StartCombat==Original)
          M:Start();assert(M.running and MortoizeStabilityMonitorDB.enabled)
          for n=1,1000 do local t=M:Begin('phase'..n);Clock=Clock+3;M:Finish(t);M:Mark('event'..n)end
          local phases,events=0,0;for _ in pairs(M.trace.phases)do phases=phases+1 end
          for _ in pairs(M.trace.events)do events=events+1 end
          assert(phases<=96 and events==128 and M.trace.count==128)
          assert(MortoizeStabilityMonitorDB.lastRun==M.trace)''')
        auto=env(True);auto.execute('assert(M.running and F.OnUpdate and DBM.StartCombat~=Original)')
    def test_wrappers_preserve_nil_return_positions_errors_and_restore_only_owned_hooks(self):
        l=env();l.execute('''M:Start();local a,b,c=DBM.StartCombat('x')
          assert(a=='x' and b==nil and c==7 and M.trace.phases['DBM.StartCombat'].max==3)
          local target={f=function()error('expected marker')end};local original=target.f
          M:Wrap(target,'f','failure');local ok,e=pcall(target.f);assert(not ok and e:find('expected marker',1,true))
          local newer=function()return 'newer'end;target.f=newer;M:Stop()
          assert(target.f==newer and DBM.StartCombat==Original and not MortoizeStabilityMonitorDB.enabled)
          assert(F.OnUpdate==nil and next(F.events)==nil)''')
    def test_equipment_markers_filter_foreign_units_and_frame_gap_is_separate_from_phase_cost(self):
        l=env();l.execute('''M:Start();local n=M.trace.count
          F.OnEvent(F,'UNIT_INVENTORY_CHANGED','raid7');assert(M.trace.count==n)
          F.OnEvent(F,'UNIT_INVENTORY_CHANGED','player');F.OnEvent(F,'PLAYER_REGEN_DISABLED')
          F.OnUpdate(F,.5);assert(M.trace.count==n+3 and M.samples.over250==1)
          assert(M.trace.events[M.trace.next-1].name=='frame-gap')
          assert(next(M.trace.phases)==nil);M:Trace()''')
class TrafficTraceTests(unittest.TestCase):
    def test_carbonite_and_role_phase_targets_are_installed_and_restored(self):
        l=env();l.execute("""
          local function work()Clock=Clock+2;return 'done'end
          MortoizeCarboniteRevisited={Indoor={Decode=work,Locate=work,EnsureData=work},
            Database={Prepare=work,StartRefresh=work,StepRefresh=work}}
          RoleUISync={Core={read=work,transaction=work,bootstrap=work}}
          M:Start();MortoizeCarboniteRevisited.Database:StartRefresh()
          MortoizeCarboniteRevisited.Database:StepRefresh();MortoizeCarboniteRevisited.Indoor:EnsureData()
          RoleUISync.Core.read();RoleUISync.Core.transaction();RoleUISync.Core.bootstrap()
          for _,name in ipairs({'Carbonite.refresh-context','Carbonite.refresh-slice','Carbonite.indoor-data-load',
            'RUIS.capture-all','RUIS.transaction','RUIS.bootstrap'})do
            assert(M.trace.phases[name].count==1 and M.trace.phases[name].max==2)
          end
          M:Stop();assert(MortoizeCarboniteRevisited.Database.StartRefresh==work and RoleUISync.Core.transaction==work)
        """)
    def test_transport_counters_are_opt_in_bounded_and_keep_no_payloads(self):
        l=env();l.execute("""
          M:CountTraffic('X','secret');assert(not M.trace)
          M:Start()
          for n=1,1000 do M:CountTraffic('P'..n,'private payload')end
          local t=M.trace.traffic;assert(t.count==32 and t.packets==1000)
          local bytes=0;for n=1,1000 do bytes=bytes+#('P'..n)+#'private payload'end
          assert(t.bytes==bytes and t.maxWindowPackets==1000 and t.maxWindowBytes==bytes)
          local count=0;for prefix,row in pairs(t.prefixes)do
            count=count+1;assert(row.packets>0 and row.bytes>0 and row.payload==nil and row.target==nil)
          end;assert(count==32)
          Now=Now+.25;M:CountTraffic('X','a');assert(t.windowPackets==1 and t.maxWindowPackets==1000)
          M:Stop();M:CountTraffic('X','ignored');assert(t.packets==1001)
        """)
    def test_native_hooks_install_once_and_keep_original_calls_while_disabled(self):
        l=env();l.execute("""
          hooks={};calls=0
          function SendAddonMessage(...)calls=calls+1;return 'ok'end
          function NotifyInspect()calls=calls+1 end
          function UnitGUID()return 'GUID'end
          function hooksecurefunc(name,fn)hooks[#hooks+1]=name;local old=_G[name]
            _G[name]=function(...)local result=old(...);fn(...);return result end
          end
          M:Start();assert(#hooks==2);assert(SendAddonMessage('P','body')=='ok')
          NotifyInspect('target');assert(calls==2 and M.trace.traffic.packets==1)
          M:Start();assert(#hooks==2);M:Stop();SendAddonMessage('P','off');NotifyInspect('target')
          assert(calls==4 and M.trace.traffic.packets==0)
        """)
if __name__=='__main__':unittest.main()
