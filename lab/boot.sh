#!/usr/bin/env bash
# Boot a headless Wear OS emulator. Every wait has a limit, so a bad boot fails fast and is tried again.
#   boot.sh <system-image package> <avd device id>
# GPU=lavapipe for long runs: emulator 37.3.10 falls over (SIGSEGV) with swiftshader after a minute or two, whatever is on the screen.
set -u
IMG="$1"; DEV="${2:-wearos_large_round}"
export ANDROID_USER_HOME="$HOME/.android" ANDROID_AVD_HOME="$HOME/.android/avd"
mkdir -p "$ANDROID_AVD_HOME" shots
# The key must exist BEFORE the watch starts. If not, the watch sometimes answers "unauthorized" for ever.
[ -f "$HOME/.android/adbkey" ] || adb keygen "$HOME/.android/adbkey"
[ -f "$HOME/.android/adbkey.pub" ] || adb pubkey "$HOME/.android/adbkey" > "$HOME/.android/adbkey.pub"
adb start-server
echo no | avdmanager create avd --force -n w -k "$IMG" -d "$DEV" >/dev/null
CFG="$ANDROID_AVD_HOME/w.avd/config.ini"
sed -i '/^hw.keyboard/d;/^hw.ramSize/d;/^hw.accelerometer/d' "$CFG"
printf 'hw.keyboard=yes\nhw.ramSize=3072\nhw.accelerometer=yes\nhw.gyroscope=yes\nhw.sensors.orientation=yes\n' >> "$CFG"

if [ -n "${LCD:-}" ]; then  # LCD=480x1068: a small screen of its own, so that a software GPU has less to paint
  sed -i '/^hw.lcd.width/d;/^hw.lcd.height/d;/^skin\./d;/^showDeviceFrame/d' "$CFG"
  printf 'hw.lcd.width=%s\nhw.lcd.height=%s\nskin.name=%s\nskin.path=%s\nskin.dynamic=yes\n' "${LCD%x*}" "${LCD#*x}" "$LCD" "$LCD" >> "$CFG"
fi

try() {
  nohup emulator -avd w -no-window -no-audio -no-boot-anim -no-snapshot -wipe-data -gpu "${GPU:-swiftshader_indirect}" > emu.log 2>&1 &
  PID=$!
  for i in $(seq 1 45); do
    kill -0 $PID 2>/dev/null || { echo "::warning::emulator died"; tail -30 emu.log; return 1; }
    [ "$(timeout 5 adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ] && { echo "booted after about $((i*3))s"; return 0; }
    sleep 3
  done
  echo "::warning::no boot in time"; adb devices; tail -5 emu.log
  kill -9 $PID 2>/dev/null; pkill -9 -f qemu-system 2>/dev/null; adb kill-server; sleep 2; adb start-server
  return 1
}
try || try || { echo "::error::the watch did not start twice"; exit 1; }
for p in ro.build.version.release ro.build.version.sdk_full; do echo "$p = $(adb shell getprop $p)"; done
adb shell wm size; adb shell wm density
