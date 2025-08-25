import os
from dotenv import load_dotenv
from pymongo import MongoClient

dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path)

mongo_url = MongoClient(os.getenv('MONGODB_URL'))
mongo_db= mongo_url[os.getenv('MONGODB_DB')]
scraped_collection = mongo_db[os.getenv('SCRAPED_MONGODB_COLLECTION')]
matched_collection = mongo_db[os.getenv('MATCHED_MONGODB_COLLECTION')]