"""Original-client CPU counters: manual opt-in, attribution and bounded reads."""
import unittest
from test_phase_trace import env


class CPUFrameTests(unittest.TestCase):
    def test_cpu_sampling_requires_manual_opt_in(self):
        for setting in ("nil", "'0'", "'invalid'"):
            with self.subTest(setting=setting):
                lua = env()
                lua.execute("function GetCVar()return " + setting + " end")
                lua.execute('''
                  local writes,resets,reads=0,0,0
                  function SetCVar()writes=writes+1 end
                  function ResetCPUUsage()resets=resets+1 end
                  function UpdateAddOnCPUUsage()reads=reads+1 end
                  function GetAddOnCPUUsage()reads=reads+1 end
                  assert(not M.running and F.OnUpdate==nil)
                  M:Start();for n=1,10 do Clock=n;F.OnUpdate(F,.001)end
                  local c=M.trace.cpu
                  assert(not c.enabled and c.reason=='script-profiler-off' and #c.snapshots==0)
                  assert(writes==0 and resets==0 and reads==0)
                  M:Stop();assert(not MortoizeStabilityMonitorDB.enabled)
                ''')

    def test_name_keyed_deltas_and_read_overhead_survive_late_loads(self):
        lua = env()
        lua.execute('''
          function GetCVar()return '1'end
          function SetCVar()error('must not change CVar')end
          function ResetCPUUsage()error('must not reset counters')end
          local names={'Alpha','Beta','Late'};local counts={Alpha=12,Beta=1,Late=4}
          local late=false;local updates=0
          function GetNumAddOns()return 3 end
          function GetAddOnInfo(i)return names[i],'ignored title'end
          function IsAddOnLoaded(i)return i<3 or late end
          function UpdateAddOnCPUUsage()updates=updates+1;Clock=Clock+2;Now=Now+.002 end
          function GetAddOnCPUUsage(i)Clock=Clock+.25;Now=Now+.00025;return counts[names[i]]end
          M:Start();Clock=100;Now=100.1;F.OnUpdate(F,.1)
          local first=M.trace.cpu.snapshots[1]
          assert(first.frame==1 and first.profileBefore==100 and first.profileAfter==102.5)
          assert(first.heartbeatProfile==100 and first.readOverheadMS==2.5 and not first.clockReset)
          assert(math.abs(first.atAfter-first.at-.0025)<.000001)
          assert(first.counters.Alpha==12 and first.counters.Beta==1 and first.counters.Late==nil)
          assert(first.status=='ok' and first.loaded==2 and first.omitted==0 and first.scanned==3 and not first.truncated)
          late=true;names[1]='Beta';names[2]='Alpha';counts.Alpha=5388;counts.Beta=2
          Clock=5478.5;Now=105.4785;F.OnUpdate(F,5.376)
          local second=M.trace.cpu.snapshots[2]
          assert(second.frame==2 and second.counters.Alpha-first.counters.Alpha==5376)
          assert(second.counters.Beta-first.counters.Beta==1 and second.counters.Late==4)
          assert(second.loaded==3 and second.readOverheadMS==2.75 and updates==2)
          assert(M.trace.firstGaps[2].profileDeltaMs==5378.5)
          M:Stop();local saved=MortoizeStabilityMonitorDB.lastRun.cpu
          assert(saved.snapshots[1]==first and saved.snapshots[2]==second and #saved.snapshots==2)
          assert(first.counters.Alpha==12 and second.counters.Alpha==5388)
          M:Start();assert(#M.trace.cpu.snapshots==0 and #saved.snapshots==2)
          M:Stop()
        ''')

    def test_frame_and_addon_caps_preserve_missing_values(self):
        for total in (0, 1, 255, 256, 257):
            with self.subTest(total=total):
                lua = env()
                lua.globals().Total = total
                lua.execute('''
                  function GetCVar()return '1'end
                  local updates,queries,loads,maxIndex=0,0,0,0
                  function UpdateAddOnCPUUsage()updates=updates+1 end
                  function GetNumAddOns()return Total end
                  function GetAddOnInfo(i)return 'Addon'..i end
                  function IsAddOnLoaded(i)loads=loads+1;maxIndex=math.max(maxIndex,i);return i%2==1 end
                  function GetAddOnCPUUsage(i)
                    queries=queries+1
                    if i==1 then return nil elseif i==3 then return -1
                    elseif i==5 then return 0/0 elseif i==7 then return math.huge
                    elseif i==9 then return 'invalid' elseif i==11 then return 0 end
                    return i
                  end
                  M:Start();for n=1,8 do Clock=n;F.OnUpdate(F,.001)end
                  local c=M.trace.cpu;local scan=math.min(Total,256)
                  local expectedLoaded=math.floor((scan+1)/2)
                  assert(#c.snapshots==8 and c.snapshotCapReached and updates==8)
                  assert(loads==8*scan and queries==8*expectedLoaded and maxIndex==scan)
                  F.OnUpdate(F,.001);assert(updates==8 and loads==8*scan and #c.snapshots==8)
                  local row=c.snapshots[1]
                  assert(row.scanned==scan and row.totalAddOns==Total and row.truncated==(Total>256))
                  assert(row.loaded==expectedLoaded and row.omitted==math.min(expectedLoaded,5))
                  assert(row.counters.Addon1==nil and row.counters.Addon3==nil and row.counters.Addon5==nil)
                  assert(row.counters.Addon7==nil and row.counters.Addon9==nil and row.counters.Addon2==nil)
                  if Total>=11 then assert(row.counters.Addon11==0)end
                  if Total>=255 then assert(row.counters.Addon255==255)end
                  assert(row.counters.Addon257==nil)
                ''')

    def test_unavailable_apis_failed_updates_and_clock_resets_are_explicit(self):
        setup = '''
          function GetCVar()return '1'end
          function GetNumAddOns()return 1 end
          function GetAddOnInfo()return 'Only'end
          function IsAddOnLoaded()return true end
          function GetAddOnCPUUsage()return 7 end
          function UpdateAddOnCPUUsage()end
        '''
        for name in ('GetNumAddOns', 'GetAddOnInfo', 'IsAddOnLoaded',
                     'GetAddOnCPUUsage', 'UpdateAddOnCPUUsage'):
            with self.subTest(missing=name):
                lua = env(); lua.execute(setup + name + '=nil')
                lua.execute('''M:Start();F.OnUpdate(F,.01)
                  assert(not M.trace.cpu.enabled and M.trace.cpu.reason=='native-api-unavailable')
                  assert(#M.trace.cpu.snapshots==0)''')
        lua = env(); lua.execute(setup)
        lua.execute('''
          function UpdateAddOnCPUUsage()error('native unavailable')end
          M:Start();F.OnUpdate(F,.01);local c=M.trace.cpu
          assert(not c.enabled and c.reason=='counter-update-failed' and #c.snapshots==1)
          assert(c.snapshots[1].status=='counter-update-failed' and next(c.snapshots[1].counters)==nil)
          F.OnUpdate(F,.01);assert(#c.snapshots==1)
        ''')
        for value in ('nil', '-1', '1.5', '0/0', 'math.huge'):
            with self.subTest(count=value):
                lua = env(); lua.execute(setup + 'function GetNumAddOns()return ' + value + ' end')
                lua.execute('''M:Start();F.OnUpdate(F,.01);local r=M.trace.cpu.snapshots[1]
                  assert(r.status=='addon-count-unavailable' and r.scanned==nil and next(r.counters)==nil)''')
        lua = env(); lua.execute(setup)
        lua.execute('''
          M:Start();function UpdateAddOnCPUUsage()Clock=0 end
          Clock=100;F.OnUpdate(F,.1);local r=M.trace.cpu.snapshots[1]
          assert(r.clockReset and r.profileBefore==100 and r.profileAfter==0 and r.readOverheadMS==nil)
          assert(r.counters.Only==7)
          function GetCVar()return '0'end;F.OnUpdate(F,.01)
          local c=M.trace.cpu
          assert(not c.enabled and c.reason=='script-profiler-disabled' and #c.snapshots==2)
          assert(c.snapshots[2].status=='script-profiler-disabled' and next(c.snapshots[2].counters)==nil)
        ''')


if __name__ == '__main__':
    unittest.main()
