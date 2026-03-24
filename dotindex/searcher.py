"""Search the inverted index built by Indexer."""

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple, Optional
import re


@dataclass
class SearchResult:
    """A single search result."""
    path: str
    line_number: int
    line_content: str
    score: float = 1.0
    
    def __repr__(self):
        return f"{self.path}:{self.line_number}: {self.line_content.strip()}"


@dataclass  
class SearchMatch:
    """Aggregated results for a single file."""
    path: str
    matches: List[SearchResult]
    
    @property
    def score(self) -> float:
        return sum(r.score for r in self.matches)


class Searcher:
    """Search through an inverted index."""
    
    def __init__(self, index: Dict[str, Set[Tuple[str, int]]], files: Dict):
        self.index = index
        self.files = files
    
    def search(self, query: str, limit: int = 50, regex: bool = False) -> List[SearchResult]:
        """Search the index for matching files and lines."""
        if regex:
            return self._regex_search(query, limit)
        
        results = []
        tokens = query.lower().split()
        
        # Score by number of matching tokens
        for token in tokens:
            matches = self.index.get(token, set())
            for path, line_num in matches:
                if path in self.files:
                    entry = self.files[path]
                    if 0 < line_num <= len(entry.lines):
                        line = entry.lines[line_num - 1]
                        score = sum(1 for t in tokens if t in line.lower())
                        results.append(SearchResult(
                            path=path,
                            line_number=line_num,
                            line_content=line,
                            score=score,
                        ))
        
        # Deduplicate and sort by score
        seen = set()
        unique = []
        for r in sorted(results, key=lambda x: (-x.score, x.path, x.line_number)):
            key = (r.path, r.line_number)
            if key not in seen:
                seen.add(key)
                unique.append(r)
        
        return unique[:limit]
    
    def _regex_search(self, pattern: str, limit: int) -> List[SearchResult]:
        """Search using regex pattern across all indexed files."""
        results = []
        try:
            compiled = re.compile(pattern, re.IGNORECASE)
        except re.error as e:
            raise ValueError(f"Invalid regex: {e}")
        
        for path, entry in self.files.items():
            for i, line in enumerate(entry.lines, 1):
                if compiled.search(line):
                    results.append(SearchResult(
                        path=path, line_number=i, line_content=line, score=1.0
                    ))
                    if len(results) >= limit:
                        return results
        
        return results
    
    def search_by_path(self, pattern: str, limit: int = 50) -> List[SearchResult]:
        """Search files by path pattern."""
        results = []
        compiled = re.compile(pattern, re.IGNORECASE)
        
        for path, entry in self.files.items():
            if compiled.search(path):
                for i, line in enumerate(entry.lines, 1):
                    results.append(SearchResult(
                        path=path, line_number=i, line_content=line, score=1.0
                    ))
                    if len(results) >= limit:
                        return results
        
        return results
    
    def grouped_results(self, results: List[SearchResult]) -> List[SearchMatch]:
        """Group results by file path."""
        groups = {}
        for r in results:
            if r.path not in groups:
                groups[r.path] = SearchMatch(path=r.path, matches=[])
            groups[r.path].matches.append(r)
        
        return sorted(groups.values(), key=lambda x: -x.score)
