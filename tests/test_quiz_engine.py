import copy
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from quiz_engine import validate, make_prompt, generate, score, csv_export, QuizError

EXAMPLE=json.loads((Path(__file__).parents[1]/"examples/property_agent_skills.json").read_text())

class FakeClient:
    def __init__(self, outputs):
        self.outputs=iter(outputs); self.calls=[]
        self.chat=SimpleNamespace(completions=SimpleNamespace(create=self.create))
    def create(self,**kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=next(self.outputs),refusal=None))])

class TestQuiz(unittest.TestCase):
    def test_example(self): self.assertEqual(validate(EXAMPLE,5),EXAMPLE)
    def test_count(self):
        with self.assertRaises(QuizError): validate(EXAMPLE,4)
    def test_duplicate_option(self):
        q=copy.deepcopy(EXAMPLE); q['questions'][0]['options'][1]=q['questions'][0]['options'][0]
        with self.assertRaises(QuizError): validate(q,5)
    def test_duplicate_question(self):
        q=copy.deepcopy(EXAMPLE); q['questions'][1]['question']=q['questions'][0]['question']
        with self.assertRaises(QuizError): validate(q,5)
    def test_bad_index(self):
        for index in [4,-1,True,'1']:
            q=copy.deepcopy(EXAMPLE); q['questions'][0]['correct_index']=index
            with self.assertRaises(QuizError): validate(q,5)
    def test_blank_topic(self):
        with self.assertRaises(QuizError): make_prompt(' ','Beginner','English',5)
    def test_score(self): self.assertEqual(score(EXAMPLE,[1,3,0,2,1]),5)
    def test_wrong_answers(self): self.assertEqual(score(EXAMPLE,[0,0,1,0,0]),0)
    def test_unanswered(self):
        with self.assertRaises(QuizError): score(EXAMPLE,[1,None,0,2,1])
    def test_csv(self):
        import csv,io
        rows=list(csv.DictReader(io.StringIO(csv_export(EXAMPLE))))
        self.assertEqual(len(rows),5); self.assertEqual(rows[0]['correct_answer'],'B')
    def test_csv_injection(self):
        q=copy.deepcopy(EXAMPLE); q['questions'][0]['question']='=1+1'
        self.assertIn("'=1+1",csv_export(q))
    def test_mock_generation(self):
        c=FakeClient([json.dumps(EXAMPLE)])
        self.assertEqual(generate('Property agent skills','Intermediate','English',5,client=c),EXAMPLE)
        self.assertEqual(len(c.calls),1); self.assertEqual(c.calls[0]['response_format']['type'],'json_schema')
    def test_retry(self):
        c=FakeClient(['not json',json.dumps(EXAMPLE)])
        self.assertEqual(generate('Property agent skills','Intermediate','English',5,client=c),EXAMPLE)
        self.assertEqual(len(c.calls),2); self.assertIn('failed validation',c.calls[1]['messages'][1]['content'])
    def test_retry_limit(self):
        c=FakeClient(['{}','{}'])
        with self.assertRaises(QuizError): generate('Property agent skills','Intermediate','English',5,client=c)
        self.assertEqual(len(c.calls),2)

if __name__=='__main__': unittest.main()
