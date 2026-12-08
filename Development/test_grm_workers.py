"""Direct synchronous and coroutine-worker phase measurements on original Lua 5.1."""
import unittest
from test_phase_trace import env

FRAME = """
function frame(fn,protected)
 local f={OnUpdate=fn,protected=protected}
 function f:GetScript(k)return self[k]end
 function f:SetScript(k,v)self[k]=v end
 function f:IsProtected()return self.protected end
 return f
end
"""

class GRMWorkerTests(unittest.TestCase):
    def test_synchronous_targets_preserve_receiver_nil_tuple_and_inclusive_cost(self):
        l=env();l.execute(FRAME);l.execute("""
          local records={};local marker={};local calls=0
          GRM335={Roster={},Personal={}}
          function GRM335.Personal:Refresh(a,b,c)
           assert(self==GRM335.Personal and a==marker and b==nil and c==9)
           calls=calls+1;Clock=Clock+3;return records,nil,marker,nil
          end
          local original=GRM335.Personal.Refresh
          function GRM335.Roster:Scan(a,b,c)
           assert(self==GRM335.Roster);Clock=Clock+4;return GRM335.Personal:Refresh(a,b,c)
          end
          local scan=GRM335.Roster.Scan
          M:Start();assert(M.trace.phases['GRM.guild-scan']==nil)
          local function pack(...)return {n=select('#',...),...}end
          local v=pack(GRM335.Roster:Scan(marker,nil,9))
          assert(v.n==4 and v[1]==records and v[2]==nil and v[3]==marker and v[4]==nil and calls==1)
          local a=M.trace.phases['GRM.guild-scan'];local b=M.trace.phases['GRM.personal-refresh']
          assert(a.count==1 and a.total==7 and a.max==7 and b.count==1 and b.total==3 and b.max==3)
          assert(M.trace.targets['GRM.guild-scan'] and M.trace.targets['GRM.personal-refresh'])
          M:Stop();assert(GRM335.Roster.Scan==scan and GRM335.Personal.Refresh==original)
        """)

    def test_coroutine_workers_keep_yields_and_exclude_time_between_frames(self):
        l=env();l.execute(FRAME);l.execute("""
          GRM335={PersonalIndex={},PersonalIntegrations={}}
          local expected={};local steps={0,0};local original={};local jobs={}
          for i,key in ipairs({'PersonalIndex','PersonalIntegrations'})do
           local module=GRM335[key]
           local method=i==1 and 'Build' or 'RebuildReferences'
           module[method]=function()steps[i]=steps[i]+1;Clock=Clock+7;coroutine.yield('pending')
            steps[i]=steps[i]+1;Clock=Clock+11;return expected end
           original[i]=module[method]
           module.frame=frame(function(self,dt,arg)
            assert(self==module.frame and dt==.02 and arg==expected)
            jobs[i]=jobs[i] or coroutine.create(function()return module[method](module)end)
            local ok,result=coroutine.resume(jobs[i]);assert(ok,result);return result,nil,9,nil
           end)
          end
          M:Start();assert(GRM335.PersonalIndex.Build==original[1] and GRM335.PersonalIntegrations.RebuildReferences==original[2])
          for i,key in ipairs({'PersonalIndex','PersonalIntegrations'})do
           local f=GRM335[key].frame;local a,b,c=f:OnUpdate(.02,expected)
           assert(a=='pending' and b==nil and c==9 and coroutine.status(jobs[i])=='suspended')
          end
          Clock=Clock+500;M.samples.frames=2
          for i,key in ipairs({'PersonalIndex','PersonalIntegrations'})do
           local f=GRM335[key].frame;local a,b,c=f:OnUpdate(.02,expected)
           assert(a==expected and b==nil and c==9 and coroutine.status(jobs[i])=='dead' and steps[i]==2)
          end
          for _,name in ipairs({'GRM.personal-index','GRM.personal-references'})do
           local row=M.trace.phases[name];assert(row.count==2 and row.total==18 and row.max==11 and row.maxFrame==2)
           assert(M.trace.targets[name] and M.trace.attachments[name].frame==0)
          end
        """)

    def test_missing_protected_late_targets_and_script_capacity_remain_bounded(self):
        l=env();l.execute(FRAME);l.execute("""
          M:Start();assert(M.trace.targets['GRM.personal-index']==false and M.trace.targets['GRM.guild-scan']==false)
          local work=function()Clock=Clock+2 end
          GRM335={PersonalIndex={frame=frame(work,true)},PersonalIntegrations={frame=frame(work)}}
          M:InstallStartupPhases();assert(GRM335.PersonalIndex.frame.OnUpdate==work)
          assert(M.trace.targets['GRM.personal-index']==false and M.trace.targets['GRM.personal-references'])
          GRM335.PersonalIndex.frame.protected=false
          MortoizeCarboniteRevisited={Nx={Map={Map1={}}}}
          for i=1,8 do MortoizeCarboniteRevisited.Nx.Map.Map1[i]={Frm=frame(work)}end
          M:InstallStartupPhases();assert(M.trace.targets['GRM.personal-index'] and #M.scriptWrappers==8)
          assert(M.trace.targets['Carbonite.map-frame.6'] and not M.trace.targets['Carbonite.map-frame.7'])
          for i=1,30 do M:InstallStartupPhases()end;assert(#M.scriptWrappers==8)
          GRM335.PersonalIndex.frame:OnUpdate();assert(M.trace.phases['GRM.personal-index'].total==2)
          assert(GRM335.PersonalUI==nil)
        """)

    def test_worker_errors_keep_identity_and_stop_preserves_foreign_hooks(self):
        l=env();l.execute(FRAME);l.execute("""
          local marker={};local calls=0;local work=function()calls=calls+1;Clock=Clock+5;error(marker,0)end
          GRM335={PersonalIndex={frame=frame(work)},PersonalIntegrations={frame=frame(work)},Personal={Refresh=work}}
          M:Start();local wrapped=GRM335.PersonalIndex.frame.OnUpdate
          for _,fn in ipairs({wrapped,GRM335.Personal.Refresh})do
           local ok,e=pcall(fn);assert(not ok and e==marker)
          end
          assert(calls==2 and M.trace.phases['GRM.personal-index'].total==5 and M.trace.phases['GRM.personal-refresh'].total==5)
          local newer=function()return 'foreign'end;GRM335.PersonalIndex.frame.OnUpdate=newer
          local oldtrace=M.trace;M:Stop();assert(GRM335.PersonalIndex.frame.OnUpdate==newer and GRM335.PersonalIntegrations.frame.OnUpdate==work)
          local ok,e=pcall(wrapped);assert(not ok and e==marker and calls==3 and oldtrace.phases['GRM.personal-index'].count==1)
        """)

if __name__=='__main__':unittest.main()
