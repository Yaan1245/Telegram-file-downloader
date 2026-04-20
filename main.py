#!/usr/bin/env python3

import os
import re
import asyncio
from dotenv import load_dotenv
from telethon import TelegramClient

# ✅ Load .env from current folder
load_dotenv(".env")

# ✅ Get API credentials
API_ID = os.getenv("TELEGRAM_API_ID")
API_HASH = os.getenv("TELEGRAM_API_HASH")

if not API_ID or not API_HASH:
    raise ValueError("❌ Missing TELEGRAM_API_ID or TELEGRAM_API_HASH in .env")

API_ID = int(API_ID)

# ✅ Init Telegram client
telegram_client = TelegramClient("session", API_ID, API_HASH)

# ✅ Default download path (Termux)
DEFAULT_PATH = "/data/data/com.termux/files/home/storage/downloads/telegram"


def create_directory_if_needed(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)


def parse_telegram_url(url):
    """
    Extract channel + message ID
    Example: https://t.me/AWERC0FFICIAL/9
    """
    pattern = r"https?://t\.me/([^/]+)/(\d+)"
    match = re.match(pattern, url)

    if not match:
        raise ValueError("❌ Invalid Telegram URL")

    return match.group(1), int(match.group(2))


async def download_from_url(url):
    channel, msg_id = parse_telegram_url(url)

    create_directory_if_needed(DEFAULT_PATH)

    print(f"[+] Fetching message {msg_id} from {channel}")

    msg = await telegram_client.get_messages(channel, ids=msg_id)

    if not msg:
        print("❌ Message not found")
        return

    if not msg.media:
        print("❌ No media in this message")
        return

    # ✅ Smart filename
    if msg.file and msg.file.name:
        file_name = msg.file.name
    else:
        ext = msg.file.ext if msg.file else ""
        file_name = f"{msg_id}{ext}"

    file_path = os.path.join(DEFAULT_PATH, file_name)

    print("[+] Downloading...")
    await msg.download_media(file=file_path)

    print(f"✅ Downloaded: {file_path}")


# ✅ Proper async entry (NO loop conflict)
async def main():
    await telegram_client.start()

    url = input("Enter Telegram URL: ").strip()
    await download_from_url(url)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"❌ Error: {e}")
