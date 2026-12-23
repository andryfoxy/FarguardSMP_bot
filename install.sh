#!/usr/bin/env bash
# Установка FarguardSMP bot на Ubuntu/Debian. Запуск: bash install.sh
set -e
cd "$(dirname "$(readlink -f "$0")")"
DIR="$(pwd)"
SUDO=""
[ "$(id -u)" -ne 0 ] && SUDO="sudo"

if [ ! -f .env ]; then
    cp .env.example .env
    echo "Создан файл .env. Заполните его и запустите install.sh ещё раз."
    exit 0
fi
# убираем переводы строк Windows
sed -i 's/\r$//' .env

$SUDO apt-get update
$SUDO apt-get install -y python3 python3-venv python3-pip
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

$SUDO tee /etc/systemd/system/farguardsmp-bot.service >/dev/null <<UNIT
[Unit]
Description=FarguardSMP Telegram bot
After=network-online.target
Wants=network-online.target

[Service]
User=$(id -un)
WorkingDirectory=$DIR
ExecStart="$DIR/.venv/bin/python" bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
UNIT

$SUDO systemctl daemon-reload
$SUDO systemctl enable farguardsmp-bot
$SUDO systemctl restart farguardsmp-bot
sleep 5
$SUDO systemctl status farguardsmp-bot --no-pager
