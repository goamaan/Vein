.PHONY: verify ci-language host-check budgets rules app check run smoke release e2e replay driver

# macOS ties permissions such as Full Disk Access to the signature. "-" changes with every build, so
# they have to be granted again. To keep them: make app SIGN="Apple Development"
SIGN ?= -
RELEASE_FLAGS := --release --opt 2 --lto full

# Sign a copy so codesign never mutates Blood's cached link output.
app:
	mkdir -p dist/Vein.app/Contents/MacOS dist/Vein.app/Contents/Resources
	cp assets/Vein.icns dist/Vein.app/Contents/Resources/
	plutil -lint Info.plist
	cp Info.plist dist/Vein.app/Contents/
	blood build $(RELEASE_FLAGS) -o dist/Vein-bin
	install -m 755 dist/Vein-bin dist/Vein.app/Contents/MacOS/Vein
	codesign --force --pagesize 16384 --digest-algorithm=sha256 --sign "$(SIGN)" dist/Vein.app
	codesign --verify --strict dist/Vein.app
	bash scripts/check-signed-app.sh dist/Vein.app

check: ci-language e2e budgets host-check

# CI adds the rules prerequisite to each compiler target in scripts/ci.mk.
.PHONY: language
ci-language: rules language

language:
	blood lint src/*.blood
	blood check
	blood test

# Keep the edit and run loop fast. CI, make app and release use full LTO.
run: RELEASE_FLAGS := --release
run: app
	open dist/Vein.app

.PHONY: ci-language ci-source ci-package budget-driver
# Language checks use the root store. Each native driver builds in its own tree.
ci-source: ci-language host-check e2e

# Run smoke only after both budget passes, even with -j2.
ci-package: budgets
ci-package smoke: app
	bash scripts/smoke.sh dist/Vein.app

release:
	bash scripts/release.sh

driver:
	bash scripts/build-check.sh replay

e2e: driver
	dist/replay/run tests/*.vein

OUT ?= dist/captures
replay: driver
	mkdir -p "$(OUT)"
	VEIN_OUTPUT="$(OUT)" dist/replay/run "$(SCRIPT)"

rules:
	bash scripts/check-tree.sh

# Only the builds overlap. The harness uses its own store in dist/budgets.
budget-driver:
	bash scripts/build-check.sh budgets $(RELEASE_FLAGS)

budgets: app budget-driver
	dist/budgets/run
	@echo "Repeat with a fresh process and filesystem fixture"
	dist/budgets/run

host-check:
	bash scripts/build-check.sh host $(RELEASE_FLAGS)
	dist/host/run

.PHONY: release-plan release-prepare release-stage release-publish release-dry-run
release-plan release-prepare release-stage release-publish release-dry-run:
	python3 scripts/ship.py $(@:release-%=%)

# Local worktrees share a queue. CI and clean release archives run directly.
# Keep all goals in one make process so the signed app is built exactly once.
verify:
	@echo "Queueing full checks across local Vein worktrees"
	@common=$$(git rev-parse --git-common-dir) && \
		exec /usr/bin/lockf -k "$$common/vein-verify.lock" $(MAKE) -j1 check smoke app

# A trusted local action only. Never run this target in GitHub Actions.
.PHONY: verify-pr
verify-pr:
	@common=$$(git rev-parse --git-common-dir) && \
		exec /usr/bin/lockf -k "$$common/vein-verify.lock" /usr/bin/python3 -I scripts/verify_pr.py "$$PR"
