"""Owner-triggered text-only effects and chat utilities."""
import asyncio
import re
from datetime import timedelta
from telethon import types, utils, errors

# Each coordinate is a flower. Empty cells use a wide space and a thin space.
GAP = "\u3000\u2009"
H = [[(0,y) for y in range(5)], [(x,2) for x in (1,2)], [(3,y) for y in range(5)]]
I = [[(x,0) for x in (5,6,7)], [(6,y) for y in (1,2,3)], [(x,4) for x in (5,6,7)]]
HEART = [[(3,4)],[(2,3),(4,3)],[(1,2),(5,2)],[(0,1),(6,1)],[(1,0),(2,0),(4,0),(5,0),(3,1)]]
FLOWERS = ("🌸","🌹","🌻","🌷","🌺","🌼","🪷","💐")
NOTES = (".save",".get",".notes",".delnote",".remind")
EFFECTS = (".hi",".hii",".love",".wave",".bye",".gg",".type")
UTILS = (".info",".chatinfo",".admins",".count",".uptime")
GUIDE = """🌸  KRD-RIC  /  Bloom
.hi   .hii   .hi 🌹   .love   .love 🌷
.wave   .bye   .gg   .type Hello
.stop   ·   stop an effect in this chat

Reply with .info or .count
.chatinfo   .admins   .uptime

Saved Messages only
.save exam Monday at 10
.notes   .get exam   .delnote exam
.remind 15m Take a break
Time units: m, h, d  •  1 minute to 30 days
.help tools   ·   .help"""

def draw(groups,flower):
    filled=set()
    frames=[]
    for group in groups:
        filled.update(group)
        rows=[]
        for y in range(5):
            row="".join(flower if (x,y) in filled else GAP for x in range(8)).rstrip()
            rows.append(row or "\u2063")
        frames.append("\n".join(rows).rstrip("\n\u2063"))
    return frames

def frames(cmd,arg):
    if cmd in (".hi",".hii",".love"):
        if arg and arg not in FLOWERS:
            return ["Try "+cmd+" "+" ".join(FLOWERS[:1])+" or choose one of "+" ".join(FLOWERS)]
        return draw(HEART if cmd==".love" else H+I,arg or ("🌹" if cmd==".love" else "🌸"))
    if cmd==".type":
        word=" ".join(arg.split())[:100]
        if not word:
            return ["Try .type Good morning"]
        step=max(1,(len(word)+5)//6)
        return [word[:i]+"▏" for i in range(1,len(word),step)]+[word]
    return {".wave":["🌱","🌱 🌷","🌷 🌸 🌷","🌸 Hey! 🌸"],
            ".bye":["🌸🌸🌸","🌸 Bye 🌸","🌷 Bye bye 🌷","🌸 Take care!"],
            ".gg":["🌱","🌷 G","🌸 GG","🌸 GG WP 🌸"]}[cmd]

async def run_bloom(bot,e,cmd,arg):
    async def say(msg):
        await e.edit(msg,parse_mode=None,link_preview=False)
    if cmd==".help" and arg=="bloom":
        await say(GUIDE)
    elif cmd==".stop":
        bot.effects.pop(e.chat_id,None)
        await say("Stopped")
    elif cmd in EFFECTS:
        seq=frames(cmd,arg)
        if bot.effects:
            await say(seq[-1])
            return True
        ticket=object()
        bot.effects[e.chat_id]=ticket
        try:
            for i,text in enumerate(seq):
                if i:
                    await asyncio.sleep(.86)
                if not bot.enabled or bot.effects.get(e.chat_id) is not ticket:
                    break
                try:
                    await say(text)
                except errors.MessageNotModifiedError:
                    continue
        finally:
            if bot.effects.get(e.chat_id) is ticket:
                bot.effects.pop(e.chat_id,None)
    elif cmd in NOTES:
        if e.chat_id!=bot.owner:
            return True
        notes=bot.settings.setdefault("notes",{})
        key,_,body=arg.partition(" ")
        key=key.casefold()
        body=body.strip()
        if cmd==".remind":
            m=re.fullmatch(r"([1-9][0-9]{0,4})([mhd])",key)
            seconds=int(m[1])*{"m":60,"h":3600,"d":86400}[m[2]] if m else 0
            if not 60<=seconds<=2592000 or not 1<=len(body)<=500:
                await say("Try .remind 15m Take a break (1m to 30d)")
            else:
                await e.client.send_message("me","⏰ "+body,schedule=timedelta(seconds=seconds),
                                            parse_mode=None,link_preview=False)
                await say("Reminder scheduled • "+key)
        elif cmd==".notes":
            await say("📒 Notes\n"+("\n".join(sorted(notes)) or "Empty • .save exam Monday"))
        elif not re.fullmatch(r"[\w-]{1,25}",key):
            await say("Use a short note name, e.g. .save exam Monday")
        elif cmd==".save":
            if not body or len(body)>1500 or (len(notes)>=50 and key not in notes):
                await say("Use .save name text • 50 notes max, 1500 characters each")
            else:
                notes[key]=body
                bot.save()
                await say("Saved • "+key)
        elif key not in notes:
            await say("Note not found • .notes")
        elif cmd==".get":
            await say("📒 "+key+"\n"+notes[key])
        elif not body:
            del notes[key]
            bot.save()
            await say("Deleted • "+key)
    elif cmd==".uptime":
        import time
        await say("KRD-RIC • "+str(timedelta(seconds=int(time.monotonic()-bot.started))))
    elif cmd in (".info",".count"):
        msg=await e.get_reply_message()
        if not msg:
            await say("Reply to a message with "+cmd)
        elif cmd==".count":
            text=msg.raw_text or ""
            await say(f"{len(text.split())} words • {len(text)} characters")
        else:
            who=await msg.get_sender()
            name=utils.get_display_name(who) if who else ""
            handle=getattr(who,"username",None)
            await say("👤 "+(name or "Sender")+"\n"+("@"+handle+"\n" if handle else "")+f"ID • {msg.sender_id}")
    elif cmd==".chatinfo":
        chat=await e.get_chat()
        await say((utils.get_display_name(chat) or "Chat")+f"\nID • {e.chat_id}"+
                  ("\nGroup" if e.is_group else "\nPrivate"))
    elif cmd==".admins":
        if not getattr(e,"is_group",False):
            await say("Use .admins in a group")
        else:
            try:
                if e.is_channel:
                    people=await e.client.get_participants(e.chat_id,filter=types.ChannelParticipantsAdmins(),limit=20)
                else:
                    people=[p for p in await e.client.get_participants(e.chat_id)
                            if isinstance(getattr(p,"participant",None),(types.ChatParticipantCreator,types.ChatParticipantAdmin))]
                labels=[utils.get_display_name(p)[:60] or "Admin" for p in people[:20]]
                await say("Group admins • up to 20\n"+("\n".join(labels) or "None visible"))
            except errors.RPCError:
                await say("Admin list unavailable here.")
    else:
        return False
    return True
