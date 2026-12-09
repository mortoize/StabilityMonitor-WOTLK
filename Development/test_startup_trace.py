"""Original-client startup observations preserve native operations and callback ownership."""
import json
from pathlib import Path
import unittest
from test_phase_trace import env

RELEASE_VERSION = json.loads((Path(__file__).resolve().parents[1] / 'release-manifest.json').read_text('utf-8'))['version']

class StartupTraceTests(unittest.TestCase):
    def test_gap_threshold_and_optional_provider_absence_are_explicit(self):
        l=env();l.execute('''M:Start();local state=M.trace.states.start
          assert(not state.wa.available and state.wa.loginFinished==nil and not state.ruis.available and not state.achievements.available)
          Clock=99;Now=100.099;F.OnUpdate(F,.099);assert(#M.trace.firstGaps==0)
          Clock=199;Now=100.199;F.OnUpdate(F,.1)
          Clock=300;Now=100.3;F.OnUpdate(F,.101)
          Clock=400;Now=100.399;F.OnUpdate(F,.099)
          local g=M.trace.firstGaps
          assert(#g==3 and g[1].frame==2 and g[1].ms==100)
          assert(g[2].ms==101 and g[3].ms==99 and g[3].profileDeltaMs==100)
          assert(M.samples.over100==2 and M.samples.over1000==0)''')

    def test_dual_clocks_keep_elapsed_separate_and_reject_profile_backsteps(self):
        l=env();l.execute('''M:Start();Clock=5506;Now=100.267;F.OnUpdate(F,1.122)
          local g=M.trace.firstGaps[1]
          assert(math.abs(g.ms-1122)<.001 and g.profileDeltaMs==5506)
          assert(math.abs(g.timeDeltaMs-267)<.001 and g.frame==1 and g.previousProfile==0)
          Clock=10;Now=100.3;F.OnUpdate(F,.02)
          assert(M.trace.profileClockBacksteps==1 and M.samples.profileMax==5506)
          local token=M:Begin('reset');Clock=2;M:Finish(token)
          local p=M.trace.phases.reset
          assert(p.count==1 and p.invalidClock==1 and p.total==0 and p.max==0)
          assert(M.trace.profileClockBacksteps==2)
          Clock=4;local t=M:Begin('valid');Clock=9;M:Finish(t)
          assert(M.trace.phases.valid.max==5)''')

    def test_first_and_worst_gaps_survive_event_ring_saturation_with_saved_samples(self):
        l=env();l.execute('''M:Start();Clock=5506;Now=105.506;F.OnUpdate(F,5.506)
          for n=1,1000 do Clock=Clock+200;Now=Now+.2;F.OnUpdate(F,.2)end
          M:Stop();local t=MortoizeStabilityMonitorDB.lastRun
          assert(t.count==128 and #t.firstGaps==8 and #t.worstGaps==8)
          assert(t.firstGaps[1].frame==1 and t.firstGaps[1].profileDeltaMs==5506)
          assert(t.worstGaps[1].frame==1 and t.worstGaps[1].score==5506)
          assert(t.worstGaps[8].score==200)
          assert(t.samples.frames==1001 and math.abs(t.samples.max-5.506)<.001)
          assert(t.samples.over1000==1 and t.states.stop.frame==1001)
          assert(not MortoizeStabilityMonitorDB.enabled)''')

    def test_start_pew_stop_copy_readiness_and_build_without_mutating_providers(self):
        l=env();l.globals().ExpectedMonitorVersion=RELEASE_VERSION;l.execute('''cvarReads=0
          function GetCVar(k)assert(k=='scriptProfile');cvarReads=cvarReads+1;return '0'end
          function SetCVar()error('must not change CVar')end
          local finished=false;local queue=3
          WeakAuras={IsLoginFinished=function()return finished end,
            MortoizePerformance={QueueStatus=function()return queue,2,1 end}}
          RoleUISync={Core={pending='Login',wait=.25,initialized=true,busy=false}}
          DataStore_Achievements={MortoizePerformance={batches=64,maxMS=1.7,running=true}}
          M:Start();local start=M.trace.states.start
          assert(start.build=='12340' and start.monitorVersion==ExpectedMonitorVersion and start.scriptProfile=='0')
          assert(start.wa.loginFinished==false and start.wa.urgent==3 and start.wa.normal==2 and start.wa.background==1)
          Now=101;F.OnEvent(F,'PLAYER_ENTERING_WORLD');local pew=M.trace.states.pew
          assert(pew.at==101 and pew.frame==0 and M.trace.pewCount==1)
          Now=102;F.OnEvent(F,'PLAYER_ENTERING_WORLD');assert(M.trace.states.pew==pew and M.trace.pewCount==2)
          Clock=20;F.OnUpdate(F,.02);finished=true;queue=0
          RoleUISync.Core.pending=nil;RoleUISync.Core.wait=0;DataStore_Achievements.MortoizePerformance.running=false
          M:Stop();local stop=M.trace.states.stop
          assert(stop.wa.loginFinished and stop.wa.urgent==0 and stop.ruis.pending==nil and stop.ruis.wait==0)
          assert(stop.achievements.batches==64 and stop.achievements.maxMS==1.7 and not stop.achievements.running)
          assert(start.wa.loginFinished==false and start.ruis.pending=='Login' and start.achievements.running)
          assert(cvarReads==4)''')

    def test_actual_cached_map_script_is_measured_and_only_owned_callbacks_are_restored(self):
        l=env();l.execute('''local nativeFrame={scripts={}}
          function nativeFrame:GetScript(k)return self.scripts[k]end
          function nativeFrame:SetScript(k,v)self.scripts[k]=v end
          function nativeFrame:IsProtected()return false end
          local function cached(self,arg)
            assert(this==self and arg==.02);Clock=Clock+5506;return 'map',nil,7
          end
          nativeFrame:SetScript('OnUpdate',cached)
          MortoizeCarboniteRevisited={};Nx={Map={Map1={[1]={Frm=nativeFrame}}}}
          Nx.Map.OnU=function()error('cached callback must be used')end
          M:Start();local wrapper=nativeFrame:GetScript('OnUpdate')
          assert(wrapper~=cached and M.trace.targets['Carbonite.map-frame.1'])
          M:InstallPhases();assert(nativeFrame:GetScript('OnUpdate')==wrapper)
          this=nativeFrame;local a,b,c=wrapper(nativeFrame,.02)
          assert(a=='map' and b==nil and c==7 and M.trace.phases['Carbonite.map-frame.1'].max==5506)
          assert(M.trace.attachments['Carbonite.map-frame.1'].frame==0)
          M:Stop();assert(nativeFrame:GetScript('OnUpdate')==cached)
          M:Start();local newer=function()return 'newer'end
          nativeFrame:SetScript('OnUpdate',newer);M:InstallStartupPhases();M:Stop()
          assert(nativeFrame:GetScript('OnUpdate')==newer)
          local ok,err=pcall(function()M:Start();local broken={scripts={OnUpdate=function()error('map failure')end}}
            function broken:GetScript(k)return self.scripts[k]end
            function broken:SetScript(k,v)self.scripts[k]=v end
            M:WrapScript(broken,'OnUpdate','broken');broken:GetScript('OnUpdate')()
          end)
          assert(not ok and tostring(err):find('map failure',1,true))''')

    def test_protected_and_excess_script_targets_are_not_modified(self):
        l=env();l.execute('''M:Start();local protected={}
          function protected:IsProtected()return true end
          function protected:GetScript()error('protected access')end
          function protected:SetScript()error('protected write')end
          assert(not M:WrapScript(protected,'OnUpdate','protected'))
          for n=1,9 do local f={fn=function()end}
            function f:GetScript()return self.fn end;function f:SetScript(_,fn)self.fn=fn end
            local old=f.fn;local ok=M:WrapScript(f,'OnUpdate','cached'..n)
            assert(ok==(n<=8));assert((f.fn~=old)==(n<=8))
          end
          assert(#M.scriptWrappers==8)''')

    def test_late_cached_callback_attachment_records_coverage_start_and_retry_is_bounded(self):
        l=env();l.execute('''M:Start();assert(not M.trace.targets['Carbonite.map-frame.1'])
          local frame={callback=function()Clock=Clock+3 end}
          function frame:GetScript()return self.callback end
          function frame:SetScript(_,fn)self.callback=fn end
          MortoizeCarboniteRevisited={};Nx={Map={Map1={[1]={Frm=frame}}}}
          Now=101;F.OnUpdate(F,.02)
          local attached=M.trace.attachments['Carbonite.map-frame.1']
          assert(attached.frame==1 and attached.at==101)
          frame.callback();assert(M.trace.phases['Carbonite.map-frame.1'].max==3)
          local wrapper=frame.callback;Now=101.2;F.OnUpdate(F,.02);assert(frame.callback==wrapper)
          Now=102;F.OnUpdate(F,.02);assert(frame.callback==wrapper and M.trace.attachments['Carbonite.map-frame.1']==attached)''')

    def test_whole_elvui_and_role_paths_record_module_identity_and_restore(self):
        l=env();l.execute('''local e={}
          function e:CallLoadedModule(object)Clock=Clock+7;return object[1],nil,9 end
          function e:Initialize()self:CallLoadedModule({'UnitFrames'});Clock=Clock+3 end
          function e:UpdateAll()Clock=Clock+5 end
          ElvUI={e};local init=e.Initialize
          RoleUISync={Core={transition=function()Clock=Clock+11 end,resolve=function()Clock=Clock+2 end}}
          M:Start();e:Initialize();e:UpdateAll();RoleUISync.Core.transition();RoleUISync.Core.resolve()
          assert(M.trace.phases['ElvUI.initialize'].max==10)
          assert(M.trace.phases['ElvUI.module'].max==7 and M.trace.phases['ElvUI.module'].maxDetail=='UnitFrames')
          assert(M.trace.phases['RUIS.transition'].max==11 and M.trace.phases['RUIS.resolve'].max==2)
          local a,b,c=e:CallLoadedModule({'Bags'});assert(a=='Bags' and b==nil and c==9)
          M:Stop();assert(e.Initialize==init)
          e:Initialize();assert(M.trace.phases['ElvUI.initialize'].count==1)''')

    def test_detail_and_phase_bounds_do_not_merge_uid_names_or_hide_cross_frame_calls(self):
        l=env();l.execute('''M:Start()
          local a=M:Begin('WA.add','uidA');Clock=2;M:Finish(a)
          local b=M:Begin('WA.add','uidB');Clock=10;F.OnUpdate(F,.01);Clock=13;M:Finish(b)
          local p=M.trace.phases['WA.add']
          assert(p.count==2 and p.max==11 and p.total==13 and p.maxDetail=='uidB')
          assert(p.crossFrame==1 and p.maxFrame==0 and p.maxEndFrame==1)
          assert(M.trace.phaseCount==1)
          local token=M:Begin('long',string.rep('x',1000));Clock=15;M:Finish(token)
          assert(#M.trace.phases.long.maxDetail==64)''')

    def test_previous_run_tokens_and_retained_foreign_wrappers_do_not_reactivate(self):
        l=env();l.execute('''local nativeFrame={callback=function()Clock=Clock+2;return 'cached',nil,8 end}
          function nativeFrame:GetScript()return self.callback end
          function nativeFrame:SetScript(_,fn)self.callback=fn end
          MortoizeCarboniteRevisited={};Nx={Map={Map1={[1]={Frm=nativeFrame}}}}
          M:Start();local previous=M.trace;local old=M:Begin('old-token')
          local oldMethod=DBM.StartCombat;DBM.StartCombat=function(...)return oldMethod(...)end
          local oldScript=nativeFrame.callback;nativeFrame.callback=function(...)return oldScript(...)end
          M:Stop();M:Start();assert(M.trace.generation==previous.generation+1)
          local a,b,c=DBM.StartCombat('x');assert(a=='x' and b==nil and c==7)
          local d,e,f=nativeFrame.callback();assert(d=='cached' and e==nil and f==8)
          M:Finish(old)
          assert(M.trace.phases['DBM.StartCombat'].count==1 and M.trace.phases['DBM.StartCombat'].max==3)
          assert(M.trace.phases['Carbonite.map-frame.1'].count==1 and M.trace.phases['Carbonite.map-frame.1'].max==2)
          assert(M.trace.phases['old-token']==nil)
          assert(previous.phases['DBM.StartCombat']==nil and previous.phases['Carbonite.map-frame.1']==nil)
        ''')


def dispatch_env():
    l=env();l.execute('''
      local function frame(script,body)local f={scripts={[script]=body}}
        function f:GetScript(k)return self.scripts[k]end
        function f:SetScript(k,v)self.scripts[k]=v end
        function f:IsProtected()return false end;return f
      end
      EventFrame=frame('OnEvent',function(...)if EventBody then return EventBody(...)end end)
      TimerFrame=frame('OnUpdate',function(...)if TimerBody then return TimerBody(...)end end)
      EventLib={frame=EventFrame,events={events={}}};TimerLib={frame=TimerFrame,activeTimers={}}
      LibStub={GetLibrary=function(_,name,silent)
        assert(silent==true)
        if name=='AceEvent-3.0'then return EventLib,4 end
        if name=='AceTimer-3.0'then return TimerLib,1017 end
      end}
    ''');return l


class SharedDispatchTests(unittest.TestCase):
    def test_shared_event_and_timer_frames_preserve_payloads_returns_and_owned_restore(self):
        l=dispatch_env();l.execute('''
          function EventBody(frame,event,payload,n,tail)
            assert(frame==EventFrame and event=='PLAYER_ALIVE'and payload=='private payload'and n==17 and tail==nil)
            Clock=Clock+5376;return 'event',nil,9
          end
          function TimerBody(frame,dt)assert(frame==TimerFrame and dt==.02);Clock=Clock+4;return 'timer',nil,8 end
          local e=EventFrame:GetScript('OnEvent');local t=TimerFrame:GetScript('OnUpdate')
          M:Start();local a,b,c=EventFrame:GetScript('OnEvent')(EventFrame,'PLAYER_ALIVE','private payload',17,nil)
          assert(a=='event'and b==nil and c==9)
          local d,f,g=TimerFrame:GetScript('OnUpdate')(TimerFrame,.02);assert(d=='timer'and f==nil and g==8)
          assert(M.trace.phases['AceEvent.dispatch'].max==5376 and M.trace.phases['AceEvent.dispatch'].maxDetail=='PLAYER_ALIVE')
          assert(M.trace.phases['AceTimer.dispatch'].max==4)
          local function check(v)if type(v)=='table'then for _,x in pairs(v)do check(x)end
            elseif type(v)=='string'then assert(v~='private payload')end end;check(M.trace)
          assert(M.trace.states.start.dispatch.eventMinor==4 and M.trace.states.start.dispatch.timerMinor==1017)
          M:Stop();assert(EventFrame:GetScript('OnEvent')==e and TimerFrame:GetScript('OnUpdate')==t)
        ''')

    def test_datastore_alive_owner_and_first_alive_snapshot_are_retained(self):
        l=dispatch_env();l.execute('''
          DataStore_Characters={PLAYER_ALIVE=function(self,event,a,b)
            assert(self==DataStore_Characters and event=='PLAYER_ALIVE'and a==nil and b==7)
            Clock=Clock+5376;return 'alive',nil,3
          end}
          local original=DataStore_Characters.PLAYER_ALIVE
          function EventBody(frame,event,a,b)return Registered(DataStore_Characters,event,a,b)end
          M:Start();Registered=DataStore_Characters.PLAYER_ALIVE
          assert(F.events.PLAYER_ALIVE and Registered~=original)
          local a,b,c=EventFrame:GetScript('OnEvent')(EventFrame,'PLAYER_ALIVE',nil,7)
          assert(a=='alive'and b==nil and c==3)
          assert(M.trace.phases['DataStore.player-alive'].max==5376)
          assert(M.trace.phases['DataStore.player-alive'].maxDetail=='DataStore_Characters')
          F.OnEvent(F,'PLAYER_ALIVE');local first=M.trace.states.alive
          Now=110;F.OnEvent(F,'PLAYER_ALIVE')
          assert(first==M.trace.states.alive and first.at==100 and M.trace.aliveCount==2)
          M:Stop();assert(DataStore_Characters.PLAYER_ALIVE==original)
        ''')

    def test_registry_snapshot_is_read_only_and_timer_count_is_bounded(self):
        l=dispatch_env();l.execute('''
          DataStore_Characters={PLAYER_ALIVE=function()end}
          local registry=setmetatable({},{__index=function()error('must not autovivify registry')end})
          EventLib.events.events=registry;M:Start()
          assert(next(M.trace.states.start.dispatch.aliveRegisteredOwners)==nil)
          local registered={[DataStore_Characters]=function()end}
          rawset(registry,'PLAYER_ALIVE',registered)
          for n=1,512 do TimerLib.activeTimers[n]={}end
          local a=M:CaptureState('boundary');assert(a.dispatch.timerCount==512 and a.dispatch.timerCountCapped)
          TimerLib.activeTimers[513]={};local b=M:CaptureState('over')
          assert(b.dispatch.timerCount==512 and b.dispatch.timerCountCapped and b.dispatch.aliveRegisteredOwners.DataStore_Characters)
          assert(rawget(registry,'PLAYER_ALIVE')==registered and rawget(registered,DataStore_Characters)~=nil)
          assert(next(M.trace.states.start.dispatch.aliveRegisteredOwners)==nil)
        ''')


class RaidHelperTraceTests(unittest.TestCase):
    def test_raidhelper_event_separates_roster_hash_and_transport_without_payloads(self):
        l=env();l.execute('''
          local driver={scripts={}}
          function driver:GetScript(k)return self.scripts[k]end
          function driver:SetScript(k,v)self.scripts[k]=v end
          function driver:IsProtected()return false end
          MortoizesRaidHelper={driver=driver};local r=MortoizesRaidHelper
          function r:SHA256(body)assert(body=='private hash input');Clock=Clock+3000;return 'digest'end
          function r:RefreshRoster()local digest=self:SHA256('private hash input');Clock=Clock+10;return digest,nil,7 end
          function r:TransportTick()Clock=Clock+2;return 'sent'end
          local originalHash=r.SHA256;local originalRoster=r.RefreshRoster;local originalTransport=r.TransportTick
          local originalEvent=function(self,event,a,b)
            assert(self==driver and event=='GUILD_ROSTER_UPDATE' and a==nil and b==7)
            local x,y,z=r:RefreshRoster();Clock=Clock+20;return x,y,z
          end
          driver:SetScript('OnEvent',originalEvent)
          function GetCVar()return '0'end
          local writes=0;function SetCVar()writes=writes+1 end
          M:Start();assert(M.trace.targets['MRH.event'] and M.trace.targets['MRH.roster'])
          local a,b,c=driver:GetScript('OnEvent')(driver,'GUILD_ROSTER_UPDATE',nil,7)
          assert(a=='digest' and b==nil and c==7 and writes==0)
          assert(M.trace.phases['MRH.event'].max==3030 and M.trace.phases['MRH.event'].maxDetail=='GUILD_ROSTER_UPDATE')
          assert(M.trace.phases['MRH.roster'].max==3010 and M.trace.phases['MRH.hash'].max==3000)
          assert(M.trace.phases['MRH.hash'].maxDetail==nil and M.trace.phases['MRH.roster'].maxDetail==nil)
          assert(r:TransportTick()=='sent' and M.trace.phases['MRH.transport'].max==2)
          for _,event in pairs(M.trace.events)do assert(event.detail~='private hash input')end
          assert(not M.trace.cpu.enabled and #M.trace.cpu.snapshots==0)
          M:Stop();assert(driver:GetScript('OnEvent')==originalEvent)
          assert(r.SHA256==originalHash and r.RefreshRoster==originalRoster and r.TransportTick==originalTransport)
        ''')

    def test_late_raidhelper_hooks_preserve_errors_protection_and_foreign_ownership(self):
        l=env();l.execute('''
          M:Start();assert(not M.trace.targets['MRH.event'] and not M.trace.targets['MRH.roster'])
          local driver={scripts={},protected=true}
          function driver:GetScript(k)return self.scripts[k]end
          function driver:SetScript(k,v)self.scripts[k]=v end
          function driver:IsProtected()return self.protected end
          local original=function()error('expected MRH marker')end
          driver:SetScript('OnEvent',original);MortoizesRaidHelper={driver=driver,RefreshRoster=original}
          M:InstallStartupPhases();assert(driver:GetScript('OnEvent')==original and not M.trace.targets['MRH.event'])
          driver.protected=false;Now=101;M:InstallStartupPhases()
          local wrapper=driver:GetScript('OnEvent');assert(wrapper~=original and M.trace.attachments['MRH.event'].at==101)
          M:InstallStartupPhases();assert(driver:GetScript('OnEvent')==wrapper)
          local ok,err=pcall(wrapper,driver,'GUILD_ROSTER_UPDATE')
          assert(not ok and err:find('expected MRH marker',1,true) and M.trace.phases['MRH.event'].count==1)
          ok,err=pcall(MortoizesRaidHelper.RefreshRoster)
          assert(not ok and err:find('expected MRH marker',1,true) and M.trace.phases['MRH.roster'].count==1)
          local foreign=function()return 'foreign'end;driver:SetScript('OnEvent',foreign)
          M:Stop();assert(driver:GetScript('OnEvent')==foreign and MortoizesRaidHelper.RefreshRoster==original)
          pcall(wrapper,driver,'GUILD_ROSTER_UPDATE');assert(M.trace.phases['MRH.event'].count==1)
        ''')



class CachedCarboniteEventTests(unittest.TestCase):
    def test_cached_guild_and_friend_registry_slots_are_measured_through_dynamic_dispatch(self):
        l=env();l.execute("""
          Calls=0;Payload='private marker';MortoizeCarboniteRevisited={};Nx={Com={},Eve={}}
          local function handler(first,event,a,b,c)
            assert(first==nil and a==Payload and b==nil and c==7);Calls=Calls+1
            Clock=Clock+(event=='GUILD_ROSTER_UPDATE'and 3 or 5)
            return event,nil,7,nil,11
          end
          Nx.Com.OF_=handler;Nx.Eve.GUILD_ROSTER_UPDATE=handler;Nx.Eve.FRIENDLIST_UPDATE=handler
          function Nx:NXOnEvent(event,...)return self.Eve[event](nil,event,...)end
          local function xml(event,...)return Nx:NXOnEvent(event,...)end
          M:Start();assert(Nx.Com.OF_==handler)
          Nx.Com.OF_=function()error('registry must retain cached handler')end
          local a,b,c,d,e=xml('GUILD_ROSTER_UPDATE',Payload,nil,7)
          assert(a=='GUILD_ROSTER_UPDATE'and b==nil and c==7 and d==nil and e==11)
          xml('FRIENDLIST_UPDATE',Payload,nil,7)
          local g=M.trace.phases['Carbonite.guild-roster'];local f=M.trace.phases['Carbonite.friend-list']
          assert(Calls==2 and g.count==1 and g.total==3 and f.count==1 and f.total==5)
          assert(g.maxDetail==nil and f.maxDetail==nil)
          assert(M.trace.targets['Carbonite.guild-roster']and M.trace.attachments['Carbonite.friend-list'].frame==0)
          M:Stop();assert(Nx.Eve.GUILD_ROSTER_UPDATE==handler and Nx.Eve.FRIENDLIST_UPDATE==handler)
        """)

    def test_cached_registry_late_attachment_errors_and_foreign_hook_keep_ownership(self):
        l=env();l.execute("""
          MortoizeCarboniteRevisited={blocked=true};Nx={};Bomb={};Calls=0
          local function native(first,event,...)Calls=Calls+1;Clock=Clock+4;error(Bomb,0)end
          M:Start();assert(not M.trace.targets['Carbonite.guild-roster'])
          MortoizeCarboniteRevisited.blocked=false;Nx.Eve={GUILD_ROSTER_UPDATE=native,FRIENDLIST_UPDATE=native}
          M:InstallStartupPhases();local wrapped=Nx.Eve.GUILD_ROSTER_UPDATE
          M:InstallStartupPhases();assert(Nx.Eve.GUILD_ROSTER_UPDATE==wrapped)
          local ok,why=pcall(wrapped,nil,'GUILD_ROSTER_UPDATE');assert(not ok and why==Bomb and Calls==1)
          assert(M.trace.phases['Carbonite.guild-roster'].total==4)
          local previous=M.trace;local foreign=function(...)return wrapped(...)end
          Nx.Eve.GUILD_ROSTER_UPDATE=foreign;M:Stop()
          assert(Nx.Eve.GUILD_ROSTER_UPDATE==foreign and Nx.Eve.FRIENDLIST_UPDATE==native)
          local ok,why=pcall(foreign,nil,'GUILD_ROSTER_UPDATE');assert(not ok and why==Bomb and Calls==2)
          assert(previous.phases['Carbonite.guild-roster'].count==1)
        """)

if __name__=='__main__':
    unittest.main()
