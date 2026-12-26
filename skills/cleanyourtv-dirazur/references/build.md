# Building the launcher yourself

Only needed to change the launcher's code or to move to a newer CleanYourTV. Installing it on a TV never needs this.

1. JDK 17 and Android SDK 34 (`JAVA_HOME`, `ANDROID_HOME`). The SDK asks the person to accept its licence.
2. `kit setup`, then work in `~/.cleanyourtv-dirazur/upstream` (the upgrades are applied there).
3. In `launcher/`: `./gradlew testReleaseUnitTest lintRelease assembleRelease`.
4. Write the result back into this repository, from `upstream`:

   ```
   git add -N launcher tools
   git diff --binary HEAD -- launcher tools > <repo>/skills/cleanyourtv-dirazur/launcher/dirazur.patch
   git reset -q
   ```

   Copy `launcher/app/build/outputs/apk/release/app-release.apk` over `launcher-dirazur.apk`, and put its SHA-256 in
   `upstream.json`. Then run `python3 -m unittest discover tests`.

**Signing.** The APK is signed with the debug key of the computer that built it. Android refuses an update signed with another
key (`INSTALL_FAILED_UPDATE_INCOMPATIBLE`). Build on the same computer, or run `kit stock-home` first, uninstall
`com.gathin.tvhome`, and install the new one.

**A newer CleanYourTV.** Put the new commit in `upstream.json`, run `kit setup`, solve what the patch no longer fits, then
build and write back as above. `kit launcher --own-build` installs a build that is not the one in this repository.
