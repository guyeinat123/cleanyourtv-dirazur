#!/usr/bin/env python3
"""CleanYourTV, Dirazur's version: one command line for a whole TV.

    kit.py setup                              fetch CleanYourTV at the pinned commit, add the upgrades (no TV needed)
    kit.py add <name> <tv ip>                 remember a TV and make it the current one
    kit.py use <name> | tvs                   switch between TVs, or list them
    kit.py check                              what the TV is, and what of this kit it can run (reads only)
    kit.py apps                               the installed apps that can be tiles (reads only)
    kit.py backup                             packages, settings and getprop, before the first change
    kit.py debloat <list> | restore <list>    CleanYourTV's own disable.sh and restore.sh, for this TV
    kit.py launcher                           install the launcher and make it Home (CleanYourTV's Home guard)
    kit.py stock-home                         give Home back to the TV's own launcher
    kit.py player on|off|status               let Home show what is playing (notification access)
    kit.py dns on|off|status                  ad-blocking Private DNS (AdGuard)
    kit.py spotify-volume lock|unlock|status  keep Spotify from moving the TV's volume
    kit.py sleep-timer on|off                 the sleep timer add-on
    kit.py sounds appletv|soft|glass|wood|off navigation sounds
    kit.py dock <package> [...]               the big tiles, in order
    kit.py set <key> <json> | get [key]       any other key of config.json
    kit.py countdown list | add <YYYY-MM-DD> <title> | remove <number> | clear
    kit.py wallpapers search <label>=<query> [...] [--per N]    candidates on a numbered board
    kit.py wallpapers board                   the board again, from the candidates kept
    kit.py wallpapers drop <number> [...]     take candidates off the board (wrong picture, bad crop)
    kit.py wallpapers pick <number> [...]     add candidates to the TV's collection
    kit.py wallpapers add <file> [name]       add a picture of your own
    kit.py wallpapers list | remove <name> [...]
    kit.py apply [--now]                      send settings, wallpapers and sounds, and restart Home
    kit.py shot [name]                        a screenshot of the TV
    kit.py run <command> [...]                a CleanYourTV tool with this TV's address, e.g. run tools/match.py ...

Any command takes --tv <name>. Everything about a TV stays in ~/.cleanyourtv-dirazur/tvs/<name>/
(DIRAZUR_TV_HOME moves it), never in this repository. Nothing but `apply` sends settings to the TV.

Exit status: 0 done, 1 it failed or the TV refused, 2 nothing was tried (wrong arguments, or something is missing).
"""
import datetime
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("DIRAZUR_TV_HOME") or Path.home() / ".cleanyourtv-dirazur")
UPSTREAM = HOME / "upstream"
TVS = HOME / "tvs"
PACKAGE = "com.gathin.tvhome"
LISTENER = PACKAGE + "/" + PACKAGE + ".MediaAccess"
SPOTIFY = "com.spotify.tv.android"
SLEEP = "io.github.luyzfernando08.sleeptimer"
DNS = "dns.adguard-dns.com"
AGENT = {"User-Agent": "Mozilla/5.0 (tv wallpaper picker)"}
# Kodi's own add-on mirror; the pack names no licence, so it is fetched for each TV and never kept in the repository.
KODI = ("https://mirrors.kodi.tv/addons/omega/resource.uisounds.appletv/resource.uisounds.appletv-0.0.2.zip",
        "58187ab58b72b430a4eb06e8bd47b4f7d74a5818ff9d9f4bb7be2b5c89e8a58c")
KODI_FILES = {"move.wav": "Navigate.wav", "select.wav": "Click.wav", "back.wav": "Back.wav"}
HOME_QUERY = "cmd package %s --brief -a android.intent.action.MAIN -c android.intent.category.HOME"


class Stop(Exception):
    """A message for the person, and the exit status."""

    def __init__(self, message, status=1):
        super().__init__(message)
        self.status = status


def usage(message):
    return Stop(message + "\nkit.py --help lists every command.", 2)


def read(path, fallback=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return fallback


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(path.suffix + ".part")
    part.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(part, path)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fetch(url, timeout=40):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=timeout) as answer:
        return answer.read()


# ---- this computer ---------------------------------------------------------------------------------------------

def venv_python():
    for path in (UPSTREAM / "tools/venv/bin/python", UPSTREAM / "tools/venv/Scripts/python.exe"):
        if path.exists():
            return str(path)
    raise Stop("Run `kit.py setup` first.", 2)


def git(*words, **more):
    return subprocess.run(["git", "-C", str(UPSTREAM), *words], check=True, **more)


def cmd_setup(args):
    pin = read(SKILL / "launcher/upstream.json")
    patch = SKILL / "launcher/dirazur.patch"
    apk = SKILL / "launcher/launcher-dirazur.apk"
    if sha256(apk) != pin["apk_sha256"]:
        raise Stop("launcher-dirazur.apk is not the file upstream.json names. Pull the repository again.")
    state = {"commit": pin["commit"], "patch": sha256(patch)}
    marker = HOME / "upstream.json"
    if read(marker) != state or not (UPSTREAM / ".git").exists():
        UPSTREAM.mkdir(parents=True, exist_ok=True)
        if not (UPSTREAM / ".git").exists():
            subprocess.run(["git", "init", "-q", str(UPSTREAM)], check=True)
        print("Fetching CleanYourTV at", pin["commit"][:12])
        git("fetch", "-q", "--depth", "1", pin["url"], pin["commit"])
        # This checkout belongs to the kit: back to the pinned files, keeping what .gitignore covers (venv, keys).
        git("checkout", "-q", "-f", "FETCH_HEAD")
        git("clean", "-fdq", "launcher", "tools")
        git("apply", "--whitespace=nowarn", str(patch))
        write(marker, state)
    if not list((UPSTREAM / "tools").glob("venv/*/python*")):
        subprocess.run([sys.executable, "-m", "venv", str(UPSTREAM / "tools/venv")], check=True)
    python = venv_python()
    if subprocess.run([python, "-c", "import adb_shell, PIL"], capture_output=True).returncode:
        print("Installing the Python packages")
        subprocess.run([python, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r",
                        str(UPSTREAM / "tools/requirements.txt"), "pillow>=10.1"], check=True)
    built = UPSTREAM / "launcher/app/build/outputs/apk/release/app-release.apk"
    built.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(apk, built)
    print("Ready:", UPSTREAM)


# ---- which TV --------------------------------------------------------------------------------------------------

class Tv:
    def __init__(self, name=None):
        name = name or (read(HOME / "current.json") or {}).get("name")
        known = read(TVS / str(name) / "tv.json")
        if not known:
            raise Stop("No such TV. Add one: kit.py add <name> <tv ip>", 2)
        self.name, self.host, self.dir = name, known["host"], TVS / name
        self.config = self.dir / "config.json"

    def env(self, **more):
        return dict(os.environ, TV_HOST=self.host, **more)

    def shell(self, command):
        done = subprocess.run([venv_python(), "-I", str(UPSTREAM / "tools/tv.py"), command], env=self.env(),
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
        if done.returncode:
            raise Stop((done.stderr or done.stdout).strip() or "The TV did not answer.")
        return done.stdout.replace("\r", "").strip()

    def tool(self, *words, **more):
        return subprocess.run([str(word) for word in words], env=self.env(**more), cwd=UPSTREAM).returncode

    def front(self):
        found = re.search(r"mResumedActivity.*? ([\w.]+)/", self.shell(
            "dumpsys activity activities | grep -E 'mResumedActivity|topResumedActivity' | "
            "sed 's/topResumedActivity/mResumedActivity/' | head -1"))
        return found.group(1) if found else ""

    def home(self):
        return self.shell(HOME_QUERY % "resolve-activity").splitlines()[-1].split("/")[0]

    def sdk(self):
        return int(re.sub(r"\D", "", self.shell("getprop ro.build.version.sdk")) or 0)


def cmd_add(tv_name, args):
    if len(args) != 2 or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args[0]):
        raise usage("add takes a short name (a-z, 0-9, -) and the TV's address.")
    name, host = args
    if not re.fullmatch(r"[A-Za-z0-9.:-]+", host):
        raise usage("That is not an address: " + host)
    folder = TVS / name
    if (folder / "tv.json").exists():
        print("Known already; the address is updated and its settings are kept.")
    write(folder / "tv.json", {"host": host})
    if not (folder / "config.json").exists():
        write(folder / "config.json", read(SKILL / "theme/config.json"))
    (folder / "wallpapers").mkdir(exist_ok=True)
    write(HOME / "current.json", {"name": name})
    print("Current TV:", name, host)


def cmd_use(args):
    if len(args) != 1:
        raise usage("use takes the name of a TV.")
    Tv(args[0])
    write(HOME / "current.json", {"name": args[0]})
    print("Current TV:", args[0])


def cmd_tvs(args):
    current = (read(HOME / "current.json") or {}).get("name")
    for path in sorted(TVS.glob("*/tv.json")):
        print("*" if path.parent.name == current else " ", path.parent.name, read(path)["host"])


def cmd_check(tv, args):
    prop = lambda key: tv.shell("getprop " + key)
    sdk = tv.sdk()
    claimants = sorted({line.strip().split("/")[0] for line in tv.shell(HOME_QUERY % "query-activities").splitlines()
                        if re.match(r"\s*[\w.]+/", line)})
    packages = {line[8:] for line in tv.shell("pm list packages").splitlines() if line.startswith("package:")}
    print("TV:       ", prop("ro.product.brand"), prop("ro.product.model"), "/", prop("ro.product.device"))
    print("Android:  ", prop("ro.build.version.release"), "(SDK %d)" % sdk)
    print("Language: ", prop("persist.sys.locale") or prop("ro.product.locale"))
    print("Screen:   ", tv.shell("wm size").replace("\n", ", "))
    print("Memory:   ", tv.shell("grep MemTotal /proc/meminfo").split(":")[-1].strip())
    print("Home:     ", tv.home(), "| can be Home:", ", ".join(claimants))
    print("On screen:", tv.front())
    print("Launcher: ", "installed" if PACKAGE in packages else "not installed yet")
    notes = []
    if sdk < 26:
        notes.append("STOP at the launcher: it needs Android 8 (SDK 26). Only the debloat half applies.")
    elif sdk < 28:
        notes.append("Android 8: no navigation sounds and no Private DNS on this TV.")
    if any(name.startswith("com.cvte.") for name in packages):
        notes.append("CVTE board: read the CVTE rule in AGENTS.md before touching its launcher.")
    if "com.google.android.tungsten.setupwraith" in packages:
        notes.append("Google TV: read the setupwraith rule in AGENTS.md (it may own the Wi-Fi network).")
    if SPOTIFY in packages:
        notes.append("Spotify is installed: offer `player on` and `spotify-volume lock`.")
    for note in notes:
        print("NOTE:", note)


def cmd_apps(tv, args):
    lines = tv.shell("cmd package query-activities --brief -a android.intent.action.MAIN "
                     "-c android.intent.category.LEANBACK_LAUNCHER").splitlines()
    for name in sorted({line.strip().split("/")[0] for line in lines if re.match(r"\s*[\w.]+/", line)}):
        print(name)


def cmd_backup(tv, args):
    folder = tv.dir / "backup" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)
    wanted = {"packages-all": "pm list packages", "packages-disabled": "pm list packages -d",
              "packages-3rdparty": "pm list packages -3", "getprop": "getprop",
              "settings-global": "settings list global", "settings-secure": "settings list secure",
              "settings-system": "settings list system", "home": HOME_QUERY % "resolve-activity"}
    for name, command in wanted.items():
        text = tv.shell(command)
        if not text and name != "packages-disabled":
            raise Stop("The TV gave nothing for " + name + "; the backup is not complete.")
        (folder / (name + ".txt")).write_text(text + "\n", encoding="utf-8")
    print("Backup:", folder)


# ---- the TV's side ---------------------------------------------------------------------------------------------

def one_file(args, what):
    if len(args) != 1 or not Path(args[0]).is_file():
        raise usage(what + " takes one list file.")
    return Path(args[0]).resolve()


def cmd_debloat(tv, args):
    chosen = one_file(args, "debloat")
    if not list(tv.dir.glob("backup/*/home.txt")):
        raise Stop("Run `kit.py backup` first.", 2)
    kept = tv.dir / "lists" / chosen.name
    kept.parent.mkdir(exist_ok=True)
    if kept.resolve() != chosen:
        shutil.copyfile(chosen, kept)
    return tv.tool("bash", "tools/disable.sh", kept)


def cmd_restore(tv, args):
    return tv.tool("bash", "tools/restore.sh", one_file(args, "restore"))


def cmd_launcher(tv, args):
    if not list(tv.dir.glob("backup/*/home.txt")):
        raise Stop("Run `kit.py backup` first.", 2)
    built = UPSTREAM / "launcher/app/build/outputs/apk/release/app-release.apk"
    if not built.exists() or sha256(built) != read(SKILL / "launcher/upstream.json")["apk_sha256"]:
        if "--own-build" not in args:
            raise Stop("The launcher there is not the one in this kit: run `kit.py setup`, or pass --own-build.", 2)
    status = tv.tool("bash", "launcher/build-and-install.sh", SKIP_BUILD="1")
    if not status:
        print("Now run `kit.py apply` for this TV's dock, wallpapers and countdowns. On an update, the order they arranged "
              "with the remote comes back with it.")
    return status


def cmd_stock_home(tv, args):
    homes = sorted((tv.dir / "backup").glob("*/home.txt"))
    stock = next((text for text in (path.read_text().strip().splitlines()[-1] for path in homes)
                  if "/" in text and not text.startswith(PACKAGE)), "")
    if not re.fullmatch(r"[\w.]+/[\w.$]+", stock):
        raise Stop("No backup names the TV's own launcher; see docs/restore.md in " + str(UPSTREAM))
    tv.shell("pm enable --user 0 " + stock.split("/")[0])
    print(tv.shell("cmd package set-home-activity --user 0 " + stock))
    tv.shell("input keyevent HOME")
    print("Home:", tv.home())
    return 0 if tv.home() == stock.split("/")[0] else 1


def switch(args, words, what):
    if len(args) != 1 or args[0] not in words:
        raise usage(what + " takes " + ", ".join(words) + ".")
    return args[0]


def cmd_player(tv, args):
    word = switch(args, ("on", "off", "status"), "player")
    if word != "status":
        tv.shell("cmd notification %s_listener %s" % ("allow" if word == "on" else "disallow", LISTENER))
    on = "MediaAccess" in tv.shell("settings get secure enabled_notification_listeners")
    print("Player on Home:", "on" if on else "off")
    return 0 if word == "status" or on == (word == "on") else 1


def cmd_dns(tv, args):
    word = switch(args, ("on", "off", "status"), "dns")
    if tv.sdk() < 28:
        raise Stop("Private DNS needs Android 9.", 2)
    saved = tv.dir / "dns-before.json"
    state = lambda: {key: tv.shell("settings get global private_dns_" + key) for key in ("mode", "specifier")}
    if word == "on":
        if not saved.exists():
            write(saved, state())
        tv.shell("settings put global private_dns_specifier " + DNS)
        tv.shell("settings put global private_dns_mode hostname")
        time.sleep(4)
        if "1 received" not in tv.shell("ping -c1 -W3 www.google.com 2>&1; true"):
            restore_dns(tv, read(saved))
            raise Stop("Names stopped resolving with it on, so it is off again.")
    elif word == "off":
        restore_dns(tv, read(saved, {"mode": "opportunistic", "specifier": "null"}))
    now = state()
    print("Private DNS:", now["mode"], now["specifier"])


def restore_dns(tv, before):
    for key, value in before.items():
        if value in ("", "null"):
            tv.shell("settings delete global private_dns_" + key)
        elif re.fullmatch(r"[\w.-]+", value):
            tv.shell("settings put global private_dns_%s %s" % (key, value))


def cmd_spotify_volume(tv, args):
    word = switch(args, ("lock", "unlock", "status"), "spotify-volume")
    if word != "status":
        tv.shell("appops set %s AUDIO_MEDIA_VOLUME %s" % (SPOTIFY, "ignore" if word == "lock" else "allow"))
        tv.shell("appops write-settings 2>/dev/null; true")
    now = tv.shell("appops get %s AUDIO_MEDIA_VOLUME" % SPOTIFY)
    print(now)
    return 0 if word == "status" or ("ignore" in now) == (word == "lock") else 1


def cmd_sleep_timer(tv, args):
    word = switch(args, ("on", "off"), "sleep-timer")
    script = UPSTREAM / "addons/sleep-timer/build-and-install.sh"
    if word == "off":
        return tv.tool("bash", script, "--uninstall")
    apk = SKILL / "launcher/sleep-timer.apk"
    if sha256(apk) != read(SKILL / "launcher/upstream.json")["sleep_timer_sha256"]:
        raise Stop("sleep-timer.apk is not the file upstream.json names.")
    remote = "/data/local/tmp/sleeptimer.apk"
    if tv.tool(venv_python(), "-I", "tools/b64push.py", apk, remote):
        raise Stop("The add-on did not reach the TV.")
    if "Success" not in tv.shell("pm install -r %s; rm -f %s" % (remote, remote)):
        raise Stop("The TV refused the add-on.")
    service = SLEEP + "/" + SLEEP + ".SleepService"
    enabled = tv.shell("settings get secure enabled_accessibility_services")
    names = [] if enabled in ("", "null") else enabled.split(":")
    if service not in names:
        tv.shell("settings put secure enabled_accessibility_services '%s'" % ":".join(names + [service]))
    tv.shell("settings put secure accessibility_enabled 1")
    for op in ("SYSTEM_ALERT_WINDOW", "SCHEDULE_EXACT_ALARM", "AUTO_START", "APP_AUTO_START"):
        tv.shell("appops set %s %s allow 2>/dev/null; true" % (SLEEP, op))
    tv.shell("appops write-settings 2>/dev/null; true")
    print("Sleep Timer is a tile on Home now.")


# ---- settings, on this computer until `apply` ------------------------------------------------------------------

def edit(tv, change):
    config = read(tv.config, {})
    change(config)
    if len(json.dumps(config, ensure_ascii=False, indent=2).encode()) > 60000:
        raise Stop("config.json would pass the launcher's 64 KB limit; nothing was changed.")
    write(tv.config, config)


def cmd_set(tv, args):
    if len(args) != 2:
        raise usage("set takes a key and a JSON value, e.g. set wallpaper_rotation_minutes 5")
    try:
        value = json.loads(args[1])
    except ValueError:
        value = args[1]
    edit(tv, lambda config: config.__setitem__(args[0], value))
    print(args[0], "=", json.dumps(value, ensure_ascii=False), "(send it with `apply`)")


def cmd_get(tv, args):
    config = read(tv.config, {})
    print(json.dumps(config.get(args[0]) if args else config, ensure_ascii=False, indent=2))


def cmd_dock(tv, args):
    if not 3 <= len(args) <= 7:
        raise usage("dock takes 3 to 7 package names, in order.")
    installed = {line[8:] for line in tv.shell("pm list packages").splitlines()}
    missing = [name for name in args if name not in installed]
    if missing:
        raise Stop("Not on this TV: " + ", ".join(missing), 2)
    if read(tv.config, {}).get("dock_apps", args) != args:
        print("Another dock: the TV will drop the order they arranged with the remote, for all the tiles.")
    edit(tv, lambda config: config.update(dock_apps=list(args), columns=len(args)))
    print("Dock:", ", ".join(args), "(send it with `apply`)")


def cmd_sounds(tv, args):
    word = switch(args, ("appletv", "soft", "glass", "wood", "off"), "sounds")
    folder = tv.dir / "sounds"
    if word == "appletv":
        data = fetch(KODI[0])
        if hashlib.sha256(data).hexdigest() != KODI[1]:
            raise Stop("The sound pack on Kodi's mirror is not the one this kit knows; nothing was changed.")
        folder.mkdir(exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(data)) as pack:
            for ours, theirs in KODI_FILES.items():
                (folder / ours).write_bytes(pack.read("resource.uisounds.appletv/resources/" + theirs))
    elif folder.is_dir():
        for name in KODI_FILES:
            if (folder / name).exists():
                (folder / name).unlink()
    edit(tv, lambda config: config.update(nav_sounds="" if word == "off" else word))
    print("Navigation sounds:", word, "(send it with `apply`)")


def cmd_countdown(tv, args):
    dates = list(read(tv.config, {}).get("countdowns", []))
    word = args[0] if args else "list"
    if word == "add":
        if len(args) != 3 or not args[2].strip():
            raise usage("countdown add takes a date and a title.")
        try:
            day = datetime.datetime.strptime(args[1], "%Y-%m-%d").date()
        except ValueError:
            raise usage("The date has to be YYYY-MM-DD.")
        if day < datetime.date.today():
            raise Stop("%s has passed already." % day, 2)
        dates = [entry for entry in dates if entry.split("=", 1)[1] != args[2].strip()]
        dates.append("%s=%s" % (day, args[2].strip()))
    elif word == "remove":
        if len(args) != 2 or not args[1].isdigit() or not 1 <= int(args[1]) <= len(dates):
            raise usage("countdown remove takes a number from the list.")
        del dates[int(args[1]) - 1]
    elif word == "clear" and len(args) == 1:
        dates = []
    elif word != "list" or len(args) > 1:
        raise usage("countdown takes list, add, remove or clear.")
    dates.sort()
    if word != "list":
        edit(tv, lambda config: config.update(countdowns=dates))
    today = datetime.date.today()
    for number, entry in enumerate(dates, 1):
        day, title = entry.split("=", 1)
        left = (datetime.datetime.strptime(day, "%Y-%m-%d").date() - today).days
        print(number, day, title, "(%d days)" % left if left >= 0 else "(passed, the TV leaves it out)")


# ---- wallpapers ------------------------------------------------------------------------------------------------

def cmd_wallpapers(tv, args):
    word, rest = (args[0], args[1:]) if args else ("list", [])
    names = {"search": wall_search, "board": wall_board, "drop": wall_drop, "pick": wall_pick, "add": wall_add,
             "list": wall_list, "remove": wall_remove}
    if word not in names:
        raise usage("wallpapers takes " + ", ".join(names) + ".")
    return names[word](tv, rest)


def pictures(job):
    """The part that needs Pillow runs in the kit's own venv: this same file, with a job on its input."""
    done = subprocess.run([venv_python(), "-I", str(Path(__file__).resolve()), "--pictures"], text=True,
                          input=json.dumps(job), capture_output=True, encoding="utf-8")
    if done.returncode:
        raise Stop(done.stderr.strip() or "The pictures could not be made.")
    return json.loads(done.stdout)


def candidates(tv):
    return read(tv.dir / "candidates.json", {"next": 1, "items": []})


def numbers(kept, args):
    wanted = [int(word) for word in " ".join(args).replace(",", " ").split() if word.isdigit()]
    known = {item["number"]: item for item in kept["items"]}
    missing = [str(number) for number in wanted if number not in known]
    if not wanted or missing:
        raise usage("No such number on the board: " + (", ".join(missing) or "none given"))
    return [known[number] for number in wanted]


def wall_search(tv, args):
    per = 4
    if "--per" in args:
        at = args.index("--per")
        if at + 1 >= len(args) or not args[at + 1].isdigit():
            raise usage("--per takes a number.")
        per = min(8, int(args[at + 1]))
        args = args[:at] + args[at + 2:]
    if not args or not all("=" in word for word in args):
        raise usage('search takes <label>=<query>, e.g. search \'Dune="Dune (movie)"\'')
    kept = candidates(tv)
    seen = {item["id"] for item in kept["items"]}
    cache = tv.dir / "candidates"
    cache.mkdir(exist_ok=True)
    empty = []
    for word in args:
        label, query = word.split("=", 1)
        # General and anime, safe pictures only, at least as large as the TV.
        url = "https://wallhaven.cc/api/v1/search?" + urllib.parse.urlencode(dict(
            q=query, categories="110", purity="100", atleast="1920x1080", ratios="16x9", sorting="favorites",
            order="desc"))
        found = 0
        for item in json.loads(fetch(url))["data"]:
            if found == per:
                break
            if item["id"] in seen or not re.fullmatch(r"\w+", item["id"]):
                continue
            try:
                thumb = fetch(item["thumbs"]["original"])
            except OSError:
                continue
            if len(thumb) < 1500:
                continue
            (cache / (item["id"] + ".thumb")).write_bytes(thumb)
            seen.add(item["id"])
            kept["items"].append({"number": kept["next"], "label": label.strip(), "id": item["id"], "path": item["path"],
                                  "page": item["url"], "size": item["resolution"]})
            kept["next"] += 1
            found += 1
        if not found:
            empty.append(label)
        time.sleep(1.4)   # the site allows 45 searches a minute
    write(tv.dir / "candidates.json", kept)
    if empty:
        print("Nothing found for:", ", ".join(empty), "- try another query.")
    return wall_board(tv, [])


def wall_board(tv, args):
    kept = candidates(tv)
    if not kept["items"]:
        raise Stop("No candidates yet: wallpapers search <label>=<query>", 2)
    boards = tv.dir / "boards"
    boards.mkdir(exist_ok=True)
    for old in boards.glob("board-*.jpg"):
        old.unlink()
    for at in range(0, len(kept["items"]), 24):
        page = kept["items"][at:at + 24]
        out = boards / ("board-%d.jpg" % (at // 24 + 1))
        pictures({"do": "board", "out": str(out), "font": str(UPSTREAM / "launcher/app/src/main/res/font/rubik.ttf"),
                  "items": [[item["number"], item["label"], str(tv.dir / "candidates" / (item["id"] + ".thumb"))]
                            for item in page]})
        print("Board:", out)
    for item in kept["items"]:
        print(item["number"], item["label"], item["size"], item["page"])


def wall_drop(tv, args):
    kept = candidates(tv)
    gone = {item["number"] for item in numbers(kept, args)}
    kept["items"] = [item for item in kept["items"] if item["number"] not in gone]
    write(tv.dir / "candidates.json", kept)
    return wall_board(tv, []) if kept["items"] else None


def free_name(folder, label):
    stem = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-") or "picture"
    name, more = stem, 2
    while (folder / (name + ".jpg")).exists():
        name, more = "%s-%d" % (stem, more), more + 1
    return folder / (name + ".jpg")


def wall_pick(tv, args):
    folder, credits = tv.dir / "wallpapers", read(tv.dir / "credits.json", {})
    for item in numbers(candidates(tv), args):
        if any(entry == item["page"] for entry in credits.values()):
            print(item["number"], "is in the collection already")
            continue
        source = tv.dir / "candidates" / (item["id"] + ".full")
        if not source.exists():
            source.write_bytes(fetch(item["path"], 90))
        out = free_name(folder, item["label"])
        pictures({"do": "fit", "source": str(source), "out": str(out)})
        credits[out.name] = item["page"]
        write(tv.dir / "credits.json", credits)
        print(item["number"], "->", out.name)
    print(len(list(folder.glob("*.jpg"))), "wallpapers (send them with `apply`)")


def wall_add(tv, args):
    if not 1 <= len(args) <= 2 or not Path(args[0]).is_file():
        raise usage("wallpapers add takes a picture file, and a name if you like.")
    out = free_name(tv.dir / "wallpapers", args[1] if len(args) == 2 else Path(args[0]).stem)
    pictures({"do": "fit", "source": str(Path(args[0]).resolve()), "out": str(out)})
    print("->", out.name, "(send it with `apply`)")


def wall_list(tv, args):
    for path in sorted((tv.dir / "wallpapers").glob("*.jpg")):
        print(path.name)


def wall_remove(tv, args):
    folder, credits = tv.dir / "wallpapers", read(tv.dir / "credits.json", {})
    paths = [folder / (Path(word).stem + ".jpg") for word in args]
    missing = [path.name for path in paths if not path.exists()]
    if not paths or missing:
        raise usage("Not in the collection: " + (", ".join(missing) or "no name given"))
    for path in paths:
        path.unlink()
        credits.pop(path.name, None)
    write(tv.dir / "credits.json", credits)
    print(len(list(folder.glob("*.jpg"))), "wallpapers left (send the change with `apply`)")


def visual_order(text):
    """Hebrew for a renderer that only draws left to right: the runs of other letters and digits keep their order."""
    if not re.search("[\u0590-\u05ff]", text):
        return text
    return re.sub(r"[A-Za-z0-9][A-Za-z0-9 .:'-]*[A-Za-z0-9]|[A-Za-z0-9]", lambda run: run.group()[::-1], text)[::-1]


def pictures_main():
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    job = json.load(sys.stdin)
    if job["do"] == "fit":
        with Image.open(job["source"]) as image:
            small = image.size[0] < 1920 or image.size[1] < 1080
            ImageOps.fit(ImageOps.exif_transpose(image).convert("RGB"), (1920, 1080),
                         Image.Resampling.LANCZOS).save(job["out"], quality=88)
        json.dump({"small": small}, sys.stdout)
        return
    columns, wide, high, bar, gap = 4, 560, 315, 34, 8
    font, large = ImageFont.truetype(job["font"], 22), ImageFont.truetype(job["font"], 28)
    rows = -(-len(job["items"]) // columns)
    sheet = Image.new("RGB", (columns * (wide + gap), rows * (high + bar + gap)), (22, 22, 26))
    for at, (number, label, path) in enumerate(job["items"]):
        x, y = (at % columns) * (wide + gap), (at // columns) * (high + bar + gap)
        with Image.open(path) as image:
            tile = ImageOps.fit(image.convert("RGB"), (wide, high), Image.Resampling.LANCZOS)
        # What Home covers: the dock with its tiles, and the clock.
        draw = ImageDraw.Draw(tile, "RGBA")
        draw.rounded_rectangle((36, 203, 524, 276), 12, (0, 0, 0, 95))
        for slot, colour in enumerate(((20, 32, 44), (29, 29, 37), (244, 244, 244), (255, 255, 255))):
            draw.rounded_rectangle((48 + slot * 121, 211, 151 + slot * 121, 268), 8, colour)
        draw.text((wide - 14, 14), "20:15", (255, 255, 255), large, anchor="ra")
        draw.rectangle((0, 0, 62, 38), (0, 0, 0, 205))
        draw.text((8, 3), str(number), (255, 226, 0), large)
        sheet.paste(tile, (x, y + bar))
        ImageDraw.Draw(sheet).text((x + 8, y + 5), visual_order(label), (255, 255, 255), font)
    sheet.save(job["out"], quality=88)
    json.dump({}, sys.stdout)


# ---- sending ---------------------------------------------------------------------------------------------------

def cmd_apply(tv, args):
    if args not in ([], ["--now"]):
        raise usage("apply takes --now or nothing.")
    config = read(tv.config, {})
    if config.get("nav_sounds") == "appletv" and not (tv.dir / "sounds/move.wav").exists():
        cmd_sounds(tv, ["appletv"])
    if config.get("wallpaper") and not list((tv.dir / "wallpapers").glob("*.jpg")):
        raise Stop("No wallpapers yet: pick some, or `set wallpaper false`.", 2)
    front = tv.front()
    if front != PACKAGE and not args:
        raise Stop("Somebody is using the TV (%s is on screen) and this restarts Home. Ask, then run "
                   "`apply --now`." % (front or "something"), 2)
    if tv.tool("bash", "tools/theme.sh", tv.dir):
        return 1
    folder = "/sdcard/Android/data/%s/files" % PACKAGE
    listed = tv.shell("ls %s/wallpapers 2>/dev/null; true" % folder).split()
    ours = [path.name for path in (tv.dir / "wallpapers").glob("*.jpg")]
    if listed and set(name for name in listed if name.endswith(".jpg")) != set(ours):
        raise Stop("The wallpapers on the TV are not the ones here; run it again.")
    crashes = tv.shell("logcat -d -b crash | grep -c %s; true" % PACKAGE)
    print("On the TV: %d wallpapers, %d countdowns. Launcher crashes in the log: %s"
          % (len(ours), len(config.get("countdowns", [])), crashes))


def cmd_shot(tv, args):
    name = args[0] if args else datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    if len(args) > 1 or not re.fullmatch(r"[\w-]+", name):
        raise usage("shot takes a short name.")
    out = tv.dir / "shots" / (name + ".png")
    out.parent.mkdir(exist_ok=True)
    status = tv.tool(venv_python(), "-I", "tools/tv.py", "--screenshot", out)
    print(out)
    return status


def cmd_run(tv, args):
    if not args:
        raise usage("run takes a command.")
    words = [venv_python(), "-I", *args] if args[0].endswith(".py") else \
        ["bash", *args] if args[0].endswith(".sh") else args
    return tv.tool(*words)


ALONE = {"setup": cmd_setup, "use": cmd_use, "tvs": cmd_tvs}
WITH_TV = {"check": cmd_check, "apps": cmd_apps, "backup": cmd_backup, "debloat": cmd_debloat, "restore": cmd_restore,
           "launcher": cmd_launcher, "stock-home": cmd_stock_home, "player": cmd_player, "dns": cmd_dns,
           "spotify-volume": cmd_spotify_volume, "sleep-timer": cmd_sleep_timer, "sounds": cmd_sounds,
           "dock": cmd_dock, "set": cmd_set, "get": cmd_get, "countdown": cmd_countdown,
           "wallpapers": cmd_wallpapers, "apply": cmd_apply, "shot": cmd_shot, "run": cmd_run}


def main(argv):
    if argv == ["--pictures"]:
        pictures_main()
        return 0
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0 if argv else 2
    name = None
    if argv[0] != "run" and "--tv" in argv or argv[0] == "--tv":
        at = argv.index("--tv")
        if at + 1 >= len(argv):
            raise usage("--tv takes a name.")
        name, argv = argv[at + 1], argv[:at] + argv[at + 2:]
    if not argv:
        raise usage("No command.")
    word, args = argv[0], argv[1:]
    if word == "add":
        return cmd_add(name, args) or 0
    if word in ALONE:
        return ALONE[word](args) or 0
    if word in WITH_TV:
        return WITH_TV[word](Tv(name), args) or 0
    raise usage("No such command: " + word)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Stop as stop:
        print(stop, file=sys.stderr)
        sys.exit(stop.status)
    except (subprocess.CalledProcessError, OSError) as failed:
        print("Failed:", failed, file=sys.stderr)
        sys.exit(1)
