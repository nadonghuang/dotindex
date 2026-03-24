"""CLI for dotindex."""

import argparse
from .indexer import Indexer
from .searcher import Searcher


def main():
    parser = argparse.ArgumentParser(prog="dotindex", description="Full-text code search")
    parser.add_argument("path", help="Root directory to index")
    parser.add_argument("query", nargs="?", help="Search query")
    parser.add_argument("-r", "--regex", action="store_true", help="Use regex search")
    parser.add_argument("-p", "--path-search", help="Search by file path pattern")
    parser.add_argument("-l", "--limit", type=int, default=20, help="Max results")
    parser.add_argument("--ext", action="append", help="File extensions to include")
    
    args = parser.parse_args()
    
    indexer = Indexer(args.path)
    stats = indexer.index(extensions=args.ext)
    print(f"Indexed {stats['files']} files, {stats['lines']} lines, {stats['tokens']} tokens")
    
    if not args.query and not args.path_search:
        return
    
    searcher = Searcher(indexer.get_index(), indexer.get_files())
    
    if args.path_search:
        results = searcher.search_by_path(args.path_search, limit=args.limit)
    elif args.query:
        results = searcher.search(args.query, limit=args.limit, regex=args.regex)
    else:
        return
    
    for r in results:
        print(f"  {r.path}:{r.line_number}: {r.line_content.strip()}")
    
    print(f"\n  {len(results)} results")


if __name__ == "__main__":
    main()
