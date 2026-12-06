# SDKs

Both packages are generated from `../openapi.yaml`; nothing in them is written by hand except the small
wrapper in `typescript/src/index.ts` and the READMEs. Run `./generate.sh` after an API change.

| Package | Registry | Path |
|---|---|---|
| `tikdataapi` | npm | `typescript/` |
| `tikdataapi` | PyPI | `python/tikdataapi/` |

Publishing needs an npm and a PyPI account (`tikdataapi` on both):
`cd typescript && npm publish --access public`, and `cd python/tikdataapi && uv build && uv publish`.
Nothing is published yet. On 2026-12-02 the name `tikdataapi` was free on npm and on PyPI, and so were the
look-alike names the two registries refuse as too similar (`tiktok-data-api`, `tikdata-api`, `tiktok-dataapi`).
