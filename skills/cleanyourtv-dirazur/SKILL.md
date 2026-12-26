---
name: cleanyourtv-dirazur
description: Clean an Android TV or Google TV and give it Dirazur's version of the CleanYourTV home screen - debloat, a fast launcher in the Rubik font, a now-playing player, countdowns, a wallpaper clock, navigation sounds, ad-blocking DNS - then interview the people who live with the TV and fill it with their own countdowns and wallpapers. Use it to set up a new TV this way, or to change the wallpapers, countdowns, dock, sounds or volume behaviour of a TV that already has it. Triggers include "clean my TV", "CleanYourTV", "set up the TV like Dirazur's", "תנקה לי את הטלוויזיה", "תתקין את דיראזור על הטלוויזיה", "רקעים לטלוויזיה", "ספירה לאחור בטלוויזיה". Not for Samsung (Tizen), LG (webOS), Roku or Fire TV.
---

# CleanYourTV, Dirazur's version

You set up a real TV in somebody's home. The first half is the same on every TV. The second half is theirs: near the
end you ask what they love and what they are waiting for, and build the countdowns and wallpapers from the answers.

Speak the person's language, plainly, and briefly. They are on a sofa, not in a terminal: you run every command, they
only touch the remote. Commands below are `python3 <this folder>/scripts/kit.py ...`, written `kit`. `kit --help` lists
all of them.

## Rules that hold throughout

- **Only the TV they named.** Homes have several. After connecting, read the model back (`kit check`) and compare it with
  what they told you before you change anything. Never touch another TV or device on the network.
- **CleanYourTV's safety rules apply in full.** After `kit setup` they are in `~/.cleanyourtv-dirazur/upstream/AGENTS.md`
  ("Cleaning a TV") and `PROMPT.md`. Read both before the first change. Disable, never uninstall; back up first; small batches.
- **Ask before each of these**, and take no for an answer: disabling anything the family uses, notification access for the
  player, DNS, Spotify's volume lock, the sleep timer (an accessibility service). One checklist question can cover them all.
- **Do not interrupt what is on.** `kit apply` refuses while another app is on screen. Ask, then use `--now`.
- **Look before you press OK.** A blind OK opens whatever has the focus. Take a shot first, and do not start streaming
  apps or music to test something.
- **Do not claim what you have not seen.** Check with `kit shot` and look at the picture. Say what you could not check.
- **Keep private things out of this repository**: addresses, Wi-Fi names, screenshots, backups. The kit keeps them in
  `~/.cleanyourtv-dirazur/tvs/<name>/`.

## Already set up?

`kit tvs` lists the TVs this computer knows. If theirs is there and the request is a change (another wallpaper, a new date,
the dock), go straight to the matching part: steps 5 to 7, or [references/upgrades.md](references/upgrades.md).

## 1. Connect

1. `kit setup` once per computer (needs git and Python 3.9+, takes under a minute).
2. Ask which TV it is and for its address (Settings > Network). On the TV: Settings > Device Preferences > About, OK on
   "Build" seven times, then Developer options > USB debugging, and Network debugging if there is one.
3. `kit add living-room <ip>`, then `kit check`. Tell them that "Allow USB debugging?" is about to appear on the TV, and
   to tick "Always allow".
4. Read the notes `check` prints. Android below 8: debloat only. Not Android at all: stop and say so.
   When the connection fails, read "Connect" in `PROMPT.md`.

## 2. Back up and clean

1. `kit backup`.
2. Find a tested list: look in `upstream/examples/README.md` for this model. If there is none,
   `kit run tools/match.py <packages-all.txt of the backup>` shows how the tested lists treat each package.
3. Write their own lists in `~/.cleanyourtv-dirazur/tvs/<name>/lists/`, by group: telemetry; ad rows and promotions;
   preloads; voice; things that come back. One package per line, with a comment.
4. Ask one checklist question about what they use: streaming apps, voice assistant, Chromecast, screen mirroring, firmware
   updates. Drop from the lists whatever they use.
5. `kit debloat <list>` for each list, with a shot between them.

## 3. The home screen

1. `kit launcher`. It installs the ready-made launcher, makes it Home, checks, and rolls back by itself if that fails.
   Read its messages: on some TVs it stops on purpose and says what to do.
2. `kit apps`, then ask which four apps are the big tiles and in what order: `kit dock <package> ...`.
   Apps to keep off Home: `kit set hidden_apps '["package"]'`. The Live TV app, if the TV has one:
   `kit set live_tv_package <package>`, and hide its tile, because the Inputs menu offers it.
3. **The order they make with the remote is theirs.** The TV keeps it through updates, but drops it when `dock_apps` changes.
   On a TV that is in use, do not run `kit dock` to move one app: let them move it with the remote (hold OK on a tile). When
   updating the launcher, run `kit apply` right after it; until then Home shows the default order.

## 4. The upgrades

The font, player, countdown widget, clock, focus glow, shuffled wallpapers and sounds are in the launcher and the default
settings; there is nothing to choose. Ask once, as a checklist, about the ones that change the TV itself:

| Offer | Command | Say this |
|---|---|---|
| Music player on Home | `kit player on` | It needs Android's notification access. The launcher reads what is playing, not the notifications. |
| Fewer ads | `kit dns on` | It blocks many ads in apps, not on YouTube. If an app stops playing, `kit dns off`. Skip it if the router filters already. |
| Steady volume | `kit spotify-volume lock` | For TVs where Spotify makes the volume jump. The phone can then no longer change the TV's volume from Spotify. |
| Sleep timer | `kit sleep-timer on` | A tile that turns the TV off. It needs an accessibility service, used only to turn the screen off. |

Sounds are the Apple TV set by default, fetched from Kodi's mirror for this TV. Others: `kit sounds soft|glass|wood|off`.

## 5. Interview: this is where it becomes theirs

**Do not skip this, and do not fill it in from your own taste or from another TV.** Ask in two or three short messages, not a
form. Full guide, with example questions and how to read the answers: [references/interview.md](references/interview.md).

1. **What do you love?** Films, series, games, music, sport, places. Everyone who lives there gets a say: ask how many people
   use the TV, and collect a few favourites from each.
2. **What look?** Quiet or full of action, photographs or illustration, dark or colourful. Two or three wallpapers they
   already like say more than adjectives.
3. **What are you waiting for?** A season, a film, a game, a concert, a trip, a birthday, an exam. If they are unsure, suggest
   three to five coming releases from what they said they love.

Then ask how often the wallpaper should change (default: every 5 minutes).

## 6. Countdowns

- Find each release date **now**, on the web, from the studio, publisher or broadcaster. Never from memory. Say which
  country it is for when that matters, and leave out anything that has only a month or a rumour.
- Show them the list with the dates and their source, and get a yes.
- `kit countdown add 2027-06-18 "Beyond the Spider-Verse"`. Write titles the way they say them, in their language. Three to
  five is a good number; they take turns on the screen.

## 7. Wallpapers

1. Search for what they said, with four or so per subject:
   `kit wallpapers search 'Dune="Dune (movie)"' 'Zelda="Breath of the Wild" landscape' 'חולית="Dune (movie)" minimalism'`.
   Text before `=` is the label on the board; after it, the search. Add "landscape" or "minimalism" for a quiet look.
2. **Open the board and look at every picture yourself.** Search results lie: drop the ones that show something else, crossover
   collages, black bars, large logos, near duplicates, anything sexual or gory in a shared living room
   (`kit wallpapers drop 4 9`). Prefer pictures whose subject stays clear of the app tiles drawn on the board.
3. Show them the board, say which five or six you would take and why, in one line each, and ask for numbers.
4. `kit wallpapers pick 3 7 12`. Offer another round if a favourite of somebody's is missing. Their own pictures:
   `kit wallpapers add <file>`.
5. 12 to 20 wallpapers is a good collection: at 5 minutes each, nothing repeats for an hour or more.

Wallhaven's pictures belong to their makers. They are for this screen at home; do not publish or commit them.

## 8. Send it and check

1. `kit apply`.
2. `kit shot home`, and look: dock order, wallpaper, countdown, clock, their language.
3. The idle clock comes up after 3 minutes without a key. Wait for it without pressing anything, then take a shot. The
   wallpaper there must differ from the one on Home, with the countdown in the bottom right corner.
4. Ask them to try with the real remote: arrows and OK (sounds), one HDMI input, one streaming app, volume, and a song if they
   use Spotify. Injected keys do not prove a remote.
5. Closing the connection: ask whether to keep USB debugging on for later changes. If not, follow "close network ADB" in
   `PROMPT.md`. If they keep it on, say once that anyone on their Wi-Fi could then try to connect, and leave it.

Finish with a short message in their language: what changed, how to use the widget (› next page, ✕ close), which dates and
wallpapers are on, what you did not check, and that they can ask for "another wallpaper" or "another countdown" any time.

## Undo

`kit stock-home` gives Home back to the TV's own launcher. `kit restore <list>` enables what a list disabled. `kit dns off`,
`kit player off`, `kit spotify-volume unlock` and `kit sleep-timer off` undo the rest.

## More

- [references/upgrades.md](references/upgrades.md): what each upgrade does, its settings, and what went wrong before.
- [references/build.md](references/build.md): changing the launcher itself, or moving to a newer CleanYourTV.
