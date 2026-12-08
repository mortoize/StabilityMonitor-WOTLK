"""Original-client first-frame callback observations preserve addon behavior."""
import unittest
from test_phase_trace import env

BOOT=r'''
function Consumer(source,body)
 local fn=assert(loadstring('return function(self,event,unit,...) '..body..' end',source))()
 local f={fn=fn,original=fn}
 function f:GetScript(k)assert(k=='OnEvent');return self.fn end
 function f:SetScript(k,v)assert(k=='OnEvent');self.fn=v end
 function f:IsProtected()return false end
 return f
end
Frames={};Queries=0
function GetFramesRegisteredForEvent(event)
 assert(event=='GUILD_ROSTER_UPDATE'or event=='PLAYER_GUILD_UPDATE');Queries=Queries+1
 return unpack(Frames)
end
'''
def fixture():
    v=env();v.execute(BOOT);return v

class GuildConsumerTests(unittest.TestCase):
    def test_idle_and_missing_native_api_do_not_attach_or_change_cvars(self):
        v=fixture();v.execute('''assert(Queries==0)
          function SetCVar()error('CVar write')end
          GetFramesRegisteredForEvent=nil;M:Start()
          assert(M.trace.guildConsumers.reason=='native-api-unavailable')
          assert(M.trace.guildConsumers.count==0);M:Stop()''')

    def test_callback_sources_counts_unit_partitions_and_nil_tuple_are_preserved(self):
        v=fixture();v.execute(r'''
          A=Consumer([[@Interface\AddOns\ElvUI_GRM\Main.lua]],
            "assert(self==A and event=='PLAYER_GUILD_UPDATE');if unit=='player'then assert(select('#',...)==1 and ...==12)end;Clock=Clock+3;return 'ok',nil,7,nil,5,nil,7,nil,9,nil,11")
          Frames={A};M:Start();assert(A.fn~=A.original)
          local a,b,c,d,e,f,g,h,i,j,k=A.fn(A,'PLAYER_GUILD_UPDATE','player',12)
          assert(a=='ok'and b==nil and c==7 and d==nil and e==5 and f==nil and g==7 and h==nil and i==9 and j==nil and k==11)
          assert(select('#',A.fn(A,'PLAYER_GUILD_UPDATE','target'))==11)
          A.fn(A,'PLAYER_GUILD_UPDATE');local r=M.trace.guildConsumers.consumers[1]
          assert(r.source=='ElvUI_GRM/Main.lua'and r.sourceOwner=='ElvUI_GRM')
          local p=r.events.PLAYER_GUILD_UPDATE
          assert(p.calls==3 and p.total==9 and p.max==3 and p.units.player==1 and p.units.other==1 and p.units.missing==1)
          assert(p.frames[1].calls==3 and p.frames[1].total==9)
          assert(p.unit==nil and p.payload==nil);M:Stop()
          assert(A.fn==A.original and MortoizeStabilityMonitorDB.lastRun.guildConsumers==M.trace.guildConsumers)
        ''')

    def test_errors_keep_object_identity_and_unrelated_events_are_forwarded_once(self):
        v=fixture();v.execute(r'''
          Bomb={};Calls=0;A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua',
            "Calls=Calls+1;if event=='PLAYER_GUILD_UPDATE'then Clock=Clock+4;error(Bomb,0)end;return unit,nil,9")
          Frames={A};M:Start();local ok,e=pcall(A.fn,A,'PLAYER_GUILD_UPDATE','player')
          assert(not ok and e==Bomb and Calls==1)
          local x,y,z=A.fn(A,'OTHER','private');assert(x=='private'and y==nil and z==9 and Calls==2)
          local p=M.trace.guildConsumers.consumers[1].events.PLAYER_GUILD_UPDATE
          assert(p.calls==1 and p.errors==1 and p.total==4 and M.trace.guildConsumers.consumers[1].events.OTHER==nil)
        ''')

    def test_first_eight_frame_boundary_and_phase_capacity_are_independent(self):
        v=fixture();v.execute(r'''
          A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','Clock=Clock+2');Frames={A};M:Start()
          for n=1,1000 do local t=M:Begin('phase'..n);M:Finish(t)end
          M.samples.frames=7;A.fn(A,'GUILD_ROSTER_UPDATE');M.samples.frames=8;A.fn(A,'GUILD_ROSTER_UPDATE')
          local p=M.trace.guildConsumers.consumers[1].events.GUILD_ROSTER_UPDATE
          assert(p.calls==1 and p.total==2 and p.frames[8].calls==1 and p.frames[9]==nil and M.trace.phaseCount==96)
          local n=Queries;M:InstallStartupPhases();assert(Queries==n)
        ''')

    def test_untrusted_protected_native_and_invalid_dump_callbacks_are_skipped(self):
        v=fixture();v.execute(r'''
          A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','');A.IsProtected=function()return true end
          A.GetScript=function()error('protected access')end
          B=Consumer('@Interface/AddOns/Blizzard_GuildUI/Blizzard_GuildUI.lua','')
          C=Consumer('@Interface/AddOns/Unapproved/Other.lua','')
          D=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','');D.fn=print
          Frames={A,B,C,D};M:Start();assert(M.trace.guildConsumers.count==0)
          assert(B.fn==B.original and C.fn==C.original and D.fn==print)
          local dump=string.dump;string.dump=function()return 'invalid' end
          Frames={B};Now=Now+.2;M:InstallStartupPhases();assert(M.trace.guildConsumers.count==0);string.dump=dump
        ''')

    def test_consumer_and_discovery_limits_do_not_consume_existing_script_slots(self):
        v=fixture();v.execute(r'''
          for n=1,100 do Frames[n]=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','Clock=Clock+1')end
          M:Start();local g=M.trace.guildConsumers
          assert(g.count==32 and g.discoveryTruncated and #g.consumers==32)
          assert(Frames[32].fn~=Frames[32].original and Frames[33].fn==Frames[33].original)
          assert(not M.scriptWrappers or #M.scriptWrappers==0)
          local before=Queries;for n=1,100 do Now=Now+.2;M:InstallStartupPhases()end
          assert(Queries<=16 and Queries>=before)
        ''')

    def test_duplicate_discovery_outer_wrapper_and_foreign_hook_ownership(self):
        v=fixture();v.execute(r'''
          A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','Clock=Clock+2');Frames={A};M:Start()
          local first=A.fn;Now=Now+.2;M:InstallStartupPhases();assert(A.fn==first and M.trace.guildConsumers.count==1)
          assert(M:WrapScript(A,'OnEvent','outer',2));A.fn(A,'PLAYER_GUILD_UPDATE','player')
          assert(M.trace.guildConsumers.consumers[1].events.PLAYER_GUILD_UPDATE.calls==1)
          M:Stop();assert(A.fn==A.original)
          M:Start();local foreign=function()return 'foreign'end;A.fn=foreign;M:Stop();assert(A.fn==foreign)
        ''')

    def test_stop_restart_during_callback_does_not_write_to_either_trace(self):
        v=fixture();v.execute(r'''
          A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua',
            "local action=Action;Action=nil;if action then action()end;Clock=Clock+2;return 'done'")
          Frames={A};M:Start();Old=M.trace;local stale=A.fn
          Action=function()M:Stop();M:Start()end;assert(stale(A,'PLAYER_GUILD_UPDATE','player')=='done')
          assert(Old.guildConsumers.consumers[1].events.PLAYER_GUILD_UPDATE==nil)
          assert(M.trace.guildConsumers.consumers[1].events.PLAYER_GUILD_UPDATE==nil)
          stale(A,'PLAYER_GUILD_UPDATE','player');assert(M.trace.guildConsumers.consumers[1].events.PLAYER_GUILD_UPDATE==nil)
        ''')

    def test_clock_backstep_keeps_call_count_without_negative_cost(self):
        v=fixture();v.execute(r'''
          A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','Clock=Clock-1');Frames={A};M:Start();Clock=10
          A.fn(A,'PLAYER_GUILD_UPDATE','player')
          local p=M.trace.guildConsumers.consumers[1].events.PLAYER_GUILD_UPDATE
          assert(p.calls==1 and p.invalidClock==1 and p.total==0 and p.max==0)
        ''')

    def test_32bit_little_and_big_endian_source_metadata_are_read_without_execution(self):
        for endian in (0,1):
            with self.subTest(endian=endian):
                v=fixture();v.globals().Endian=endian
                v.execute(r'''
                  A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','Clock=Clock+1');Frames={A}
                  local source='@Interface/AddOns/ElvUI_GRM/Main.lua'..'\0'
                  local size=Endian==1 and string.char(#source,0,0,0)or string.char(0,0,0,#source)
                  string.dump=function()return '\27Lua\81\0'..string.char(Endian,4,4,4,8,0)..size..source end
                  M:Start();assert(M.trace.guildConsumers.count==1)
                  A.fn(A,'GUILD_ROSTER_UPDATE');assert(M.trace.guildConsumers.consumers[1].events.GUILD_ROSTER_UPDATE.total==1)
                ''')

    def test_native_discovery_and_script_access_errors_remain_bounded_and_fail_closed(self):
        v=fixture();v.execute(r'''
          GetFramesRegisteredForEvent=function()Queries=Queries+1;error('native unavailable')end
          M:Start();assert(M.trace.guildConsumers.discoveryErrors==2 and M.trace.guildConsumers.count==0)
          M:Stop();GetFramesRegisteredForEvent=function()return A,B,C end
          A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','');A.IsProtected=function()error('protection unavailable')end
          A.GetScript=function()error('protected access')end
          B=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','');B.GetScript=function()error('access unavailable')end
          C=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','');C.SetScript=function()error('write unavailable')end
          M:Start();assert(M.trace.guildConsumers.count==0 and M.trace.guildConsumers.attachErrors==2)
          assert(C.fn==C.original);M:Stop()
        ''')

    def test_late_callback_attachment_records_coverage_without_double_wrapping(self):
        v=fixture();v.execute(r'''
          M:Start();assert(M.trace.guildConsumers.count==0)
          A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','Clock=Clock+2');Frames={A}
          Now=Now+.2;M.samples.frames=2;M:InstallStartupPhases()
          assert(M.trace.guildConsumers.consumers[1].attachedFrame==2)
          A.fn(A,'PLAYER_GUILD_UPDATE','player');M:Stop();assert(A.fn==A.original)
        ''')

    def test_frame_that_becomes_protected_is_not_written_during_stop(self):
        v=fixture();v.execute(r'''
          A=Consumer('@Interface/AddOns/ElvUI_GRM/Main.lua','Clock=Clock+2');Frames={A};M:Start()
          local wrapper=A.fn;A.IsProtected=function()return true end
          A.SetScript=function()error('protected restore')end;M:Stop();assert(A.fn==wrapper)
          wrapper(A,'PLAYER_GUILD_UPDATE','player');assert(Clock==2)
          assert(M.trace.guildConsumers.consumers[1].events.PLAYER_GUILD_UPDATE==nil)
        ''')

    def test_pre_world_discovery_reserves_passes_for_late_elvui_callbacks(self):
        v=fixture();v.execute(r'''
          M:Start();for n=1,20 do Now=Now+.2;M:InstallStartupPhases()end
          assert(M.trace.guildConsumers.discoveryPasses==4 and Queries==8)
          A=Consumer('@Interface/AddOns/ElvUI/Core/Tags.lua','Clock=Clock+3');Frames={A}
          F.OnEvent(F,'PLAYER_ENTERING_WORLD')
          assert(M.trace.guildConsumers.count==1 and M.trace.guildConsumers.discoveryPasses==5)
          A.fn(A,'PLAYER_GUILD_UPDATE','target')
          assert(M.trace.guildConsumers.consumers[1].events.PLAYER_GUILD_UPDATE.total==3)
        ''')

if __name__=='__main__':unittest.main(verbosity=2)
