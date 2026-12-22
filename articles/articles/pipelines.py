# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
import hashlib
import pymongo
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem

class ArticlesPipeline:
    def process_item(self, item):
        return item

class MongoPipeline:

    COLLECTION_NAME = "articles"

    def __init__(self, mongo_uri, mongo_db):
        self.mongo_uri = mongo_uri
        self.mongo_db = mongo_db
        print("Initializing MongoPipeline with URI:", mongo_uri, "and DB:", mongo_db)


    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            mongo_uri = crawler.settings.get("MONGO_URI"),
            mongo_db = crawler.settings.get("MONGO_DATABASE")
        )

    def open_spider(self, spider):
        self.client = pymongo.MongoClient(self.mongo_uri)
        self.db = self.client[self.mongo_db]

    def close_spider(self, spider):
        self.client.close()

    def process_item(self, item, spider):
        item_id = self.compute_item_id(item)
        item_dict = ItemAdapter(item).asdict()

        self.logger.info(f"Processing item with ID: {item_id}")

        self.db[self.COLLECTION_NAME].update_one(
            filter={"_id": item_id},
            update={"$set": item_dict},
            upsert=True
        )

        return item

    # def process_item(self, item, spider):
    #     item_id = self.compute_item_id(item)
    #     if self.db[self.COLLECTION_NAME].find_one({"_id": item_id}):
    #         raise DropItem(f'Duplicate item found: {item}')
    #     else:
    #         item['_id'] = item_id
    #         self.db[self.COLLECTION_NAME].insert_one(ItemAdapter(item).asdict())
    #         return item

    def compute_item_id(self, item):
        try:
            hash_text = item["title"] + item["url"] + item["date"] + item["author"]
        except KeyError as e:
            raise ValueError(f"Missing required field for item ID hashing: {e}. Item: {dict(item)}")
        return hashlib.sha256(hash_text.encode('utf-8')).hexdigest()
