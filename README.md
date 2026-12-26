# CleanYourTV, Dirazur's version

<div dir="rtl">

ערכה שמנקה טלוויזיית Android ושמה עליה מסך בית נקי, מהיר ואישי. סוכן AI עושה את העבודה (Claude Code או Codex), ואתם רק עם השלט.
בנויה על [CleanYourTV](https://github.com/Gathin23/cleanyourtv) של Gathin.

## מה יש בפנים

| | |
|---|---|
| 🎬 **רקעים שאתם אוהבים** | סרטים, סדרות, משחקים, נופים. מתחלפים כל 5 דקות בערבוב, וכל אחד מקבל תור לפני שמשהו חוזר. |
| ⏳ **ספירות לאחור** | כמה ימים נשארו לעונה, לסרט, להופעה או לטיסה. |
| 🎵 **נגן על מסך הבית** | עטיפה, שם השיר, הקודם, עצירה, הבא. עובד עם ספוטיפיי ו־YouTube Music. |
| 🕒 **שעון על כל המסך** | אחרי 3 דקות בלי שלט, על רקע אחר מזה שבמסך הבית. |
| ✨ **זוהר בצבע האפליקציה** | האפליקציה שבוחרים זוהרת בצבע שלה, על פס זכוכית. |
| 🔊 **צלילי ניווט** | בסגנון Apple TV, או רך, זכוכית ועץ. |
| 🧹 **ניקוי אמיתי** | פרסומות, מעקב ואפליקציות מיותרות. שום דבר לא נמחק, והכול אפשר להחזיר. |
| 🛡️ **פחות פרסומות באפליקציות** | בעזרת DNS חוסם. לא חוסם ב־YouTube. |
| 🔉 **בלי קפיצות ווליום** | תיקון לטלוויזיות שספוטיפיי משנה בהן את העוצמה לבד. |
| 😴 **טיימר שינה** | עוד אריח במסך הבית. |

## החלק הכי כיפי: בוחרים מלוח

לקראת הסוף הסוכן שואל מה אתם אוהבים ולמה אתם מחכים. הוא בודק תאריכים, מחפש רקעים, ומראה אותם ממוספרים, עם האפליקציות והשעון במקום, כדי לראות איך זה ייראה באמת. אתם עונים "3, 5, 8".

</div>

![לוח רקעים ממוספר לבחירה](docs/board.jpg)

<div dir="rtl">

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

The picture above is the board the agent makes: numbered wallpapers with the app tiles and clock drawn in place, so you see
what each would look like. You answer with numbers.

Run the command above, start a new session and ask it to "set up my TV". For Android TV and Google TV from Android 8 on.
Tried on one real TV so far, a TCL BeyondTV with Android 9, from a Mac.

- What the agent follows: [SKILL.md](skills/cleanyourtv-dirazur/SKILL.md)
- Each upgrade and its settings: [upgrades.md](skills/cleanyourtv-dirazur/references/upgrades.md)
- Changing the launcher: [build.md](skills/cleanyourtv-dirazur/references/build.md)
- Whose work this stands on: [NOTICE.md](NOTICE.md). MIT licence.
