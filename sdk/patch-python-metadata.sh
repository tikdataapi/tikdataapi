#!/usr/bin/env bash
# openapi-python-client rewrites pyproject.toml on every run, and what it writes
# has no URLs at all. PyPI shows a package with no homepage as unattributed, and
# an agent checking whether a package is the official SDK for a domain has
# nothing to check against — which is exactly the question `sameAs` in our
# JSON-LD and the SDK docs page expect it to be able to answer.
#
# So: re-apply the metadata after every generation, idempotently.
set -euo pipefail
PY="$(cd "$(dirname "$0")" && pwd)/python/tikdataapi/pyproject.toml"
[ -f "$PY" ] || { echo "no generated pyproject at $PY" >&2; exit 1; }

grep -q '^\[tool.poetry.urls\]' "$PY" && { echo "python metadata already present"; exit 0; }

python3 - "$PY" <<'PYEOF'
import re, sys, pathlib
p = pathlib.Path(sys.argv[1])
s = p.read_text()

# Description and keywords, so a search for the product finds the package.
s = s.replace(
    'description = "A client library for accessing tikdataapi.com API"',
    'description = "Python client for the tikdataapi.com API: read-only public TikTok profiles, videos, comments, hashtags, sounds, playlists, reposts, related and trending videos, transcripts, live state, video, account, sound, live and hashtag search and follower lists."',
)
if 'license =' not in s:
    s = s.replace('readme = "README.md"', 'license = "MIT"\nreadme = "README.md"\nhomepage = "https://tikdataapi.com/docs/sdks"\nrepository = "https://github.com/tikdataapi/tikdataapi"\ndocumentation = "https://tikdataapi.com/docs"\nkeywords = ["tiktok", "tiktok-api", "api", "videos", "comments", "hashtags", "sdk", "tikdataapi", "research", "mcp", "agent", "llm"]')

urls = '''
[tool.poetry.urls]
Homepage = "https://tikdataapi.com"
Documentation = "https://tikdataapi.com/docs"
"API reference" = "https://tikdataapi.com/reference"
"Source code" = "https://github.com/tikdataapi/tikdataapi"
"Issue tracker" = "https://github.com/tikdataapi/tikdataapi/issues"
'''
s = s.replace('\n[build-system]', urls + '\n[build-system]')
p.write_text(s)
print("python package metadata applied")
PYEOF
