import unittest
from mongo_analytics.generator import generate_documents

class GeneratorTests(unittest.TestCase):
    def test_deterministic_nested_documents(self):
        first=generate_documents(12,2,42)
        second=generate_documents(12,2,42)
        self.assertEqual(first,second)
        companies,engagements=first
        self.assertEqual((len(companies),len(engagements)),(12,24))
        self.assertTrue(all(company["contacts"] for company in companies))
        self.assertEqual(len({row["_id"] for row in engagements}),24)
    def test_rejects_invalid_counts(self):
        with self.assertRaises(ValueError): generate_documents(0,1)

if __name__ == "__main__": unittest.main()
