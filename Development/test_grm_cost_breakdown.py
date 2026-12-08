"""Opt-in inclusive GRM cost phases preserve calls and keep arguments private."""
import unittest
from test_phase_trace import env
from lupa.lua51 import LuaError


class GRMCostBreakdownTests(unittest.TestCase):
    def lua(self, runtime, script):
        try:
            return runtime.execute(script)
        except LuaError as error:
            if 'assertion failed!' in str(error):
                self.fail(str(error))
            raise

    def test_nested_costs_keep_arguments_nil_tuples_order_and_no_private_details(self):
        l=env();self.lua(l,'''
          local payload={};local secret='private note or event';local calls={}
          local function args(...)assert(select('#',...)==4);local a,b,c,d=...;assert(a==payload and b==nil and c==secret and d==nil)end
          GRM335={Util={},Permissions={},Store={},Roster={}}
          GRM335.Util.Adler32=function(...)args(...);calls[#calls+1]='hash';Clock=Clock+2;return payload,nil,19,nil end
          GRM335.Emit=function(...)args(...);calls[#calls+1]='emit';Clock=Clock+3;return payload,nil,23,nil end
          GRM335.Permissions.Refresh=function(...)args(...);calls[#calls+1]='permissions';GRM335.Emit(...);Clock=Clock+4;return payload,nil,29,nil end
          GRM335.Store.EndBatch=function(...)args(...);calls[#calls+1]='batch';GRM335.Emit(...);Clock=Clock+5;return payload,nil,31,nil end
          local function returns(expected,...)assert(select('#',...)==4);local a,b,c,d=...;assert(a==payload and b==nil and c==expected and d==nil)end
          GRM335.Roster.Scan=function(...)
            args(...);returns(19,GRM335.Util.Adler32(...));returns(29,GRM335.Permissions.Refresh(...))
            returns(31,GRM335.Store.EndBatch(...));returns(23,GRM335.Emit(...));Clock=Clock+11
            return payload,nil,37,nil
          end
          M:Start();local count=#M.wrappers
          for n=1,20 do M:InstallStartupPhases()end;assert(#M.wrappers==count)
          returns(37,GRM335.Roster.Scan(payload,nil,secret,nil))
          assert(table.concat(calls,',')=='hash,permissions,emit,batch,emit,emit')
          local expected={['GRM.guild-scan']={1,31},['GRM.hash']={1,2},['GRM.permissions']={1,7},['GRM.store-batch']={1,8},['GRM.emit']={3,9}}
          for name,values in pairs(expected)do
            local p=M.trace.phases[name];assert(p and p.count==values[1] and p.total==values[2])
            assert(p.max==(name=='GRM.emit' and 3 or values[2]) and p.maxDetail==nil)
            assert(M.trace.targets[name] and M.trace.attachments[name].frame==0)
          end
          for _,event in pairs(M.trace.events)do assert(event.detail==nil)end
          M:Stop();assert(MortoizeStabilityMonitorDB.lastRun.phases['GRM.guild-scan'].total==31)
        ''')

    def test_errors_stale_generations_and_foreign_hooks_preserve_identity(self):
        for module,method,name in [('Util','Adler32','GRM.hash'),('Permissions','Refresh','GRM.permissions'),('Store','EndBatch','GRM.store-batch'),(None,'Emit','GRM.emit')]:
            with self.subTest(target=name):
                l=env();l.globals().Module=module;l.globals().Method=method;l.globals().Phase=name
                self.lua(l,'''
                  local marker={};local calls=0;local payload={}
                  local original=function(...)assert(select('#',...)==3);local a,b,c=...;assert(a==payload and b==nil and c==nil);calls=calls+1;Clock=Clock+4;error(marker,0)end
                  GRM335={Util={},Permissions={},Store={}}
                  local target=Module and GRM335[Module] or GRM335;target[Method]=original
                  M:Start();local wrapped=target[Method];assert(wrapped~=original)
                  local ok,e=pcall(wrapped,payload,nil,nil);assert(not ok and e==marker and calls==1)
                  local oldtrace=M.trace;assert(oldtrace.phases[Phase] and oldtrace.phases[Phase].count==1 and oldtrace.phases[Phase].total==4)
                  local foreign=function()return 'foreign'end;target[Method]=foreign;M:Stop();assert(target[Method]==foreign)
                  ok,e=pcall(wrapped,payload,nil,nil);assert(not ok and e==marker and calls==2 and oldtrace.phases[Phase].count==1)
                  M:Start();assert(target[Method]~=foreign);local newtrace=M.trace
                  ok,e=pcall(wrapped,payload,nil,nil);assert(not ok and e==marker and calls==3 and newtrace.phases[Phase]==nil)
                  assert(target[Method]()=='foreign');M:Stop();assert(target[Method]==foreign)
                ''')

    def test_absent_late_and_default_idle_targets_restore_without_extra_calls(self):
        l=env();self.lua(l,'''
          local calls=0;local function work(a)calls=calls+1;Clock=Clock+1;return a end
          GRM335={Util={Adler32=work},Permissions={},Store={},Emit=work}
          M:InstallStartupPhases();assert(GRM335.Util.Adler32==work and GRM335.Emit==work and calls==0)
          M:Start();assert(M.trace.targets['GRM.hash'] and M.trace.targets['GRM.emit'])
          assert(M.trace.targets['GRM.permissions']==false and M.trace.targets['GRM.store-batch']==false)
          GRM335.Permissions.Refresh=work;GRM335.Store.EndBatch=work
          M.samples.frames=3;M:InstallStartupPhases()
          assert(M.trace.attachments['GRM.permissions'].frame==3 and M.trace.attachments['GRM.store-batch'].frame==3)
          assert(GRM335.Util.Adler32(41)==41 and GRM335.Permissions.Refresh(42)==42)
          assert(GRM335.Store.EndBatch(43)==43 and GRM335.Emit(44)==44 and calls==4)
          local trace=M.trace;M:Stop()
          assert(GRM335.Util.Adler32==work and GRM335.Permissions.Refresh==work and GRM335.Store.EndBatch==work and GRM335.Emit==work)
          GRM335.Util.Adler32(45);assert(calls==5 and trace.phases['GRM.hash'].count==1)
        ''')
        l=env();self.lua(l,'''M:Start();for _,name in ipairs({'GRM.hash','GRM.permissions','GRM.store-batch','GRM.emit'})do assert(M.trace.targets[name]==false)end;M:Stop()''')


if __name__=='__main__':unittest.main()
