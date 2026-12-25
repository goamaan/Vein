.PHONY: app check run

app:
	mkdir -p dist/Vein.app/Contents/MacOS dist/Vein.app/Contents/Resources
	cp assets/Vein.icns dist/Vein.app/Contents/Resources/
	plutil -lint Info.plist
	cp Info.plist dist/Vein.app/Contents/
	blood build -o dist/Vein.app/Contents/MacOS/Vein
	codesign --force --sign - dist/Vein.app
	codesign --verify --strict dist/Vein.app

check:
	blood test
	blood check
	blood lint *.blood

run: app
	open dist/Vein.app
