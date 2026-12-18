#!/usr/bin/env bash
# Builds out/SuperBotir.apk without the Android SDK (only Java 17+, Python 3, npm, curl).
# Usage: android/build.sh [input.html] ; set APK_KEYSTORE / APK_KEY_PASS to reuse a signing key (alias "superbotir").
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); W=${WORK:-$D/.work}; IN=${1:-$D/../index.html}
mkdir -p "$W/dl" "$W/fonts" "$W/out/fonts"
M=https://repo1.maven.org/maven2
get() { [ -s "$W/dl/$1" ] || curl -sSfo "$W/dl/$1" "$M/$2"; }
get android-all.jar org/robolectric/android-all/14-robolectric-10818077/android-all-14-robolectric-10818077.jar
get dx.jar com/jakewharton/android/repackaged/dalvik-dx/16.0.1/dalvik-dx-16.0.1.jar
get apksig.jar com/android/tools/build/apksig/2.3.0/apksig-2.3.0.jar
for f in baloo-2 nunito amiri noto-sans-symbols-2; do
  [ -d "$W/fonts/$f" ] || (cd "$W/fonts" && npm pack "@fontsource/$f@5.3.1" --silent >/dev/null && mkdir -p "$f" && tar -xzf "fontsource-$f-5.3.1.tgz" -C "$f")
done
for n in baloo-2-latin-600-normal baloo-2-latin-800-normal nunito-latin-600-normal nunito-latin-800-normal amiri-arabic-400-normal noto-sans-symbols-2-symbols-400-normal; do
  cp "$W"/fonts/*/package/files/$n.woff2 "$W/out/fonts/"
done
python3 "$D/prepare_html.py" "$IN" "$W/out/index.html"
rm -rf "$W/classes" "$W/sign" && mkdir -p "$W/classes" "$W/sign"
javac -nowarn -source 8 -target 8 -encoding UTF-8 -cp "$W/dl/android-all.jar" -d "$W/classes" "$D/src/uz/superbotir/oyin/MainActivity.java"
java -cp "$W/dl/dx.jar" com.android.dx.command.Main --dex --min-sdk-version=24 --output="$W/out/classes.dex" "$W/classes"
python3 "$D/mkapk.py" "$W/out/unsigned.apk" "$W/out/classes.dex" "$W/out/index.html" "${APK_ICON:-$D/ic_launcher.png}" "$W"/out/fonts/*.woff2
KS=${APK_KEYSTORE:-$W/key.p12}
if [ ! -f "$KS" ]; then
  APK_KEY_PASS=${APK_KEY_PASS:-$(python3 -c "import secrets;print(secrets.token_urlsafe(18))")}; echo "$APK_KEY_PASS" > "$W/key.pass"
  keytool -genkeypair -keystore "$KS" -storetype PKCS12 -alias superbotir -keyalg RSA -keysize 2048 -validity 12000 -storepass "$APK_KEY_PASS" -keypass "$APK_KEY_PASS" -dname "CN=Super Botir, C=UZ"
fi
PASS=${APK_KEY_PASS:-$(cat "$W/key.pass")}
javac -nowarn -cp "$W/dl/apksig.jar" -d "$W/sign" "$D/Sign.java"
java --add-exports java.base/sun.security.x509=ALL-UNNAMED --add-exports java.base/sun.security.pkcs=ALL-UNNAMED --add-exports java.base/sun.security.util=ALL-UNNAMED \
  -cp "$W/dl/apksig.jar:$W/sign" Sign "$W/out/unsigned.apk" "$W/out/SuperBotir.apk" "$KS" "$PASS"
echo "APK: $W/out/SuperBotir.apk"
