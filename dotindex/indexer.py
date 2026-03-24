"""Build inverted index from local code files."""

import os
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class FileEntry:
    """Indexed file metadata."""
    path: str
    lines: List[str]
    size: int
    language: str = "text"


class Indexer:
    """Build a full-text index of code files in a directory."""
    
    # Common patterns to detect languages
    LANG_MAP = {
        '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
        '.go': 'go', '.rs': 'rust', '.rb': 'ruby', '.java': 'java',
        '.cpp': 'cpp', '.c': 'c', '.h': 'c', '.hpp': 'cpp',
        '.md': 'markdown', '.json': 'json', '.yaml': 'yaml', '.yml': 'yaml',
        '.toml': 'toml', '.xml': 'xml', '.html': 'html', '.css': 'css',
        '.sh': 'shell', '.sql': 'sql', '.swift': 'swift', '.kt': 'kotlin',
    }
    
    IGNORE_DIRS = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', 
                   'build', 'dist', '.idea', '.vscode', '.tox'}
    
    def __init__(self, root: str, max_file_size: int = 1024 * 1024):
        self.root = Path(root)
        self.max_file_size = max_file_size
        self._files: Dict[str, FileEntry] = {}
        self._inverted: Dict[str, Set[Tuple[str, int]]] = defaultdict(set)
        self._tokenize_cache: Dict[str, List[str]] = {}
    
    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Split text into searchable tokens."""
        # Split on non-alphanumeric characters, lowercase
        return [t.lower() for t in re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*', text)]
    
    def index(self, extensions: List[str] = None, exclude_dirs: List[str] = None) -> Dict[str, int]:
        """Index all files in the root directory."""
        exclude = self.IGNORE_DIRS | set(exclude_dirs or [])
        stats = {"files": 0, "lines": 0, "tokens": 0}
        
        for filepath in self.root.rglob('*'):
            if not filepath.is_file():
                continue
            if any(part in exclude for part in filepath.parts):
                continue
            if extensions and filepath.suffix not in extensions:
                continue
            if filepath.stat().st_size > self.max_file_size:
                continue
            
            try:
                content = filepath.read_text(encoding='utf-8', errors='ignore')
                lines = content.splitlines()
                
                entry = FileEntry(
                    path=str(filepath.relative_to(self.root)),
                    lines=lines,
                    size=len(content),
                    language=self.LANG_MAP.get(filepath.suffix, 'text'),
                )
                self._files[entry.path] = entry
                
                # Build inverted index
                for line_num, line in enumerate(lines, 1):
                    tokens = self._tokenize(line)
                    for token in set(tokens):
                        self._inverted[token].add((entry.path, line_num))
                    stats["tokens"] += len(tokens)
                
                stats["files"] += 1
                stats["lines"] += len(lines)
            except (PermissionError, OSError):
                continue
        
        return stats
    
    def get_index(self) -> Dict[str, Set[Tuple[str, int]]]:
        """Return the inverted index."""
        return dict(self._inverted)
    
    def get_files(self) -> Dict[str, FileEntry]:
        """Return all indexed file entries."""
        return dict(self._files)
