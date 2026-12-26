# CleanYourTV, Dirazur's version

<div dir="rtl">

**הטלוויזיה שלכם, בלי הזבל ועם מה שאתם אוהבים.**

יש לכם טלוויזיה עם Android, מלאה בפרסומות ובאפליקציות שלא ביקשתם? זה מנקה אותה ושם מסך בית יפה ומהיר במקום.
לא צריך להבין במחשבים: ה־AI עושה את העבודה, ואתם עונים לו על שאלות ומאשרים עם השלט.

</div>

![מסך הבית: ארבע אפליקציות גדולות, שעון, וכמה ימים נשארו לעונה הבאה](docs/home.jpg)

<div dir="rtl">

## מה זה עושה?

- **מעיף את הזבל.** פרסומות ואפליקציות מיותרות נעלמות מהמסך. שום דבר לא נמחק, אז תמיד אפשר להחזיר.
- **שם את האפליקציות שלכם בקדמה.** ארבע גדולות, בסדר שתבחרו.
- **רקעים מהדברים שאתם אוהבים.** סרטים, סדרות, משחקים, נופים. מתחלפים לבד כל כמה דקות.
- **סופר ימים.** כמה נשאר לעונה החדשה, לסרט, להופעה או לטיסה.
- **מראה איזה שיר מתנגן,** ואפשר לעצור או להעביר שיר ישר ממסך הבית.
- **הופך לשעון יפה** כשאף אחד לא נוגע בשלט.
- **משמיע צליל קטן ונעים** כשזזים בין האפליקציות.

ואם תרצו, גם: פחות פרסומות בתוך אפליקציות (לא ב־YouTube), כיבוי אוטומטי למי שנרדם מול הטלוויזיה, ותיקון לטלוויזיות
שבהן ספוטיפיי מקפיץ את הווליום.

</div>

![השעון שמופיע כשלא נוגעים בשלט](docs/clock.jpg)

<div dir="rtl">

## זה נבנה סביבכם

לקראת הסוף ה־AI שואל: מה אתם אוהבים? למה אתם מחכים? לפי התשובות הוא מראה לכם תמונות עם מספרים, ואתם בוחרים: "3, 5, 8".
המלבנים בתמונה מראים איפה יהיו האפליקציות.

</div>

![תמונות ממוספרות לבחירה](docs/board.jpg)

<div dir="rtl">

## מה צריך?

- **טלוויזיה עם Android TV או Google TV.** למשל הרבה דגמים של TCL,‏ Xiaomi,‏ Sony ו־Philips. לא עובד על סמסונג, LG או Fire TV.
- **מחשב** שמחובר לאותו Wi-Fi של הטלוויזיה. ניסינו על Mac.
- **Claude Code או Codex** על המחשב. אלה תוכנות AI שיכולות לעשות דברים במחשב בשבילכם, ולא רק לענות.

## איך מתחילים?

פותחים את Claude Code או את Codex, ומדביקים את זה:

</div>

```text
תתקין לי את זה על הטלוויזיה ותסביר בפשטות
https://github.com/guyeinat123/cleanyourtv-dirazur
```

<div dir="rtl">

זהו. הוא יגיד לכם מה ללחוץ בשלט ומתי.

אחרי שזה מותקן, פשוט מבקשים: "תחליף רקעים", "תוסיף כמה ימים נשארו לטיסה".

## שאלות

**אפשר להתחרט?** כן. לפני שמתחילים נשמר גיבוי של ההגדרות, ואפשר לבקש "תחזיר את הטלוויזיה למה שהייתה".

**זה יהרוס לי את הטלוויזיה?** ה־AI עובד בזהירות: לא מוחק כלום, ושואל לפני שהוא מכבה משהו שאתם אולי צריכים. ובכל זאת, עד עכשיו זה
נוסה על טלוויזיה אחת, TCL BeyondTV. בדגם אחר יכולות להיות הפתעות.

**זה עולה כסף?** הערכה עצמה חינם. ל־Claude Code או ל־Codex יכול להיות שתצטרכו מנוי.

**מישהו רואה מה יש לי בטלוויזיה?** ההגדרות, הגיבוי וצילומי המסך נשמרים אצלכם במחשב ולא עולים לכאן. ה־AI שאתם משתמשים בו רואה את מה
שהוא עובד עליו, כמו בכל שיחה איתו.

</div>

---

## In English

**Your TV, without the junk and with what you love.** This cleans an Android TV of ads and apps you never asked for, and gives
it a fast, good-looking home screen: your four favourite apps, wallpapers from the films, series and games you love, how many
days are left until the things you are waiting for, the song that is playing, and a big clock when nobody touches the remote.

An AI does the work. You answer its questions and press OK on the remote. Open Claude Code or Codex on a computer on the same
Wi-Fi and paste:

```text
Install this on my TV and explain every step simply
https://github.com/guyeinat123/cleanyourtv-dirazur
```

Works with Android TV and Google TV (Android 8 or newer), not with Samsung, LG, Roku or Fire TV. Tried on one TV so far, a TCL
BeyondTV, from a Mac. Nothing is deleted, and it can all be put back.

<details>
<summary>For developers · למי שמבין בזה</summary>

- Install the skill for both agents: `git clone https://github.com/guyeinat123/cleanyourtv-dirazur.git && ./cleanyourtv-dirazur/install.sh`
  (needs git and Python 3.9 or newer).
- What the agent follows: [SKILL.md](skills/cleanyourtv-dirazur/SKILL.md)
- Each feature and its settings: [upgrades.md](skills/cleanyourtv-dirazur/references/upgrades.md)
- Changing the home screen's code: [build.md](skills/cleanyourtv-dirazur/references/build.md)

</details>

Built on [CleanYourTV](https://github.com/Gathin23/cleanyourtv) by Gathin. [Credits](NOTICE.md) · MIT licence.
