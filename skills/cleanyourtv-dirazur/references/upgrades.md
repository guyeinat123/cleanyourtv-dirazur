# What this version adds

Everything here is in the launcher build (`launcher/dirazur.patch`) and is steered from the TV's `config.json`. Change a value
with `kit set <key> <json>`, then `kit apply`. All other keys: `upstream/themes/README.md`.

| Upgrade | How it behaves | Settings |
|---|---|---|
| Rubik | The whole home screen, Hebrew, Latin and Cyrillic. | built in |
| Now-playing player | Cover, title, previous, pause, next. Above the dock on Home, beside the time on the clock. Any app with a media session (Spotify, YouTube Music). Paused music gives way after 10 minutes. | `kit player on` |
| Countdowns | In the player's place when no music is on, and on its next pages. Bottom right corner on the clock. They take turns every 20 seconds; past dates disappear. | `kit countdown` |
| Widget pages | › turns to the next page, ✕ closes. The player returns when music starts again after a pause, countdowns the next day or when the list changes. | |
| Clock | After 3 minutes untouched, a large clock over a wallpaper, bottom left, never over the middle of the picture. Its wallpaper is never the one Home is showing. | `home_idle_clock_minutes`, `clock_wallpaper_dim` |
| Wallpapers | A shuffled deck: random, but each has its turn before one returns. Home and the clock share the deck. | `wallpaper_rotation_minutes` (5), `wallpaper_dim` (15) |
| App name | Hidden while the focus is on the widget or the top buttons. | |
| Glow | The focused tile glows in the colour of its app. | `app_glow` |
| Sounds | Move, choose, back; one sound per press. Only on Home and its menus, since Android gives no app control of the others. Needs Android 9. | `kit sounds` |

## Known problems

- **The volume jumps to maximum with Spotify**, mostly after pausing or while holding the volume key. Spotify Connect writes its own
  volume back. `kit spotify-volume lock` stops it. In the log: `logcat -d | grep setStreamVolume` names the caller.
- **The apps are in the wrong order after an update**: the settings have not been sent yet. `kit apply` brings the order they
  made with the remote back, as long as `dock_apps` is the same list as before. That order cannot be read from the computer, so
  take `kit shot` before an update.
- **The player does not show**: `kit player status`. Spotify also reports nothing when the account is playing on another device.
- **The countdown does not show**: music is on or paused (press ›), or it was closed with ✕ today.
- **YouTube stops when you leave it.** The YouTube app does that; Spotify keeps playing.
- **New wallpapers do not appear**: the launcher reads the folder when it starts. `kit apply` restarts it.
- **A streaming app stopped playing after `dns on`**: `kit dns off`, then try again. HBO Max is a known suspect on some TVs.
- **No sound on Home**: Android's own system sounds have to be on (Settings > Device Preferences > Sound).
- **`No route to host` on a Mac** although the TV answers a ping: macOS blocks the terminal from the local network. Allow it in
  System Settings > Privacy & Security > Local Network.

## What people turned down, so do not offer it as a default

Album covers as the clock's background, wallpapers chosen by the hour, a personal greeting in a shared flat, and a clock that
moves across the picture.
