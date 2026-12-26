"""python3 -m unittest discover tests  (no TV and no network needed)"""
import contextlib
import datetime
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills/cleanyourtv-dirazur"
HOME = tempfile.TemporaryDirectory()
os.environ["DIRAZUR_TV_HOME"] = HOME.name
spec = importlib.util.spec_from_file_location("kit", SKILL / "scripts/kit.py")
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)


def run(*words):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        status = kit.main(list(words))
    return status, out.getvalue()


class Package(unittest.TestCase):
    def test_the_apks_are_the_ones_named(self):
        pin = json.loads((SKILL / "launcher/upstream.json").read_text())
        for name, key in (("launcher-dirazur.apk", "apk_sha256"), ("sleep-timer.apk", "sleep_timer_sha256")):
            self.assertEqual(hashlib.sha256((SKILL / "launcher" / name).read_bytes()).hexdigest(), pin[key])
        self.assertRegex(pin["commit"], r"^[0-9a-f]{40}$")

    def test_both_agents_find_the_skill(self):
        for folder in (".claude", ".agents"):
            self.assertTrue((ROOT / folder / "skills/cleanyourtv-dirazur/SKILL.md").is_file())
        head = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
        self.assertIn("name: cleanyourtv-dirazur\n", head)
        self.assertLessEqual(len(re.search(r"description: (.*)", head)[1]), 1024)

    def test_links_and_commands_in_the_docs_exist(self):
        for path in [*ROOT.glob("*.md"), *SKILL.rglob("*.md")]:
            text = path.read_text(encoding="utf-8")
            for link in re.findall(r"\]\((?!http)([^)#]+)\)", text):
                self.assertTrue((path.parent / link).exists(), (path.name, link))
            for word in re.findall(r"`kit ([a-z][a-z-]*)", text):
                self.assertTrue(word in kit.ALONE or word in kit.WITH_TV or word == "add", (path.name, word))

    def test_nothing_private_or_not_ours_is_in_git(self):
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-co", "--exclude-standard"], capture_output=True,
                                text=True, check=True).stdout.splitlines()
        for name in listed:
            if name.startswith("docs/"):   # the README's own pictures, made with free wallpapers (NOTICE.md)
                continue
            self.assertFalse(re.search(r"\.(jpg|jpeg|png|webp|wav|thumb|full|pem)$|adbkey", name), name)
            data = (ROOT / name).read_bytes() if (ROOT / name).is_file() else b""
            if name.endswith(".apk"):
                continue
            for found in re.findall(rb"\b(?:192\.168|10\.\d+|172\.(?:1[6-9]|2\d|3[01]))\.\d+\.\d+\b|/Users/\w+|[\w.]+@gmail", data):
                self.fail((name, found))
        self.assertNotIn("nav_appletv", (SKILL / "launcher/dirazur.patch").read_text(encoding="utf-8"))


class Settings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run("add", "den", "tv.example")

    def config(self):
        return json.loads((Path(HOME.name) / "tvs/den/config.json").read_text(encoding="utf-8"))

    def test_a_new_tv_starts_with_the_defaults_and_no_countdowns(self):
        run("add", "attic", "tv.example")
        fresh = json.loads((Path(HOME.name) / "tvs/attic/config.json").read_text())
        self.assertEqual(fresh["countdowns"], [])
        self.assertEqual((fresh["wallpaper_rotation_minutes"], fresh["wallpaper_order"]), (5, "shuffle"))
        run("use", "den")

    def test_countdowns_are_sorted_replaced_and_checked(self):
        year = datetime.date.today().year + 1
        run("countdown", "clear")
        run("countdown", "add", "%d-06-18" % year, "סרט")
        run("countdown", "add", "%d-02-03" % year, "A = 2")
        run("countdown", "add", "%d-05-01" % year, "סרט")
        self.assertEqual(self.config()["countdowns"], ["%d-02-03=A = 2" % year, "%d-05-01=סרט" % year])
        for day in ("2020-01-01", "%d-02-30" % year, "soon"):
            with self.assertRaises(kit.Stop):
                run("countdown", "add", day, "x")
        run("countdown", "remove", "1")
        self.assertEqual(self.config()["countdowns"], ["%d-05-01=סרט" % year])

    def test_a_setting_keeps_its_json_type(self):
        run("set", "wallpaper_dim", "20")
        run("set", "hidden_apps", '["a.b"]')
        run("set", "live_tv_package", "com.tcl.tv")
        config = self.config()
        self.assertEqual((config["wallpaper_dim"], config["hidden_apps"], config["live_tv_package"]), (20, ["a.b"], "com.tcl.tv"))

    def test_mistakes_stop_with_status_two(self):
        for words in (["nope"], ["add", "Bad Name", "x"], ["add", "x", "a;b"], ["--tv", "nobody", "get"], ["countdown", "remove", "99"]):
            with self.assertRaises(kit.Stop) as stopped:
                run(*words)
            self.assertEqual(stopped.exception.status, 2, words)

    def test_hebrew_labels_on_the_board(self):
        self.assertEqual(kit.visual_order("Dune"), "Dune")
        self.assertEqual(kit.visual_order("חולית Dune 2"), "Dune 2 תילוח")


if __name__ == "__main__":
    unittest.main()
