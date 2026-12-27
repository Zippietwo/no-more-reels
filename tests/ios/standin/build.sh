#!/bin/sh
# Builds the stand-in app for the simulator: build.sh FOLDER
set -e
here=$(cd "$(dirname "$0")" && pwd); app="$1/standin.app"
mkdir -p "$app"; cp "$here/Info.plist" "$app/"
derq query -f xml -i "$here/rights.plist" -o "$1/rights.der" --raw
# The simulator reads an app's rights from these two parts of the program, not from its signature
xcrun -sdk iphonesimulator clang -arch arm64 -mios-simulator-version-min=18.0 -fobjc-arc -fmodules "$here/main.m" -framework UIKit -o "$app/standin" \
  -Wl,-sectcreate,__TEXT,__entitlements,"$here/rights.plist" -Wl,-sectcreate,__TEXT,__ents_der,"$1/rights.der"
codesign -s - --force "$app"
