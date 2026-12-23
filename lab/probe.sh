#!/usr/bin/env bash
# One-off: learn how this emulator sets a face, sets the clock, goes ambient and tilts.
set -u
A="timeout 20 adb"
cap() { $A exec-out screencap -p > "shots/$1.png"; }
sleep 15; cap 00-boot
echo "== clock"; $A shell cmd alarm set-timezone America/New_York; $A shell cmd alarm set-time 1781705300000; $A shell date
$A shell settings put global auto_time 0; $A shell settings put global ambient_enabled 1; $A shell settings put secure doze_always_on 1
$A shell settings put system screen_off_timeout 600000
i=0
for f in Vakt-GT Aether-Horizon Settype-Counterform; do
  i=$((i+1)); python3 lab/pack.py $f f.apk lab.f$i && $A install -r f.apk
  $A shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId lab.f$i
  sleep 7; $A shell input keyevent KEYCODE_WAKEUP; sleep 1; cap "$f-on"
done
echo "== ambient"
$A shell input keyevent KEYCODE_SLEEP; sleep 1; cap amb-1s; sleep 4; cap amb-5s
$A shell dumpsys power | grep -E 'mWakefulness=|mScreenState|Display Power'
$A shell input keyevent KEYCODE_WAKEUP; sleep 1; cap wake-1s
echo "== tilt"
$A emu sensor status | head -20
$A emu sensor set acceleration 3:3:8; sleep 2; cap tilt
echo "== who shows"; $A shell dumpsys activity activities | grep -E 'ResumedActivity|topResumed' | head
$A logcat -d | grep -iE 'watchface|wff|DEBUG_SURFACE|DwfRuntime' | tail -120 > shots/log.txt
ls -la shots
