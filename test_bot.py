from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock
from types import SimpleNamespace as Obj
from bot import Bot


def event(text, sender=1, chat=1):
    return Obj(message=Obj(fwd_from=None, via_bot_id=None), out=sender==1,
               sender_id=sender, chat_id=chat, is_channel=False, is_private=True,
               raw_text=text, edit=AsyncMock(), reply=AsyncMock(), client=AsyncMock(),
               get_sender=AsyncMock(return_value=Obj(bot=False,contact=True)))


class Tests(IsolatedAsyncioTestCase):
    async def test_commands(self):
        bot = Bot(1)
        for text in [".help",".alive",".ping",".id"]:
            e = event(text)
            await bot.handle(e)
            e.edit.assert_awaited_once()

    async def test_owner(self):
        bot = Bot(1)
        forwarded = event(".afk")
        forwarded.message.fwd_from = True
        for e in [event(".afk",2),event(".afk",chat=4),forwarded]:
            await bot.handle(e)
            e.edit.assert_not_awaited()
            self.assertIsNone(bot.reason)

    async def test_away(self):
        bot = Bot(1)
        await bot.handle(event(".afk Studying"))
        e = event("Hi",2,2)
        await bot.handle(e)
        await bot.handle(e)
        e.reply.assert_awaited_once()
        await bot.handle(event(".back"))
        await bot.handle(e)
        e.reply.assert_awaited_once()

    async def test_exclusions(self):
        bot = Bot(1)
        await bot.handle(event(".afk"))
        for flag in ["bot","contact","group"]:
            e = event("Hi",2,2)
            e.get_sender.return_value = Obj(bot=flag=="bot", contact=flag!="contact")
            e.is_private = flag!="group"
            await bot.handle(e)
            e.reply.assert_not_awaited()

    async def test_pause(self):
        bot=Bot(1)
        await bot.handle(event(".afk"))
        await bot.handle(event(".off"))
        self.assertIsNone(bot.reason)
        await bot.handle(event(".on",chat=2))
        e=event(".ping")
        await bot.handle(e)
        e.edit.assert_not_awaited()
        await bot.handle(event(".on"))
        await bot.handle(e)
        e.edit.assert_awaited_once()

    async def test_stop(self):
        for cmd in [".restart",".shutdown"]:
            bot=Bot(1)
            e=event(cmd,chat=2)
            await bot.handle(e)
            e.client.disconnect.assert_not_awaited()
            e=event(cmd)
            await bot.handle(e)
            e.client.disconnect.assert_awaited_once()
            self.assertEqual(bot.restart,cmd==".restart")

    async def test_examples(self):
        from plugins.tools import COMMANDS,run
        for cmd,(arg,_) in COMMANDS.items():
            if cmd==".unb64":
                arg="SGk="
            self.assertFalse(run(cmd,arg).startswith("Try "),cmd)
        self.assertEqual(run(".percent","20 150"),"30")
        self.assertTrue(run(".divide","1 0").startswith("Try "))

    async def test_alert(self):
        bot=Bot(1)
        e=event("Secret text",2,2)
        await bot.handle(e)
        e.client.send_message.assert_awaited_once()
        args=e.client.send_message.await_args.args
        self.assertEqual(args[0],"me")
        self.assertNotIn("Secret",args[1])
        e.reply.assert_not_awaited()
        await bot.handle(event(".alerts off"))
        await bot.handle(e)
        e.client.send_message.assert_awaited_once()

    async def test_mention(self):
        from telethon import types
        bot=Bot(1,username="krdric")
        e=event("👋 @KrdRic",2,-3)
        e.is_private=False
        e.is_group=True
        e.get_chat=AsyncMock(return_value=Obj(title="Study"))
        await bot.handle(e)
        e.client.send_message.assert_not_awaited()
        e.message.entities=[types.MessageEntityMention(3,7)]
        await bot.handle(e)
        e.client.send_message.assert_awaited_once()
        self.assertIn("Study",e.client.send_message.await_args.args[1])

    async def test_controls(self):
        bot=Bot(1)
        for text in [".ai secret",".bio public | test",".preview on",".alerts off"]:
            await bot.handle(event(text,chat=3))
        self.assertFalse(bot.settings)
        await bot.handle(event(".preview on"))
        e=event("hello",2,2)
        await bot.handle(e)
        self.assertIn("hello",e.client.send_message.await_args.args[1])

    async def test_media(self):
        bot=Bot(1)
        e=event(".setalive")
        e.get_reply_message=AsyncMock(return_value=Obj(id=42,photo=True,noforwards=False,ttl_period=None))
        await bot.handle(e)
        e=event(".alive")
        e.client.get_messages.return_value=Obj(photo=True,media="photo")
        await bot.handle(e)
        e.client.send_file.assert_awaited_once()

    async def test_bio(self):
        bot=Bot(1)
        e=event(".bio Morning | Night")
        await bot.handle(e)
        await bot.bio_update(e.client)
        e.client.assert_awaited_once()
        await bot.handle(event(".bio off"))
        self.assertNotIn("bio",bot.settings)

    async def test_skip_bots(self):
        bot=Bot(1)
        e=event("text",2,2)
        e.get_sender.return_value.bot=True
        await bot.handle(e)
        e.client.send_message.assert_not_awaited()

    async def test_private_control(self):
        bot=Bot(1)
        await bot.handle(event(".off"))
        e=event(".hi")
        await bot.handle(e)
        e.edit.assert_not_awaited()
        e.client.send_file.assert_not_awaited()

    async def test_flowers(self):
        from unittest.mock import patch
        from plugins.bloom import GAP
        with patch("plugins.bloom.asyncio.sleep",new_callable=AsyncMock):
            for text in [".hi",".hii",".hi 🌹",".wave",".love",".bye",".gg",".type Hello"]:
                e=event(text)
                await Bot(1).handle(e)
                e.client.send_file.assert_not_called()
                e.client.send_message.assert_not_called()
                self.assertGreater(e.edit.await_count,1)
                for call in e.edit.await_args_list:
                    self.assertNotIn("file",call.kwargs)
                if text.startswith(".hi"):
                    flower="🌹" if "🌹" in text else "🌸"
                    grid=e.edit.await_args.args[0].replace(GAP,".").replace(flower,"X")
                    self.assertEqual(grid,"X..X.XXX\nX..X..X\nXXXX..X\nX..X..X\nX..X.XXX")
    async def test_notes(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as tmp:
            b=Bot(1,Path(tmp))
            await b.handle(event(".save exam Monday"))
            b=Bot(1,Path(tmp))
            self.assertEqual(b.settings["notes"]["exam"],"Monday")
            e=event(".get exam",chat=3)
            await b.handle(e)
            e.edit.assert_not_called()
            await b.handle(event(".delnote exam"))
            self.assertEqual(b.settings["notes"],{})
    async def test_reminder(self):
        e=event(".remind 5m test")
        await Bot(1).handle(e)
        self.assertEqual(e.client.send_message.await_args.kwargs["schedule"].total_seconds(),300)
        self.assertEqual(e.client.send_message.await_args.args[0],"me")
    async def test_info(self):
        from telethon import types
        e=event(".info")
        e.get_reply_message=AsyncMock(return_value=Obj(sender_id=12,get_sender=AsyncMock(return_value=types.User(id=12,first_name="Ben"))))
        await Bot(1).handle(e)
        self.assertIn("Ben",e.edit.await_args.args[0])

    async def test_shayari(self):
        from plugins.shayari import POEMS,GROUPS
        self.assertEqual(len(set(POEMS)),120)
        self.assertTrue(all(len(p.splitlines())==2 for p in POEMS))
        b=Bot(1)
        e=event(".shayari")
        for mood,ids in {"":list(range(120)),**GROUPS}.items():
            self.assertEqual(len(ids),20 if mood else 120)
            e.raw_text=".shayari "+mood
            seen=set()
            for _ in ids:
                await b.handle(e)
                seen.add(e.edit.await_args.args[0])
            self.assertEqual(seen,{POEMS[i] for i in ids})
        e.client.send_message.assert_not_called()

    async def test_poetry_restart(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as tmp:
            for cmd in [".shayari"]*4:
                await Bot(1,Path(tmp)).handle(event(cmd))
            self.assertEqual(len(set(Bot(1,Path(tmp)).settings["poetry"]["all"])),4)

    async def test_gali(self):
        from plugins.shayari import LINES
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            e=event(".gali")
            seen=[]
            for i in range(26):
                await Bot(1,Path(tmp)).handle(e)
                seen.append(e.edit.await_args.args[0])
            self.assertEqual(len(set(seen[:25])),25)
            self.assertEqual(set(seen),set(LINES))
            self.assertNotEqual(seen[-1],seen[-2])
            e.client.send_message.assert_not_called()
            e.reply.assert_not_called()

    async def test_removed_shortcut(self):
        for text in (".sh",".sh love"):
            e=event(text)
            await Bot(1).handle(e)
            e.edit.assert_not_called()
        e=event(".shayari help")
        await Bot(1).handle(e)
        self.assertIn(".shayari love",e.edit.await_args.args[0])
        e=event(".gali",2,2)
        await Bot(1).handle(e)
        e.edit.assert_not_called()
