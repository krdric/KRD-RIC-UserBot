# 🌸 KRD-RIC UserBot

**Run your own Telegram assistant on Android or Linux.** Type a command in a chat and watch your message change in place. Draw a flower greeting, save a reminder or get a private alert when someone mentions you.

[Android](#android-termux) · [Ubuntu](#ubuntu) · [Always-on VPS](#always-on-vps) · [Command guide](COMMANDS.md) · [Privacy](#privacy-and-sign-out)

| Try it | What happens |
| --- | --- |
| `.hi 🌹` | Roses spell HI over six edits in one message. |
| `.shayari love` | Your message becomes a two-line poem. The collection has 120 poems across six moods. |
| `.remind 15m Take a break` | Telegram schedules a reminder in Saved Messages. |
| `.alerts test` | Check private alert delivery. Message previews start off. |

## Before you start

- Use your own Telegram account on a device you control. Each person runs their own copy. You do not need to fork the repo, send the author your login details or use a session generator.
- Get **your own API ID and API hash** from [Telegram API development tools](https://my.telegram.org/apps). Read the [Telegram API terms](https://core.telegram.org/api/terms). Avoid spam and repeated rapid edits.
- Review the code before logging in. It can read messages and act as you. Keep one Telegram identity per OS user. A shared computer needs separate OS accounts. If an old KRD version is running, stop it with Ctrl+C first.
- On the same OS account the launcher reuses an existing KRD login automatically. Check that it belongs to you. A new device requires its own login.

## Android Termux

Install [Termux](https://f-droid.org/packages/com.termux/). Run these lines in Termux, in order.

```bash
pkg update
pkg install -y git python python-pip
cd ~
git clone https://github.com/krdric/KRD-RIC-UserBot.git
cd KRD-RIC-UserBot
bash start.sh
```

For stickers, install the optional package with `pkg install python-pillow`. Android may stop background processes. Keep Termux running. No shared storage permission is needed for Git installation.

## Ubuntu

Use a regular user account and Python 3.10 or newer. The launcher creates a separate virtual environment.

```bash
sudo apt update
sudo apt install -y git python3 python3-venv
cd ~
git clone https://github.com/krdric/KRD-RIC-UserBot.git
cd KRD-RIC-UserBot
bash start.sh
```

Optional sticker support after first start: `.venv/bin/python -m pip install Pillow` from the project folder.

## First login and test

1. Wait for the offline tests to say **OK**. To run only tests use `bash start.sh --test`.
2. On first use enter your API ID (digits only), API hash, phone with country code, Telegram login code and two-step password if prompted. Hidden fields look blank. Enter them only in your own terminal.
3. When the terminal says **KRD-RIC online**, open Telegram → Saved Messages. Send `.alive`, then `.help` and `.hi`. Do not type Telegram commands into the terminal.
4. Send `.shutdown` in Saved Messages or press Ctrl+C in the terminal to stop. To start again run `bash ~/KRD-RIC-UserBot/start.sh`.

## Always-on VPS

GitHub hosts the source. The worker needs an active device or server. For continuous use, choose a trusted Ubuntu VPS with systemd, one regular user per account and a working internet connection. The server operator could access your account session. Hosting can cost money.

Follow the Ubuntu steps on the VPS and verify `.alive`. Send `.shutdown` and wait for the terminal prompt. Then run on that VPS

```bash
cd ~/KRD-RIC-UserBot
sudo loginctl enable-linger "$USER"
bash cloud.sh
```

| Action | Command |
| --- | --- |
| Check | `systemctl --user status krd.service` |
| Restart | `systemctl --user restart krd.service` |
| Stop and disable at boot | `systemctl --user disable --now krd.service` |

A clean `.shutdown` stops the current process. An enabled service starts again at reboot. Keep the default folder name for this service.

## Update

Stop the worker. From the project folder, run `git fetch origin` and review `git diff HEAD origin/main`. If you trust the changes, run `git pull --ff-only` then `bash start.sh`. For a VPS service use `bash start.sh --test` followed by `systemctl --user restart krd.service`.

## Privacy and sign-out

Credentials, the Telethon session, settings and notes are stored in `~/.krd-ric/` outside this project. Files are local and unencrypted. Never share this directory or upload it to GitHub. Treat sessions like passwords. Stop the worker and terminate the matching session in **Telegram → Settings → Devices** to revoke access. A stopped worker still has its saved login.

Alerts default to Saved Messages for DMs and group mentions. Turn them off with `.alerts off`. Optional AI and bot notifications need separate keys. See [commands and data sharing](COMMANDS.md). The manual `.gali` command contains explicit language.

## Troubleshooting

- **Already running** — stop the previous copy before restarting.
- **Repository already exists locally** — open the existing folder and use the update steps.
- **API input invalid** — enter only the requested values. Avoid arrow keys in the API ID field.
- **No response** — confirm the terminal says online, send `.on` in Saved Messages and test `.ping`. Check the terminal for Telegram errors. Never post unredacted logs or screenshots.

Maintained by [krdric](https://github.com/krdric). Independent project built with [Telethon](https://docs.telethon.dev/).
