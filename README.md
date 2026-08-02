# 🗣 English Learning Bot (Telegram)

A Telegram bot that helps people learn English, understands **any language**,
and translates it to English (and back). No paid AI API needed — it uses
free translation/detection libraries.

## Features
- Auto-detects the language of any message you send and translates it to English.
- `/translate <text>` — translate text to English.
- `/to <lang_code> <text>` — translate English into another language (e.g. `/to fr Good morning`).
- `/learn` — sends a random English vocabulary word with meaning + example.
- `/quiz` — a quick multiple-choice vocabulary quiz with tappable buttons.
- `/help` — shows all commands.

## 1. Create your bot & get a token
1. Open Telegram and message **@BotFather**.
2. Send `/newbot` and follow the prompts (choose a name and a username ending in `bot`).
3. BotFather will give you a token that looks like:
   `123456789:AAExampleTokenTextHere`
4. Keep this token secret — it fully controls your bot.

## 2. Install dependencies
Make sure you have Python 3.9+ installed, then run:

```bash
pip install -r requirements.txt
```

## 3. Set your token
**Option A — environment variable (recommended):**
```bash
export TELEGRAM_BOT_TOKEN="123456789:AAExampleTokenTextHere"   # Mac/Linux
set TELEGRAM_BOT_TOKEN="123456789:AAExampleTokenTextHere"      # Windows (cmd)
```

**Option B — edit the file directly:**
Open `bot.py` and replace:
```python
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "PASTE_YOUR_TOKEN_HERE")
```
with your token in place of `PASTE_YOUR_TOKEN_HERE`.

## 4. Run the bot
```bash
python bot.py
```
Leave this running — while it's active, open Telegram, find your bot by its
username, and send `/start`.

## 5. Keeping it running 24/7 (optional)
Running it on your own computer only works while your computer is on. To keep
it running all the time, deploy it to a free/cheap host such as:
- **Railway.app** or **Render.com** (upload these 3 files, set `TELEGRAM_BOT_TOKEN`
  as an environment variable in their dashboard, set the start command to
  `python bot.py`)
- A small VPS (e.g. via `screen` or a `systemd` service so it restarts automatically)

## Customizing
- Add more words to the `VOCAB` list in `bot.py` to expand `/learn`.
- Add more questions to `QUIZ_BANK` to expand `/quiz`.
- Language codes for `/to` follow Google Translate codes, e.g. `es` (Spanish),
  `fr` (French), `ar` (Arabic), `zh-CN` (Chinese), `hi` (Hindi), `pt` (Portuguese), etc.

## Notes
- Translation uses `deep-translator`'s free Google Translate backend — no API
  key required, but very heavy usage could get rate-limited. For production
  scale, consider a paid translation API.
- This bot works for users typing in **any language** Telegram supports —
  it auto-detects and replies in English automatically.
