# CleanYourTV, Dirazur's version

<div dir="rtl">

ערכה שמנקה טלוויזיית Android ושמה עליה מסך בית נקי, מהיר ואישי. סוכן AI עושה את העבודה (Claude Code או Codex), ואתם רק עם השלט.
בנויה על [CleanYourTV](https://github.com/Gathin23/cleanyourtv) של Gathin.

## מה מקבלים

- ניקוי של פרסומות, מעקב ואפליקציות מיותרות. שום דבר לא נמחק, והכול אפשר להחזיר.
- מסך בית בפונט Rubik, עם ארבע אפליקציות גדולות וזוהר בצבע של כל אפליקציה.
- נגן קטן למה שמתנגן (ספוטיפיי, YouTube Music): עטיפה, השיר הקודם, עצירה, השיר הבא.
- ספירות לאחור לדברים שאתם מחכים להם.
- שעון גדול על רקע יפה אחרי 3 דקות בלי שלט.
- רקעים שמתחלפים בערבוב, כל אחד בתורו, בלי חזרות.
- צלילי ניווט, חסימת חלק מהפרסומות באפליקציות, תיקון לקפיצות הווליום של ספוטיפיי וטיימר שינה.

**לקראת הסוף הסוכן שואל אתכם מה אתם אוהבים ולמה אתם מחכים**, בודק תאריכים, מחפש רקעים ומראה לוח ממוספר. אתם עונים במספרים.

## איך מתחילים

1. מורידים ומחברים את הסקיל ל־Claude Code ול־Codex:

</div>

```bash
git clone https://github.com/guyeinat123/cleanyourtv-dirazur.git && ./cleanyourtv-dirazur/install.sh
```

<div dir="rtl">

2. פותחים שיחה חדשה וכותבים "תתקין את דיראזור על הטלוויזיה". ב־Codex אפשר גם `$cleanyourtv-dirazur`, וב־Claude Code `/cleanyourtv-dirazur`.
3. מאשרים על המסך של הטלוויזיה כשהסוכן מבקש.

בפעם הבאה אפשר פשוט לבקש: "תוסיף ספירה לאחור ל…", "תחליף רקעים", "תשנה את סדר האפליקציות".

**מתאים ל:** Android TV ו־Google TV מגרסה 8. נבדק בפועל על TCL BeyondTV עם Android 9; בטלוויזיות אחרות הסוכן בודק לפני כל שינוי.
**לא מתאים ל:** סמסונג, LG, Roku ו־Fire TV.
**צריך במחשב:** git ו־Python 3.9 ומעלה, על אותה רשת כמו הטלוויזיה. נבדק על Mac.

</div>

---

## In English

A kit that lets a coding agent (Claude Code or Codex) clean an Android TV and give it a fast, personal home screen: the Rubik
font, a now-playing player, countdowns, a wallpaper clock, shuffled wallpapers, navigation sounds, ad-blocking DNS, a fix for
Spotify's volume jumps and a sleep timer. Near the end the agent asks what you love and what you are waiting for, checks the
dates, and shows a numbered board of wallpapers to choose from.

Run the command above, start a new session and ask it to "set up my TV". For Android TV and Google TV from Android 8 on.
Tried on one real TV so far, a TCL BeyondTV with Android 9, from a Mac.

- What the agent follows: [SKILL.md](skills/cleanyourtv-dirazur/SKILL.md)
- Each upgrade and its settings: [upgrades.md](skills/cleanyourtv-dirazur/references/upgrades.md)
- Changing the launcher: [build.md](skills/cleanyourtv-dirazur/references/build.md)
- Whose work this stands on: [NOTICE.md](NOTICE.md). MIT licence.
