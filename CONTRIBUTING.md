# Contributing

Vein isn't taking pull requests. You're welcome to read the code, fork it and build your own version under the [MIT license](LICENSE).

Found a bug? [Open an issue](https://github.com/goamaan/Vein/issues/new/choose) with the steps to reproduce it. If a file was lost or ended up in the wrong place, say so in the title.

## Working on your fork

```sh
make check   # tests, type check and lint
make run     # build dist/Vein.app and open it
```

Tests sit next to the code they cover, in `*_tests.blood`. Those that touch the disk use temporary folders, so they never go near your own files.

## CI package cache

PRs restore Blood package sources and verification records for the exact lockfile and setup action. Every run still verifies dependencies and checks the lockfile. A miss fetches normally. Release checks always start cold.

The **Seed Blood packages** workflow refreshes the cache on main when the lockfile, setup action or seed workflow changes. Run it manually on main to refill an evicted cache.
