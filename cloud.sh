#!/bin/bash
set -eu
cd "$(dirname "$0")"
[ "$PWD" = "$HOME/KRD-RIC-UserBot" ] || { echo "For this service, clone into ~/KRD-RIC-UserBot"; exit 1; }
test -x .venv/bin/python || { echo "Run bash start.sh first"; exit 1; }
test "$(id -u)" != 0 || { echo "Use a regular Linux user"; exit 1; }
test -s "$HOME/.krd-ric/account.session" || { echo "Log in first"; exit 1; }
mkdir -p "$HOME/.config/systemd/user"
cat > "$HOME/.config/systemd/user/krd.service" <<'UNIT'
[Unit]
Description=KRD-RIC Telegram worker
[Service]
WorkingDirectory=%h/KRD-RIC-UserBot
ExecStart=%h/KRD-RIC-UserBot/.venv/bin/python -u bot.py
Restart=on-failure
RestartSec=30
UMask=0077
NoNewPrivileges=yes
[Install]
WantedBy=default.target
UNIT
systemctl --user daemon-reload
systemctl --user enable --now krd.service
systemctl --user status krd.service --no-pager
