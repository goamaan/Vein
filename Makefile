.PHONY: budgets rules app check run smoke release e2e replay driver

# macOS ties permissions such as Full Disk Access to the signature. "-" changes with every build, so
# they have to be granted again. To keep them: make app SIGN="Apple Development"
SIGN ?= -

app:
	mkdir -p dist/Vein.app/Contents/MacOS dist/Vein.app/Contents/Resources
	cp assets/Vein.icns dist/Vein.app/Contents/Resources/
	plutil -lint Info.plist
	cp Info.plist dist/Vein.app/Contents/
	blood build --release -o dist/Vein.app/Contents/MacOS/Vein
	codesign --force --sign "$(SIGN)" dist/Vein.app
	codesign --verify --strict dist/Vein.app

check: rules e2e budgets
	blood test
	blood check
	blood lint src/*.blood

run: app
	open dist/Vein.app

smoke: app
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

budgets: app
	bash scripts/build-check.sh budgets --release
	dist/budgets/run
	@echo "Repeat with a fresh process and filesystem fixture"
	dist/budgets/run

.PHONY: release-plan release-prepare release-stage release-publish release-dry-run
release-plan release-prepare release-stage release-publish release-dry-run:
	python3 scripts/ship.py $(@:release-%=%)
