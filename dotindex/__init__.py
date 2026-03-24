"""dotindex - Full-text search engine for local code repositories."""
from .indexer import Indexer
from .searcher import Searcher, SearchResult
__version__ = "0.1.0"
__all__ = ["Indexer", "Searcher", "SearchResult"]
