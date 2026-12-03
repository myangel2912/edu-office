import os,tempfile,unittest
from pathlib import Path
from datetime import datetime
from unittest.mock import patch
import app as m

class SchedulerTests(unittest.TestCase):
 def test_schedule_vietnam_time_and_weekly_dedup(self):
  with tempfile.TemporaryDirectory() as d, patch.object(m,'DB',Path(d)/'test.sqlite'), patch.dict(os.environ,{'EDU_REPORT_SCHEDULE':'1'}):
   m.init()
   def dt(day,hour): return datetime(2026,12,day,hour,tzinfo=m.TZ)
   self.assertFalse(m.scheduler_tick(dt(3,18)))
   self.assertFalse(m.scheduler_tick(dt(4,16)))
   self.assertTrue(m.scheduler_tick(dt(4,17)))
   self.assertFalse(m.scheduler_tick(dt(4,18)))
   self.assertTrue(m.scheduler_tick(dt(11,17)))
   with m.connect() as c: self.assertEqual(c.execute('SELECT COUNT(*) FROM reports').fetchone()[0],2)
 def test_saved_disabled_overrides_env_default(self):
  with tempfile.TemporaryDirectory() as d, patch.object(m,'DB',Path(d)/'test.sqlite'), patch.dict(os.environ,{'EDU_REPORT_SCHEDULE':'1'}):
   m.init()
   with m.connect() as c: c.execute('INSERT INTO settings VALUES(?,?)',('report_schedule','false'))
   self.assertFalse(m.scheduler_tick(datetime(2026,12,4,17,tzinfo=m.TZ)))
