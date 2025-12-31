from elasticsearch import Elasticsearch
from typing import Optional
import logging

from config import settings

logger = logging.getLogger(__name__)

class SearchService:
    def __init__(self):
        try:
            self.es = Elasticsearch(
                [settings.ELASTICSEARCH_URL],
                basic_auth=(settings.ELASTICSEARCH_USER, settings.ELASTICSEARCH_PASSWORD)
            )
            self.index_name = "knowledge_articles"
            self.create_index()
        except Exception as e:
            logger.error(f"Elasticsearch connection failed: {e}")
            self.es = None
    
    def create_index(self):
        """Create Elasticsearch index"""
        if not self.es:
            return
        
        try:
            if not self.es.indices.exists(index=self.index_name):
                mappings = {
                    "mappings": {
                        "properties": {
                            "article_id": {"type": "keyword"},
                            "title": {
                                "type": "text",
                                "analyzer": "english",
                                "fields": {"keyword": {"type": "keyword"}}
                            },
                            "content": {"type": "text", "analyzer": "english"},
                            "summary": {"type": "text", "analyzer": "english"},
                            "keywords": {"type": "text", "analyzer": "keyword"},
                            "status": {"type": "keyword"},
                            "category_id": {"type": "keyword"},
                            "published_at": {"type": "date"}
                        }
                    }
                }
                self.es.indices.create(index=self.index_name, body=mappings)
                logger.info(f"Created Elasticsearch index: {self.index_name}")
        except Exception as e:
            logger.error(f"Failed to create index: {e}")
    
    def index_article(self, article_dict: dict):
        """Index a knowledge article"""
        if not self.es:
            return
        
        try:
            self.es.index(
                index=self.index_name,
                id=article_dict['article_id'],
                body=article_dict
            )
            logger.info(f"Indexed article: {article_dict['article_id']}")
        except Exception as e:
            logger.error(f"Failed to index article: {e}")
    
    def search_articles(
        self,
        query: str,
        category_id: Optional[str] = None,
        page: int = 1,
        size: int = 10
    ):
        """Search knowledge articles"""
        if not self.es:
            return {"total": 0, "articles": []}
        
        must_clauses = [
            {
                "multi_match": {
                    "query": query,
                    "fields": ["title^3", "content", "summary^2", "keywords^2"],
                    "fuzziness": "AUTO"
                }
            },
            {"term": {"status": "published"}}
        ]
        
        if category_id:
            must_clauses.append({"term": {"category_id": category_id}})
        
        search_body = {
            "query": {"bool": {"must": must_clauses}},
            "highlight": {
                "fields": {
                    "title": {},
                    "content": {"fragment_size": 150, "number_of_fragments": 3}
                }
            },
            "from": (page - 1) * size,
            "size": size
        }
        
        try:
            response = self.es.search(index=self.index_name, body=search_body)
            return {
                "total": response['hits']['total']['value'],
                "articles": [
                    {
                        **hit['_source'],
                        "score": hit['_score'],
                        "highlights": hit.get('highlight', {})
                    }
                    for hit in response['hits']['hits']
                ]
            }
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return {"total": 0, "articles": []}
