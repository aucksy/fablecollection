#!/usr/bin/env bash
# Boot a headless Wear OS emulator. Every wait has a limit, so a bad boot fails fast.
#   boot.sh <system-image package> <avd device id>
set -u
IMG="$1"; DEV="${2:-wearos_large_round}"
export ANDROID_USER_HOME="$HOME/.android" ANDROID_AVD_HOME="$HOME/.android/avd"
mkdir -p "$ANDROID_AVD_HOME" shots
echo no | avdmanager create avd --force -n w -k "$IMG" -d "$DEV" >/dev/null
ls "$ANDROID_AVD_HOME"
CFG="$ANDROID_AVD_HOME/w.avd/config.ini"
sed -i '/^hw.keyboard/d;/^hw.ramSize/d;/^hw.accelerometer/d' "$CFG"
printf 'hw.keyboard=yes\nhw.ramSize=3072\nhw.accelerometer=yes\nhw.gyroscope=yes\nhw.sensors.orientation=yes\n' >> "$CFG"
grep -E 'lcd' "$CFG"
nohup emulator -avd w -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect > emu.log 2>&1 &
PID=$!
for i in $(seq 1 100); do
  kill -0 $PID 2>/dev/null || { echo "::error::emulator died"; tail -40 emu.log; exit 1; }
  [ "$(timeout 5 adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && { echo "booted after $((i*3))s"; break; }
  [ "$i" = 100 ] && { echo "::error::no boot in 5 min"; tail -40 emu.log; exit 1; }
  sleep 3
done
for p in ro.build.version.release ro.build.version.sdk_full ro.build.type ro.build.fingerprint; do echo "$p = $(adb shell getprop $p)"; done
adb shell wm size; adb shell wm density
