import unittest
from skillmatch.engine import analyze, extract_skills, tfidf_similarity

class EngineTests(unittest.TestCase):
    def test_boundaries(self):
        skills=extract_skills('JavaScript, C++, C#, React.js, Node.js, PostgreSQL')
        self.assertNotIn('Java',skills)
        self.assertTrue({'JavaScript','C++','C#','React','Node.js','PostgreSQL'} <= skills.keys())
    def test_aliases_and_whitespace(self):
        self.assertIn('Machine Learning',extract_skills('MACHINE\nLEARNING'))
        self.assertIn('scikit-learn',extract_skills('sklearn'))
    def test_identical(self):
        self.assertAlmostEqual(tfidf_similarity('Python Docker','Python Docker'),1)
        self.assertEqual(analyze('Python Docker','Python Docker')['score'],100)
    def test_disjoint(self):
        self.assertEqual(tfidf_similarity('Python Flask','React Docker'),0)
        self.assertEqual(analyze('Python Flask','React Docker')['score'],0)
    def test_gap(self):
        result=analyze('Python SQL','Python SQL Docker Kubernetes')
        self.assertEqual(result['coverage'],50)
        self.assertEqual(result['missing'],['Docker','Kubernetes'])
        self.assertEqual(result['matched'],['Python','SQL'])
        self.assertTrue(0<=result['score']<=100)
    def test_unknown_job(self):
        result=analyze('Writing and gardening','Writing and editing')
        self.assertIsNone(result['coverage'])
        self.assertEqual(result['score'],result['similarity'])
    def test_empty_tokens(self):
        self.assertEqual(tfidf_similarity('the and','is or'),0)
