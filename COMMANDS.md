# KRD-RIC command guide
Send .shayari to edit your own command into a random two-line poem. .shayari help lists six moods. The mixed pool and each mood have separate shuffled cycles across all chats, saved locally between restarts. Mixing modes can repeat a poem. The bot does not schedule or auto-send poetry.
 
Send .hi or .hii to draw HI with six flower emoji edits in the original message. .hi 🌹 changes the flower. .love draws a heart. No clips, files or new messages for effects. .stop interrupts the current effect in its chat. Letter spacing and visible steps depend on Telegram, fonts, edit limits and network speed.

.help bloom shows the new commands. Reply with .info for sender name, username when present and ID, or .count for word and character counts. .chatinfo gives the chat title and ID. .admins lists up to 20 visible admins. .uptime gives elapsed time.

Only use notes and reminders in Saved Messages. .save exam Monday creates or replaces the exam note. .get exam reads it, .notes lists names and .delnote exam deletes the local copy. Notes are plain text under ~/.krd-ric, and messages may remain in Telegram. Avoid storing secrets. .remind 15m Study schedules a Telegram reminder in Saved Messages. Use m, h or d.

## Roasts

.gali edits your command into one of 25 explicit Hinglish jokes in the current chat. Try it in Saved Messages first. It has its own shuffle history.

## Check your alerts

Send .alerts test to Saved Messages. Then have another account send a DM and mention your @username in a group. Default alerts are separate Saved Messages, not incoming push notifications. Human DMs and Telegram group mentions (including some replies marked as mentions) are supported. Bots, your own messages and Telegram service ID 777000 are skipped. No secret chats. Alerts run while connected. Missed events and flood-limited delivery are not guaranteed.

- .alerts on / dm / tags / off / status selects both, one type, neither or shows settings.
- .preview on copies the first 125 characters when eligible. Leave off for privacy. Alerts are cloud messages and remain until deleted. Push previews can appear on your lock screen.
- Optional separate incoming chat: create your own bot with @BotFather /newbot and press Start in its private chat. In a second Termux session run python3 ~/KRD-RIC-UserBot/configure.py and enter that bot token privately. Leave the second prompt blank to skip AI. Send .alerts test again. Check Telegram notification settings for that bot. Failed push falls back to Saved Messages. Use DELETE at the token prompt to switch back.
- .afk Busy sends one reply per saved contact until .back. Disabled by default. Alerts alone never reply to the sender.
- .off pauses ordinary commands, alerts and bio updates until .on or restart. .restart resets AFK and pause. .shutdown stops the worker. Saved preferences survive restart.

## Commands

Type .help and .help tools. Ordinary commands edit your message where you send it. Use Saved Messages for controls.

- Reply to your own photo or video in Saved Messages with .setalive. Keep that media there. Running .alive shares it in the current chat. .clearalive resets to text.
- .hi, .wave and .type Hello edit the command in short frames. Run one animation at a time.
- Reply to a normal photo with .sticker for a static WebP sticker. No pack is created.
- Reply to the relevant group message with .pin or .unpin. In supergroups .mute10 temporarily restricts another non-admin member. .unmute skips complex restrictions. Check group permissions manually if needed. Admin privileges required.
- .bio Coding | Sleeping changes your public bio immediately, then switches at 06:00 and 18:00 IST while online. Each part up to 60 characters. Save your old bio first. .bio off stops updates and leaves the current bio.
- Optional AI: run python3 ~/KRD-RIC-UserBot/configure.py, skip the first prompt and enter your own OpenAI API key at the second. .ai question in Saved Messages sends only the explicit question to OpenAI. Each request is independent and may cost money. Default model gpt-5.4-mini, configurable via OPENAI_MODEL. No incoming chats are sent to AI.
- Configuration values are local files, not encrypted. Protect the device and keep OTPs, keys and session files private.

