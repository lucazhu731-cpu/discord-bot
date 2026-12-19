#!/bin/bash
cd "$(dirname "$0")"
export DISCORD_TOKEN="${DISCORD_TOKEN:-x}"
python3 bot.py
