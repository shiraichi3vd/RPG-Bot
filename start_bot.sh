#!/bin/bash
if [ -z "$DISCORD_TOKEN" ]; then
  echo "Error: DISCORD_TOKEN is not set. Please set it in the Secrets tab."
  exit 1
fi
echo "Starting Discord Bot..."
python3 bot.py
