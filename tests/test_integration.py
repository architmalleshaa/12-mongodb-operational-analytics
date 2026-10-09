import os,unittest
from pymongo.errors import ServerSelectionTimeoutError
from mongo_analytics.generator import generate_documents
from mongo_analytics.database import connect,reset_database,upsert_documents,create_indexes,benchmark_company_lookup

class MongoIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try: cls.client=connect(os.environ.get("MONGO_URI","mongodb://127.0.0.1:27017"))
        except ServerSelectionTimeoutError as exc: raise unittest.SkipTest(str(exc))
    @classmethod
    def tearDownClass(cls): cls.client.close()
    def test_schema_indexes_and_idempotent_upsert(self):
        db=reset_database(self.client)
        companies,engagements=generate_documents(500,2)
        upsert_documents(db.companies,companies);upsert_documents(db.engagements,engagements)
        before=benchmark_company_lookup(db,3)
        create_indexes(db);after=benchmark_company_lookup(db,3)
        upsert_documents(db.companies,companies)
        self.assertEqual(db.companies.count_documents({}),500)
        self.assertLess(after["total_docs_examined"],before["total_docs_examined"])
        self.assertIn("industry_state_employees",db.companies.index_information())

if __name__ == "__main__": unittest.main()
