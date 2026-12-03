# Placeholder - extended in Stages 1, 2, 3
from pydantic import BaseModel
from typing import List, Dict, Optional

class AuditRequest(BaseModel):
    url: str

class BrokenLink(BaseModel):
    url: str
    status_code: int
    found_on: str

class CrawledPage(BaseModel):
    url: str
    status_code: int
    html: str
    headers: Dict[str, str]
    internal_links: List[str]

class CrawlResult(BaseModel):
    start_url: str
    pages_crawled: int
    pages: List[CrawledPage]
    broken_links: List[BrokenLink]
    robots_txt: Optional[str] = None
    llms_txt_present: bool = False
    crawl_errors: List[str]