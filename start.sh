#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
umask 077
if [[ "${PREFIX:-}" == */com.termux/files/usr ]]; then
    py=python
else
    if [[ ! -x .venv/bin/python ]]; then
        python3 -m venv .venv
    fi
    py=.venv/bin/python
fi
if ! "$py" -c 'import telethon; assert telethon.__version__=="1.46.0"' >/dev/null 2>&1; then
    "$py" -m pip install -r requirements.txt
fi
# Never use real external API tokens during tests.
env -u ALERT_TOKEN -u OPENAI_API_KEY "$py" -m unittest -q
if [[ "${1:-}" == "--test" ]]; then exit 0; fi
exec "$py" bot.py
