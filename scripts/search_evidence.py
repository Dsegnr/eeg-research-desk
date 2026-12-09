"""Read-only literal search of explicit local UTF-8 research directories."""
import argparse
import os
from pathlib import Path

TEXT_SUFFIXES = {'.md', '.txt', '.tsv', '.csv', '.json', '.jsonl', '.py', '.yaml', '.yml'}
SKIP = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.aws', '.ssh'}


def linked(path):
    return path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction())


def files(root):
    for folder, directories, names in os.walk(root, followlinks=False):
        parent = Path(folder)
        directories[:] = sorted(d for d in directories
                                if d not in SKIP and not d.startswith('.')
                                and not linked(parent / d))
        for name in sorted(names):
            path = parent / name
            if not name.startswith('.') and not linked(path) and path.suffix.lower() in TEXT_SUFFIXES:
                yield path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query')
    parser.add_argument('--root', action='append', required=True, type=Path)
    parser.add_argument('--names-only', action='store_true')
    parser.add_argument('--limit', type=int, default=30)
    parser.add_argument('--max-bytes', type=int, default=2_000_000)
    args = parser.parse_args(argv)
    if not args.query.strip() or args.limit < 1 or args.max_bytes < 1:
        parser.error('Provide a nonempty query and positive limits.')
    roots = []
    for root in args.root:
        if not root.is_dir():
            parser.error(f'Root is not a directory: {root}')
        roots.append(root.resolve())
    seen, count, skipped = set(), 0, 0
    query = args.query.casefold()
    for root in roots:
        for path in files(root):
            if path in seen:
                continue
            seen.add(path)
            try:
                if path.stat().st_size > args.max_bytes:
                    skipped += 1
                    continue
                if args.names_only:
                    matches = [(0, '')] if query in path.name.casefold() else []
                else:
                    text = path.read_text(encoding='utf-8-sig')
                    matches = ((i, line) for i, line in enumerate(text.splitlines(), 1)
                               if query in line.casefold())
                for number, line in matches:
                    print(str(path) if args.names_only else f'{path}:{number}: {line[:500]}')
                    count += 1
                    if count >= args.limit:
                        print(f'Limit reached ({args.limit}); additional matches may exist.')
                        return 0
            except (OSError, UnicodeError):
                skipped += 1
    print(f'Matches: {count}; skipped files: {skipped}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
