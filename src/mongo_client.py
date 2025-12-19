from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

CLIENT = os.getenv("MONGO_URI")
DB = os.getenv("MONGODB_DB")
MONGODB_COLLECTION = os.getenv("MONGODB_COLLECTION")

_client = None

def get_mongo_client():
    global _client
    if _client is None:
        _client = MongoClient(CLIENT)
    return _client


def get_skylogix_collection():
    client = get_mongo_client()
    db = client[DB]
    return db[MONGODB_COLLECTION]