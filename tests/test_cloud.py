import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,Mock
from fastapi.testclient import TestClient
import app as m

class CloudTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); root=Path(self.tmp.name); files=root/'files';files.mkdir()
  self.env={'EDU_CLOUD':'1','EDU_ADMIN_USER':'chairman','EDU_ADMIN_PASSWORD':'temporary-test-password-123','EDU_PUBLIC_ORIGIN':'https://edu.example.test','OPENAI_API_KEY':'test-not-a-real-key','EDU_MODEL':'gpt-5-mini','EDU_REVIEW_MODEL':'gpt-5-mini'}
  self.patches=[patch.dict(os.environ,self.env),patch.object(m,'DB',root/'test.sqlite'),patch.object(m,'FILES',files)]
  for p in self.patches:p.start()
  self.c=TestClient(m.app);self.c.__enter__();self.auth=('chairman',self.env['EDU_ADMIN_PASSWORD'])
 def tearDown(self):
  self.c.__exit__(None,None,None)
  for p in reversed(self.patches):p.stop()
  self.tmp.cleanup()
 def test_anonymous_blocked(self):
  for path in ['/','/api/state','/api/reports','/static/index.html']:
   self.assertEqual(self.c.get(path).status_code,401)
  self.assertEqual(self.c.get('/healthz').status_code,200)
 def test_wrong_password(self):
  self.assertEqual(self.c.get('/api/state',auth=('chairman','wrong')).status_code,401)
 def test_auth_and_no_secret_leak(self):
  r=self.c.get('/api/state',auth=self.auth);self.assertEqual(r.status_code,200);self.assertNotIn(self.env['OPENAI_API_KEY'],r.text);self.assertNotIn(self.env['EDU_ADMIN_PASSWORD'],r.text);self.assertEqual(r.headers['cache-control'],'no-store')
 def test_cross_origin_blocked(self):
  self.assertEqual(self.c.post('/api/reports',auth=self.auth,json={},headers={'Origin':'https://other.example'}).status_code,403)
  self.assertEqual(self.c.post('/api/reports',auth=self.auth,data={'x':'1'}).status_code,403)
  self.assertEqual(self.c.post('/api/reports',auth=self.auth,json={},headers={'Origin':'https://edu.example.test'}).status_code,200)
 def test_api_connect_mock(self):
  mock=Mock(status_code=200);mock.json.return_value={'choices':[{'finish_reason':'stop','message':{'content':'{"ok":true}'}}]}
  with patch.object(m.requests,'post',return_value=mock) as p:
   r=self.c.post('/api/connection-test',auth=self.auth,json={});self.assertEqual(r.status_code,200);self.assertTrue(r.json()['ok']);self.assertEqual(p.call_args.kwargs['json']['model'],'gpt-5-mini');self.assertFalse(p.call_args.kwargs['json']['store']);self.assertEqual(p.call_args.kwargs['headers']['Authorization'],'Bearer test-not-a-real-key')
 def test_api_error_redacted(self):
  mock=Mock(status_code=401,text='sensitive provider response')
  with patch.object(m.requests,'post',return_value=mock):
   r=self.c.post('/api/connection-test',auth=self.auth,json={});self.assertEqual(r.status_code,502);self.assertNotIn('sensitive provider response',r.text)
