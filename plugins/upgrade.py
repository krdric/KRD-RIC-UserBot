from plugins.shayari import recite, gali
from plugins.bloom import run_bloom
import asyncio
import io
import json
import os
import re
import time
import urllib.request
from datetime import datetime, timezone, timedelta
from telethon import types, functions, errors, utils

MENU = """✦  KRD-RIC   /   Bloom
━━━━━━━━━━━━━━
📬  Private controls · Saved Messages
.alerts on | off | dm | tags | test
.preview on | off   ·   .afk reason   .back
.setalive (reply to photo/video)   .clearalive
.bio Day text | Night text   .bio off
.ai question   ·   .off   .on   .restart   .shutdown

📝 .shayari   .shayari love   .shayari help
🌶 .gali   ·   Random roast
⚡  Chat tools
.alive   .ping   .id   .type hello
🌸 .hi   .hii   .hi 🌹   .love   .wave   .bye   .gg   .stop
.info   .chatinfo   .admins   .count   .uptime
.help bloom  ·  Notes, reminders and effects
.sticker (reply to photo)   .help tools

🛡  Group admins · reply to a message
.pin   .unpin   .mute10   .unmute
━━━━━━━━━━━━━━
.alerts status   ·   .help tools for 50 more"""
IST=timezone(timedelta(hours=5,minutes=30))


def post(url,body,headers=None):
    req=urllib.request.Request(url,json.dumps(body).encode(),
        {"Content-Type":"application/json",**(headers or {})})
    with urllib.request.urlopen(req,timeout=24) as response:
        return json.load(response)


def convert(raw):
    from PIL import Image,ImageOps
    with Image.open(io.BytesIO(raw)) as src:
        if src.width*src.height>20000000:
            raise ValueError
        img=ImageOps.contain(ImageOps.exif_transpose(src).convert("RGBA"),(512,512))
        out=io.BytesIO()
        out.name="krd.webp"
        img.save(out,"WEBP",quality=82)
        out.seek(0)
        return out


class Upgrade:
    def __init__(self,home=None,username=None):
        self.home=home
        self.username=username
        self.settings={}
        if home and (home/"v2.json").exists():
            self.settings=json.loads((home/"v2.json").read_text())
        self.effects={}
        self.last_ai=0
        self.bio_last=None
        self.lock=asyncio.Lock()
        self.poetry_lock=asyncio.Lock()

    def save(self):
        if self.home:
            temp=self.home/"v2.tmp"
            temp.write_text(json.dumps(self.settings))
            temp.replace(self.home/"v2.json")

    def key(self,name):
        path=self.home/name if self.home else None
        return path.read_text().strip() if path and path.exists() else os.getenv(name,"")

    def tagged(self,e):
        for ent in getattr(e.message,"entities",None) or []:
            if isinstance(ent,types.MessageEntityMentionName) and ent.user_id==self.owner:
                return True
            if isinstance(ent,types.MessageEntityMention) and self.username:
                value=utils.get_inner_text(e.raw_text,[ent])[0]
                if value.casefold()=="@"+self.username.casefold():
                    return True
        return bool(getattr(e.message,"mentioned",False))

    async def deliver(self,client,text):
        token=self.key("ALERT_TOKEN")
        if token and re.fullmatch(r"[0-9]+:[a-zA-Z0-9_-]+",token):
            try:
                result=await asyncio.to_thread(post,"https://api.telegram.org/bot"+token+"/sendMessage",
                    {"chat_id":self.owner,"text":text,"link_preview_options":{"is_disabled":True}})
                if result.get("ok"):
                    return
            except Exception:
                pass
            text="Push failed • "+text
        await client.send_message("me",text,parse_mode=None,link_preview=False)

    async def notify(self,e):
        mode=self.settings.get("alerts","on")
        if mode=="off" or e.sender_id in (None,self.owner,777000):
            return
        if e.is_private:
            if mode=="tags":
                return
            kind="💬 DM"
        elif getattr(e,"is_group",False) and mode!="dm" and self.tagged(e):
            kind="🔔 Tag / reply"
        else:
            return
        sender=await e.get_sender()
        if not sender or getattr(sender,"bot",False):
            return
        name=utils.get_display_name(sender) if isinstance(sender,(types.User,types.Channel)) else ""
        name=" ".join(name.split())[:70] or str(e.sender_id)
        text=f"{kind}  ·  {name}"
        if not e.is_private:
            chat=await e.get_chat()
            text+="\n"+" ".join(chat.title.split())[:85]
            if e.is_channel:
                text+=f"\nhttps://t.me/c/{utils.resolve_id(e.chat_id)[0]}/{e.id}"
        elif getattr(sender,"username",None):
            text+="\n@"+sender.username
        if self.settings.get("preview") and not getattr(e.message,"noforwards",False) and not getattr(e.message,"ttl_period",None):
            text+="\n› "+(" ".join(e.raw_text.split())[:125] or "Media")
        await self.deliver(e.client,text)

    async def bio_update(self,client):
        async with self.lock:
            pair=self.settings.get("bio")
            if not pair or not self.enabled:
                return
            value=pair[0 if 6<=datetime.now(IST).hour<18 else 1]
            if value!=self.bio_last:
                await client(functions.account.UpdateProfileRequest(about=value))
                self.bio_last=value

    async def bio_loop(self,client):
        while True:
            try:
                await self.bio_update(client)
            except errors.FloodWaitError as err:
                await asyncio.sleep(err.seconds)
            except errors.RPCError as err:
                print("Bio",type(err).__name__)
            await asyncio.sleep(60)

    async def extra(self,e,cmd,arg):
        private=e.chat_id==self.owner
        s=self.settings
        async def say(text):
            await e.edit(text,parse_mode=None,link_preview=False)
        if cmd==".gali":
            await gali(self,e,arg)
            return True
        if cmd==".shayari":
            await recite(self,e,arg)
            return True
        if await run_bloom(self,e,cmd,arg):
            return True
        if cmd==".help":
            if arg=="tools":
                return False
            await say(MENU)
        elif cmd==".alive":
            minutes,sec=divmod(int(time.monotonic()-self.started),60)
            text=f"✦ KRD-RIC  /  ONLINE\nUptime  {minutes}m {sec}s   ·   Bloom\n.help  ·  Commands"
            if s.get("media"):
                msg=await e.client.get_messages("me",ids=s["media"])
                if msg and (msg.photo or msg.video):
                    await e.client.send_file(e.chat_id,msg.media,caption=text,parse_mode=None)
                    return True
            await say(text)
        elif cmd==".sticker":
            msg=await e.get_reply_message()
            if not msg or not msg.photo or msg.file.size>10000000 or msg.ttl_period or msg.noforwards:
                await say("Reply to a regular Telegram photo under 10 MB.")
            else:
                try:
                    data=await msg.download_media(bytes)
                    sticker=await asyncio.to_thread(convert,data)
                except ImportError:
                    await say("Termux: pkg install python-pillow")
                    return True
                except (OSError,ValueError):
                    await say("Try a smaller photo.")
                    return True
                await e.client.send_file(e.chat_id,sticker,force_document=True,
                    attributes=[types.DocumentAttributeSticker("✨",types.InputStickerSetEmpty())])
        elif cmd in (".pin",".unpin",".mute10",".unmute") and getattr(e,"is_group",False):
            msg=await e.get_reply_message()
            if not msg or msg.chat_id!=e.chat_id:
                await say("Reply to a message in this group.")
            elif cmd==".pin":
                await e.client.pin_message(e.chat_id,msg.id,notify=False)
                await say("Pinned")
            elif cmd==".unpin":
                await e.client.unpin_message(e.chat_id,msg.id)
                await say("Unpinned")
            elif not e.is_channel or not msg.sender_id or msg.sender_id<=0 or msg.sender_id==self.owner:
                await say("Reply to another member in a supergroup.")
            else:
                who=await msg.get_sender()
                rights=await e.client.get_permissions(e.chat_id,who)
                if rights.is_admin or rights.is_creator:
                    await say("Admin skipped")
                elif cmd==".mute10":
                    if getattr(rights.participant,"banned_rights",None):
                        await say("Already restricted. Check group settings.")
                    else:
                        await e.client.edit_permissions(e.chat_id,who,send_messages=False,until_date=timedelta(minutes=10))
                        await say("Muted for 10 minutes")
                else:
                    restricted=getattr(rights.participant,"banned_rights",None)
                    if not restricted or not restricted.send_messages or any(v for k,v in restricted.to_dict().items() if k not in ("_","send_messages","until_date")):
                        await say("Check group permissions manually to preserve other restrictions.")
                    else:
                        await e.client.edit_permissions(e.chat_id,who,send_messages=True)
                        await say("Unmuted")
        elif not private:
            return False
        elif cmd in (".alerts",".preview"):
            key=cmd[1:]
            if cmd==".alerts" and arg=="test":
                await self.deliver(e.client,"🔔 KRD-RIC • Test alert")
                return True
            if arg in (("on","off","dm","tags") if key=="alerts" else ("on","off")):
                s[key]=arg if key=="alerts" else arg=="on"
                self.save()
            await say("Alerts • "+s.get("alerts","on")+"   Preview • "+("on" if s.get("preview") else "off"))
        elif cmd==".setalive":
            msg=await e.get_reply_message()
            if msg and (msg.photo or msg.video) and not msg.noforwards and not msg.ttl_period:
                s["media"]=msg.id
                self.save()
                await say("Saved. .alive will share this media in the chat where you run it.")
            else:
                await say("Reply to a photo/video in Saved Messages.")
        elif cmd==".clearalive":
            s.pop("media",None)
            self.save()
            await say("Text mode")
        elif cmd==".bio":
            pair=[x.strip() for x in arg.split("|")]
            if arg=="off":
                s.pop("bio",None)
                self.save()
                self.bio_last=None
                await say("Auto bio off. Current bio retained.")
            elif len(pair)==2 and all(0<len(x)<=60 for x in pair):
                s["bio"]=pair
                await self.bio_update(e.client)
                self.save()
                await say("Day/night bio enabled • 06:00 and 18:00 IST")
            else:
                await say("Use .bio Day text | Night text (60 chars each)")
        elif cmd==".ai":
            key=self.key("OPENAI_API_KEY")
            if not key or not arg:
                await say("Set API key in Termux with python configure.py, then .ai question")
            elif time.monotonic()-self.last_ai<6:
                await say("Wait 6 seconds.")
            else:
                self.last_ai=time.monotonic()
                try:
                    data=await asyncio.to_thread(post,"https://api.openai.com/v1/responses",
                        {"model":os.getenv("OPENAI_MODEL","gpt-5.4-mini"),"input":arg,"store":False,"max_output_tokens":600},
                        {"Authorization":"Bearer "+key})
                    text="\n".join(part["text"] for item in data["output"] for part in item.get("content",[]) if part.get("type")=="output_text")
                except Exception:
                    text="AI unavailable. Check key, network, model and billing."
                await say("✦ AI\n"+(text[:1800] or "No text returned"))
        else:
            return False
        return True
