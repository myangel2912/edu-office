import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import app as m
class AutomationTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.p=[patch.object(m,'DB',Path(self.tmp.name)/'test.sqlite'),patch.dict(os.environ,{'OPENAI_API_KEY':'test-key','EDU_AUTO_DISPATCH':'1'})]
  for x in self.p:x.start()
  m.init()
 def tearDown(self):
  for x in reversed(self.p):x.stop()
  self.tmp.cleanup()
 def task(self,confirmed=True,title='Bài thử'):
  return m.create_task(m.TaskIn(subject='Toán',week=1,title=title,book='Tài liệu kiểm thử',outcomes='Tính đạo hàm',source_ref='Nguồn thử nghiệm',source='f(x)=x²',source_confirmed=confirmed))
 def test_dispatch_requires_verified_api_and_source(self):
  a=self.task(False);b=self.task(True,'Bài thử 2')
  self.assertIsNone(m.auto_dispatch_tick())
  m.put_setting('api_check',{'status':'passed'})
  self.assertEqual(m.auto_dispatch_tick(),b['id'])
  self.assertEqual(m.load(a['id'])['status'],'assigned')
  self.assertIsNone(m.auto_dispatch_tick())
  m.transition(m.load(b['id']),'failed','test','error')
  self.assertIsNone(m.auto_dispatch_tick())
 def test_smoke_real_adapter_mocked(self):
  with patch.object(m,'call_agent',side_effect=[{'answer':6},{'valid':True},{'decision':'submit'}]) as api:
   m.run_smoke_test()
   self.assertEqual(api.call_count,3)
   self.assertEqual(m.settings()['smoke_test']['status'],'passed')
   self.assertEqual(m.settings()['api_check']['status'],'passed')
   self.assertEqual(m.all_tasks(),[])
 def test_smoke_failure(self):
  with patch.object(m,'call_agent',side_effect=RuntimeError('API AI HTTP 429')):
   m.run_smoke_test()
   self.assertEqual(m.settings()['smoke_test']['status'],'failed')
   self.assertEqual(m.settings()['api_check']['status'],'failed')
