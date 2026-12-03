import os,tempfile,unittest,copy
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import app as m
from docx import Document
from pptx import Presentation

class WorkflowTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name); self.patches=[patch.object(m,'DB',self.path/'test.sqlite'),patch.object(m,'FILES',self.path/'files')]; [p.start() for p in self.patches]; m.FILES.mkdir(); self.c=TestClient(m.app); self.c.__enter__(); self.demo=self.c.post('/api/demo').json()
 def tearDown(self):
  self.c.__exit__(None,None,None); [p.stop() for p in reversed(self.patches)]; self.tmp.cleanup()
 def task(self,source=True,title='Bài kiểm thử'):
  return self.c.post('/api/tasks',json={'subject':'Toán','week':2,'title':title,'book':'Tài liệu kiểm thử' if source else '', 'outcomes':'Mục tiêu kiểm thử','source_ref':'Nguồn kiểm thử','source':'Ví dụ kiểm thử','source_confirmed':source}).json()
 def fake(self,critical=False):
  p=self.demo['package']
  def agent(role,instructions,payload):
   if role=='Nghiên cứu chương trình':return {'outline':'Đề cương mẫu','verified_evidence':'Nguồn mẫu','gaps':[]}
   if role=='Giáo viên biên soạn':return {k:copy.deepcopy(v) for k,v in p.items() if k not in ['slides','questions','references']}
   if role=='Chuyên viên thiết kế':return {'slides':p['slides']}
   if role=='Chuyên viên khảo thí':return {'questions':p['questions'],'references':p['references']}
   if role.startswith('Reviewer'):return {'scores':m.CRITERIA.copy(),'issues':[{'severity':'critical','location':'Bài mẫu','reason':'Lỗi giả lập','fix':'Sửa','evidence':'Kiểm thử'}] if critical else [],'summary':'Phản hồi kiểm thử, không phải đánh giá thực tế.'}
   if role=='CEO':return {'decision':'submit','reason':'Giả lập kiểm thử'}
   raise AssertionError(role)
  return agent
 def test_demo_exports_and_exclusion(self):
  d=self.demo; self.assertEqual(d['status'],'demo'); self.assertIn('Giao_an.docx',d['files']); self.assertIn('Bai_giang.pptx',d['files']); folder=m.FILES/d['id']/'v1'; self.assertGreater(len(Document(folder/'Giao_an.docx').paragraphs),10);self.assertEqual(len(Presentation(folder/'Bai_giang.pptx').slides),4); self.assertEqual(self.c.get(f"/api/tasks/{d['id']}/files/Hoc_lieu.zip").status_code,200);self.assertEqual(self.c.post('/api/tasks/'+d['id']+'/decision',json={'decision':'approve','confirm':True}).status_code,409); self.assertEqual(self.c.post('/api/reports').json()['total'],0)
 def test_missing_source_and_api(self):
  t=self.task(False);id=t['id'];
  with patch.object(m,'model_ready',return_value=False):self.assertEqual(self.c.post(f'/api/tasks/{id}/run').status_code,409)
  with patch.object(m,'model_ready',return_value=True):self.assertEqual(self.c.post(f'/api/tasks/{id}/run').status_code,409)
  self.assertEqual(self.c.post(f'/api/tasks/{id}/decision',json={'decision':'approve','confirm':True}).status_code,409)
 def test_mock_success_human_gate(self):
  t=self.task();id=t['id'];
  with patch.object(m,'model_ready',return_value=True),patch.object(m,'call_agent',side_effect=self.fake()):self.assertEqual(self.c.post(f'/api/tasks/{id}/run').status_code,200)
  t=self.c.get(f'/api/tasks/{id}').json();self.assertEqual(t['status'],'pending_approval');self.assertEqual(len(t['reviews']),3);self.assertEqual(t['files'],[]);self.assertEqual(t['versions'],[1]);self.assertEqual(self.c.post(f'/api/tasks/{id}/decision',json={'decision':'approve'}).status_code,400)
  a=self.c.post(f'/api/tasks/{id}/decision',json={'decision':'approve','confirm':True,'note':'Kiểm thử'});self.assertEqual(a.status_code,200);self.assertEqual(a.json()['status'],'published'); self.assertEqual(self.c.get(f'/api/tasks/{id}/files/Giao_an.docx').status_code,200);self.assertEqual(self.c.post(f'/api/tasks/{id}/decision',json={'decision':'approve','confirm':True}).status_code,409)
  r=self.c.post('/api/reports').json();self.assertEqual(r['published'],1);self.assertEqual(self.c.get('/api/reports/'+r['id']+'/csv').status_code,200)
 def test_critical_veto_and_three_rounds(self):
  t=self.task();id=t['id'];
  with patch.object(m,'model_ready',return_value=True),patch.object(m,'call_agent',side_effect=self.fake(True)):self.c.post(f'/api/tasks/{id}/run')
  t=self.c.get(f'/api/tasks/{id}').json();self.assertEqual(t['status'],'revision_required');self.assertEqual(t['version'],3);self.assertEqual(t['score'],100);self.assertEqual(t['versions'],[3,2,1]);self.assertEqual(self.c.post(f'/api/tasks/{id}/decision',json={'decision':'approve','confirm':True}).status_code,409)
 def test_duplicate_and_persistence(self):
  self.task();self.assertNotIn('id',self.task());self.assertEqual(len([t for t in m.all_tasks() if not t['demo']]),1);m.init();self.assertEqual(len(m.all_tasks()),2)
 def test_api_error_not_completion(self):
  t=self.task();id=t['id'];
  with patch.object(m,'model_ready',return_value=True),patch.object(m,'call_agent',side_effect=RuntimeError('test failure')):self.c.post(f'/api/tasks/{id}/run')
  self.assertEqual(self.c.get(f'/api/tasks/{id}').json()['status'],'failed')

if __name__=='__main__':unittest.main()
