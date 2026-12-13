# L6KeyProbe v0.1 — Galaxy L6 G733

Purpose: passive foreground diagnostics for voice key 200231. No WeChat or system modifications. No permissions, no network, no microphone, no overlay, no boot listener. App package: org.l6.keyprobe; min SDK 23; target SDK 30 (Android 11).

Both channels are enabled while the activity is started:
- Dynamic broadcast receiver: ecarx.intent.action.ECARX_KEY_RVOICEASSIST_EVENT; key and action extras are recorded only when key=200231. This broadcast is not authenticated; use only for diagnostics.
- Explicit binding to com.autolink.hardkeyservice/com.autolink.hardkeyservice.HardKeyAdapterService. Check descriptor com.autolink.adapterbinder.IHardKeyService before sending register (1) or unregister (2). Callback descriptor com.autolink.adapterbinder.IHardKeyCallback, transactions 1/2/3 = down/up/cancel. Callback replies false; no event is consumed. The protocol comes from the uploaded HardKeyService.apk, not a guessed transaction number.
- onStop unregisters callback and broadcast, unbinds. If this fails, force-stop the probe. No background service. Other key codes are discarded. Both channels are independent, not deduplicated. UI log is bounded; logcat has exact timestamps. Binder registration and cleanup are synchronous on the UI thread; a stalled vendor service can cause ANR. This is a diagnostic prototype, not a deployment-ready integration.

## Build
`python3 build_probe.py unsigned.apk` generates only binary AndroidManifest.xml and classes.dex. This script is the actual source of the delivered APK. It uses the Python standard library and a purpose-built DEX emitter, not an Android SDK compiler. No vendor binaries or credentials bundled. For a signed rebuild, use official Android SDK tools (recommended):
```
zipalign -f 4 unsigned.apk aligned.apk
keytool -genkeypair -alias probe -keyalg RSA -keysize 2048 -validity 3650 -keystore probe.jks
apksigner sign --ks probe.jks --ks-key-alias probe --out L6KeyProbe.apk aligned.apk
apksigner verify --verbose --print-certs L6KeyProbe.apk
```
The delivered binary was signed with a local test certificate, using jarsigner and a custom v2 signer. That certificate's private key is not included. Rebuilding with a different key requires uninstalling the prior probe first.

## Parked-only test
Install and open L6KeyProbe; wait for registration results. Press the voice button once, then repeat while the probe is visible. If the OEM voice assistant takes over the screen, return to the probe before the next press. Test long press and double-click separately. The probe does not change original behavior. An onStop caused by the OEM screen can interrupt observation; use the session START/STOP markers to distinguish that from missing events. Do not disable OEM functions.

Bugjaeger shell:
```
logcat -d -v threadtime -s L6KeyProbe:I AndroidRuntime:E > /sdcard/L6KeyProbe_log.txt
am force-stop org.l6.keyprobe
```
Expected lines: `Broadcast listener registered`, `Binder bindService=true`, `Binder register transaction OK`, `BINDER key=200231 DOWN/UP`, `BROADCAST key=200231 action=...`. Registration success alone does not establish event delivery. `Binder unregister transaction OK` only establishes the transaction returned without an exception.

## Verification limitations
ZIP CRC, DEX SHA-1 and Adler32, binary manifest inspection, manual DEX disassembly and v1/v2 cryptographic checks completed. No Android SDK, emulator or actual device available; no official apksigner or ART verifier test performed. The app is therefore an unverified installation/test candidate, not proof of successful binding or interception.
