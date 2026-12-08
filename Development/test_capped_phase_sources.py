"""Keep the source of collapsed measured work without changing quotas or callbacks."""
import unittest
from test_phase_trace import env


class CappedPhaseSourceTests(unittest.TestCase):
    def test_nested_capped_work_keeps_each_slow_event_source_and_winning_max_source(self):
        v = env()
        v.execute('''M:Start();parent=M:Begin('RUIS.transition','parent-detail')
          transaction=M:Begin('RUIS.transaction','transaction-detail')
          for n=1,95 do local t=M:Begin('startup'..n);Clock=Clock+.25;M:Finish(t)end
          local wa=M:Begin('RUIS.apply.wa','wa-detail');Clock=Clock+12;M:Finish(wa)
          Clock=Clock+4;M:Finish(transaction);Clock=Clock+2;M:Finish(parent)
          Sources={};Details={};for _,event in pairs(M.trace.events)do
            if event.name=='other'then Sources[#Sources+1]=event.sourceName;Details[#Details+1]=event.detail end
          end''')
        s = v.globals().M.trace.phases.other
        self.assertEqual(96, v.globals().M.trace.phaseCount)
        self.assertEqual(3, s.count)
        self.assertEqual(93.5, s.total)
        self.assertEqual(41.75, s.max)
        self.assertEqual(0, s.maxStart)
        self.assertEqual(41.75, s.maxFinish)
        self.assertEqual('RUIS.transition', s.maxSourceName)
        self.assertEqual('parent-detail', s.maxDetail)
        self.assertIsNone(v.globals().M.trace.phases['startup1'].maxSourceName)
        self.assertCountEqual(['RUIS.apply.wa', 'RUIS.transaction', 'RUIS.transition'],
                              list(v.globals().Sources.values()))
        self.assertCountEqual(['wa-detail', 'transaction-detail', 'parent-detail'],
                              list(v.globals().Details.values()))

    def test_identity_survives_ring_eviction_with_same_96_phase_128_event_bounds(self):
        v = env()
        v.execute('''M:Start()
          for n=1,150 do local t=M:Begin('phase'..n);Clock=Clock+3;M:Finish(t)
            if n==1 then NormalEvent=M.trace.events[(M.trace.next-2)%128+1] end
          end
          local t=M:Begin(string.rep('source',100));Clock=Clock+20.125;M:Finish(t)
          LastSlow=M.trace.events[(M.trace.next-2)%128+1]
          for n=1,200 do M:Mark('later-event',0)end
          PhaseKeys,EventKeys,Calls,Total=0,0,0,0
          for _,phase in pairs(M.trace.phases)do PhaseKeys=PhaseKeys+1;Calls=Calls+phase.count;Total=Total+phase.total end
          for _ in pairs(M.trace.events)do EventKeys=EventKeys+1 end''')
        g = v.globals()
        self.assertEqual((96, 128, 128), (g.PhaseKeys, g.EventKeys, g.M.trace.count))
        self.assertEqual((151, 470.125), (g.Calls, g.Total))
        expected = ('source' * 100)[:64]
        self.assertIsNone(g.NormalEvent.sourceName)
        self.assertEqual(expected, g.LastSlow.sourceName)
        self.assertEqual(expected, g.M.trace.phases.other.maxSourceName)
        self.assertEqual(56, g.M.trace.phases.other.count)
        self.assertEqual(185.125, g.M.trace.phases.other.total)
        self.assertFalse(any(e.sourceName is not None for e in g.M.trace.events.values()))

    def test_clock_error_source_is_retained_and_disabled_or_stale_tokens_stay_idle(self):
        v = env()
        self.assertIsNone(v.eval('M:Begin("disabled")'))
        v.execute('M:Finish(nil)')
        self.assertIsNone(v.globals().M.trace)
        v.execute('''M:Start()
          for n=1,95 do local t=M:Begin('phase'..n);Clock=Clock+.5;M:Finish(t)end
          local good=M:Begin('winner');Clock=Clock+20;M:Finish(good)
          local bad=M:Begin('clock-source');M.samples.frames=2;Clock=Clock-1;M:Finish(bad)
          ClockEvent=M.trace.events[(M.trace.next-2)%128+1]
          SavedOther=M.trace.phases.other
          local stale=M:Begin('stale');M:Start();Clock=Clock+9;M:Finish(stale)
          FreshPhaseCount=M.trace.phaseCount;FreshEvents=M.trace.count
          local pending=M:Begin('after-stop');M:Stop();StoppedEvents=M.trace.count
          M:Finish(pending)''')
        g = v.globals()
        self.assertEqual('profile-clock-backstep', g.ClockEvent.name)
        self.assertEqual('clock-source', g.ClockEvent.sourceName)
        self.assertEqual((2, 20, 20, 1, 1),
                         (g.SavedOther.count, g.SavedOther.total, g.SavedOther.max,
                          g.SavedOther.invalidClock, g.SavedOther.crossFrame))
        self.assertEqual('winner', g.SavedOther.maxSourceName)
        self.assertEqual(0, g.FreshPhaseCount)
        self.assertEqual(1, g.FreshEvents)
        self.assertEqual(g.StoppedEvents, g.M.trace.count)
        self.assertFalse(g.M.running)
        self.assertFalse(g.MortoizeStabilityMonitorDB.enabled)


if __name__ == '__main__':
    unittest.main(verbosity=2)
