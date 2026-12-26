# For coding agents (Claude Code, Codex and others)

- **Asked to set up, clean or change a TV?** Read [skills/cleanyourtv-dirazur/SKILL.md](skills/cleanyourtv-dirazur/SKILL.md) and
  follow it. Everything goes through `python3 skills/cleanyourtv-dirazur/scripts/kit.py`. Do not edit this repository for that.
- **Given only a link to this repository?** The person wants it on their TV. Clone it to a folder that stays, run `./install.sh`, then
  follow SKILL.md from the clone. They may never have used a terminal: run everything yourself and explain in everyday words.
- **Asked to change this kit?** `scripts/kit.py` uses the Python standard library only, and must run on Python 3.9. The launcher's
  code is a patch on a pinned CleanYourTV: see
  [references/build.md](skills/cleanyourtv-dirazur/references/build.md). Run `python3 -m unittest discover tests` before you finish.
- **Never commit** a TV's address, Wi-Fi name, screenshots, backups, wallpapers, or the Kodi sound pack.
  The one exception is `docs/`: the README's pictures, with free wallpapers only (credited in NOTICE.md) and no network name in view.
- `.claude/skills` and `.agents/skills` are links to `skills/`; edit the files there.
