from pathlib import Path
import random

POEMS = []
GROUPS = {}
for line in Path(__file__).with_name("sher.txt").read_text(encoding="utf-8").splitlines():
    if line.startswith("["):
        category=line[1:-1]
        GROUPS[category]=[]
    elif line:
        GROUPS[category].append(len(POEMS))
        POEMS.append(line.replace("|","\n"))

ALL=list(range(len(POEMS)))
MENU=f"🌸 {len(POEMS)} Shayari\n.shayari  •  random\n"+"\n".join(f".shayari {m}  ·  {len(ids)}" for m,ids in GROUPS.items())
ALIASES={"romantic":"love","pyar":"love","dard":"sad","friendship":"dosti","life":"zindagi","random":"all","":"all"}

LINES = Path(__file__).with_name("gali.txt").read_text(encoding="utf-8").splitlines()

async def gali(bot,event,arg):
    if arg:
        await event.edit("Use .gali for one random roast.",parse_mode=None)
        return
    await draw_line(bot,event,"gali","all",LINES, list(range(len(LINES))))

async def recite(bot,event,arg):
    mood=arg.strip().casefold()
    mood=ALIASES.get(mood,mood)
    pool=ALL if mood=="all" else GROUPS.get(mood)
    if not pool:
        await event.edit(MENU,parse_mode=None)
        return
    await draw_line(bot,event,"poetry",mood,POEMS,pool)

async def draw_line(bot,event,collection,mood,lines,pool):
    async with bot.poetry_lock:
        state=bot.settings.setdefault(collection,{})
        used=state.get(mood,[])
        available=[i for i in pool if i not in used]
        if not available:
            available=pool
            used=[]
        pick=random.choice([i for i in available if i!=state.get("last")] or available)
        await event.edit(lines[pick],parse_mode=None,link_preview=False)
        state[mood]=used+[pick]
        state["last"]=pick
        bot.save()
