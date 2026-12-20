import asyncio
import os
import time
from pathlib import Path
from telethon import TelegramClient, events, functions, errors
from plugins.tools import COMMANDS, run
from getpass import getpass
import fcntl
import sys

HOME = Path.home() / ".krd-ric"
HELP = ("KRD-RIC • UserBot\n.alive  Uptime\n.ping  Telegram latency\n"
        ".id  Chat ID\n.help  Commands\nSaved Messages only\n"
        ".afk [reason]  Away replies on\n.back  Away replies off")


HELP += "\n.off  Pause and clear AFK\n.on  Resume\n.shutdown  Stop worker\n.restart  Restart worker\n\nTools (examples)\n" + "\n".join(f"{cmd} {example}".strip() for cmd,(example,_) in COMMANDS.items())

from plugins.upgrade import Upgrade

class Bot(Upgrade):
    def __init__(self, owner, home=None, username=None):
        super().__init__(home, username)
        self.owner = owner
        self.enabled = True
        self.restart = False
        self.started = time.monotonic()
        self.reason = None
        self.replied = set()

    async def handle(self, e):
        if self.enabled and not e.out:
            try:
                await self.notify(e)
            except Exception as exc:
                print("Alert error",type(exc).__name__)
        if e.message.fwd_from or e.message.via_bot_id:
            return
        if not e.out:
            if not self.enabled or not self.reason or not e.is_private or e.sender_id in self.replied:
                return
            if e.sender_id in (None, self.owner, 777000):
                return
            sender = await e.get_sender()
            if not sender or sender.bot or not sender.contact or not self.reason:
                return
            if e.sender_id not in self.replied:
                self.replied.add(e.sender_id)
                await e.reply("Auto-reply • " + self.reason, parse_mode=None, link_preview=False)
            return
        if e.sender_id != self.owner or e.is_channel and not e.is_group:
            return
        parts = e.raw_text.split(maxsplit=1)
        if not parts:
            return
        cmd = parts[0].lower()
        if cmd in (".off",".on",".shutdown",".restart"):
            if e.chat_id != self.owner or len(parts)!=1:
                return
            self.effects.clear()
            self.enabled = cmd == ".on"
            self.reason = None
            self.replied.clear()
            if cmd in (".shutdown",".restart"):
                self.restart = cmd == ".restart"
                try:
                    await e.edit("Restarting…" if self.restart else "Stopping KRD-RIC…")
                finally:
                    await e.client.disconnect()
            else:
                await e.edit("KRD-RIC online" if self.enabled else "Paused • send .on to resume")
            return
        if not self.enabled:
            return
        arg=parts[1] if len(parts)>1 else ""
        if await self.extra(e,cmd,arg):
            return
        if cmd==".help" and arg=="tools":
            await e.edit(HELP,parse_mode=None,link_preview=False)
            return
        if cmd in COMMANDS:
            result = run(cmd,parts[1] if len(parts)>1 else "")
            await e.edit(result,parse_mode=None,link_preview=False)
            return
        if len(parts) > 1 and cmd != ".afk":
            return
        if cmd == ".id":
            result = f"Chat ID = {e.chat_id}"
        elif cmd == ".ping":
            start = time.monotonic()
            await e.client(functions.updates.GetStateRequest())
            result = f"Pong • {(time.monotonic()-start)*1000:.0f} ms"
        elif cmd in (".afk", ".back") and e.chat_id == self.owner:
            self.replied.clear()
            self.reason = None
            if cmd == ".afk":
                self.reason = parts[1][:250] if len(parts)>1 else "I'm away. I'll reply later."
            result = "AFK on • " + self.reason if self.reason else "AFK off"
        else:
            return
        await e.edit(result, parse_mode=None, link_preview=False)


async def main():
    creds = HOME / "api"
    if creds.exists():
        number, secret = creds.read_text().splitlines()
    else:
        number = input("API ID > ").strip()
        secret = getpass("API hash (hidden) > ").strip()
    if not number.isdecimal() or len(secret)!=32 or any(c not in '0123456789abcdefABCDEF' for c in secret):
        raise SystemExit("Check API ID and hash.")
    client = TelegramClient(str(HOME/"account"),int(number),secret,device_model="KRD-RIC UserBot")
    def phone():
        value = input("Your phone with country code (+91...) > ").strip()
        if not value.startswith("+") or not value[1:].isdigit():
            raise SystemExit("Enter a phone number starting with +")
        return value
    try:
        await client.start(phone=phone,code_callback=lambda:getpass("Telegram code (hidden) > "))
        me = await client.get_me()
        if not me or me.bot:
            raise SystemExit("Personal Telegram account required.")
        if not creds.exists():
            creds.write_text(number+"\n"+secret+"\n")
        bot = Bot(me.id,HOME,me.username)
        @client.on(events.NewMessage())
        async def handler(event):
            try:
                await bot.handle(event)
            except errors.RPCError as exc:
                print("Telegram error", type(exc).__name__)
        print("KRD-RIC online. Send .alive in Saved Messages.")
        task=asyncio.create_task(bot.bio_loop(client))
        try:
            await client.run_until_disconnected()
        finally:
            task.cancel()
            await asyncio.gather(task,return_exceptions=True)
        return bot.restart
    finally:
        await client.disconnect()


if __name__ == "__main__":
    os.umask(0o077)
    HOME.mkdir(mode=0o700,exist_ok=True)
    with (HOME/"lock").open("a") as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit("KRD-RIC is already running")
        try:
            while asyncio.run(main()):
                pass
        except KeyboardInterrupt:
            print("Stopped")
        except errors.RPCError as exc:
            sys.exit("Telegram error: "+type(exc).__name__)
