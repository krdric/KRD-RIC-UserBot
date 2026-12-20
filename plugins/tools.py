import base64
import calendar
import datetime as dt
import math
import random
import re
import string
import urllib.parse as url
from collections import Counter
from decimal import Decimal
from statistics import mean, median

COMMANDS = {}
def add(name, usage, fn):
    COMMANDS["."+name] = (usage, fn)

for name, fn in {
    "upper": str.upper, "lower": str.lower, "title": str.title,
    "reverse": lambda s:s[::-1], "swapcase": str.swapcase,
    "chars": len, "words": lambda s:len(s.split()), "lines": lambda s:len(s.splitlines()),
    "clean": lambda s:" ".join(s.split()), "sort": lambda s:" ".join(sorted(s.split(),key=str.lower)),
    "unique": lambda s:" ".join(dict.fromkeys(s.split())),
    "slug": lambda s:re.sub(r"[^\w]+","-",s.lower()).strip("-"),
    "freq": lambda s:"\n".join(f"{k} × {v}" for k,v in Counter(s.lower().split()).most_common(10)),
    "palindrome": lambda s:"Yes" if s.casefold()==s.casefold()[::-1] else "No",
    "urlencode": lambda s:url.quote(s,safe=""), "urldecode":url.unquote,
    "b64": lambda s:base64.b64encode(s.encode()).decode(),
    "unb64": lambda s:base64.b64decode(s,validate=True).decode(),
    "morse": lambda s:" ".join(MORSE.get(c,"?") for c in s.upper()),
    "initials": lambda s:"".join(w[0].upper() for w in s.split()),
    "shuffle": lambda s:" ".join(random.sample(s.split(),len(s.split()))),
    "choose": lambda s:random.choice([v.strip() for v in s.split("|") if v.strip()])
}.items():
    add(name,"tea | coffee" if name=="choose" else "text",fn)

COMMANDS[".unb64"]=("SGk=",COMMANDS[".unb64"][1])
MORSE=dict(zip(string.ascii_uppercase+string.digits,
".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.. ----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----.".split()))
MORSE[" "]="/"

def numbers(s):
    if len(s)>300 or not re.fullmatch(r"[0-9.+\s-]+",s):
        raise ValueError
    return [Decimal(v) for v in s.split()]

for name, fn in {"sum":sum,"avg":mean,"median":median,"min":min,"max":max,
                 "product":math.prod}.items():
    add(name,"4 5 6",lambda s,f=fn:f(numbers(s)))

for name, fn in {"km2mi":lambda n:n/Decimal("1.609344"),
                 "mi2km":lambda n:n*Decimal("1.609344"),
                 "c2f":lambda n:n*9/5+32,"f2c":lambda n:(n-32)*5/9,
                 "sqrt":lambda n:n.sqrt(),"square":lambda n:n*n,
                 "abs":abs}.items():
    add(name,"25",lambda s,f=fn:f(*numbers(s)))

for name,fn in {"percent":lambda p,n:p*n/100,"divide":lambda a,b:a/b,
                "subtract":lambda a,b:a-b}.items():
    add(name,"20 150",lambda s,f=fn:f(*numbers(s)))

for name,fn in {"binary":bin,"hex":hex,"octal":oct}.items():
    add(name,"42",lambda s,f=fn:f(int(s)) if len(s)<100 else "Use a smaller integer")

IST=dt.timezone(dt.timedelta(hours=5,minutes=30))
def now():
    return dt.datetime.now(IST)

for name,fn in {"time":lambda:now().strftime("%I:%M %p IST"),
                "date":lambda:now().strftime("%d %B %Y"),
                "day":lambda:now().strftime("%A"),
                "utc":lambda:dt.datetime.now(dt.timezone.utc).strftime("%H:%M UTC"),
                "calendar":lambda:calendar.month(now().year,now().month),
                "coin":lambda:random.choice(["Heads","Tails"]),
                "dice":lambda:random.randint(1,6)}.items():
    add(name,"",lambda s,f=fn:f())
add("days","2030-01-01",lambda s:(dt.date.fromisoformat(s)-now().date()).days)
add("after","84",lambda s:now().date()+dt.timedelta(days=int(s)))

def run(cmd,arg):
    example,fn=COMMANDS[cmd]
    try:
        if bool(example)!=bool(arg):
            raise ValueError
        value=str(fn(arg)).strip()
        if not value or any(ord(c)<32 and c not in "\t\n" for c in value):
            raise ValueError
        return value if len(value.encode("utf-16-le"))<=7800 else "Result too long"
    except (ArithmeticError,ValueError,TypeError,IndexError):
        return f"Try {cmd} {example}".strip()
