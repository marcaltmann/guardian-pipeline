"""Mint NOID-style ids: shoulder + random blade + NCDA check character.

Usage: uv run test-jsonld/mint.py SHOULDER [COUNT]
       uv run test-jsonld/mint.py --check ID [ID ...]
"""

import secrets
import sys

ALPHABET = '0123456789bcdfghjkmnpqrstvwxz'
BLADE_LENGTH = 7


def ncda(s: str) -> str:
    """NCDA check character over s (position-weighted sum mod 29)."""
    total = sum(i * ALPHABET.index(c) for i, c in enumerate(s, start=1) if c in ALPHABET)
    return ALPHABET[total % len(ALPHABET)]


def mint(shoulder: str) -> str:
    local = shoulder + ''.join(secrets.choice(ALPHABET) for _ in range(BLADE_LENGTH))
    return local + ncda(local)


def is_valid(id_: str) -> bool:
    return len(id_) > 1 and ncda(id_[:-1]) == id_[-1]


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == '--check':
        for id_ in args[1:]:
            print(id_, 'ok' if is_valid(id_) else 'INVALID')
        return
    if not args:
        sys.exit(__doc__)
    count = int(args[1]) if len(args) > 1 else 1
    for _ in range(count):
        print(mint(args[0]))


if __name__ == '__main__':
    main()
