import os
from pathlib import Path
from getpass import getpass
os.umask(0o077)
home=Path.home()/".krd-ric"
home.mkdir(exist_ok=True)
for name in ("ALERT_TOKEN","OPENAI_API_KEY"):
    value=getpass(name+" (hidden, Enter skips, DELETE removes) > ").strip()
    path=home/name
    if value=="DELETE":
        path.unlink(missing_ok=True)
    elif value:
        path.write_text(value)
print("Done. Use .alerts test in Saved Messages.")
