#!/usr/bin/env python3
"""Owner approval bot (stdlib; aiogram optional). Token/chat id from env only.
Sends reel + contact sheet + QA + carousel + copy with approve/regenerate/reject.
Nothing publishes without the approve button (or explicit AUTOPILOT=1)."""
import json, os, urllib.request
from pathlib import Path

def _api(method: str, payload: dict) -> dict:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/{method}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def approval_keyboard(job_id: str) -> dict:
    return {"inline_keyboard": [[
        {"text": "✅ اعتماد وجدولة عبر Postiz", "callback_data": f"approve:{job_id}"},
        {"text": "🔄 إعادة توليد السيناريو", "callback_data": f"regen:{job_id}"},
        {"text": "❌ رفض وحذف", "callback_data": f"reject:{job_id}"}]]}

def notify_owner(job_id: str, qa_report: str, copy_text: str) -> dict:
    chat = os.environ["TELEGRAM_OWNER_CHAT_ID"]
    return _api("sendMessage", {
        "chat_id": chat,
        "text": f"ريلز جاهز للمراجعة\nQA:\n{qa_report}\n\nالنص:\n{copy_text}",
        "reply_markup": approval_keyboard(job_id)})

def handle_callback(data: str) -> str:
    action, _, job = data.partition(":")
    if action == "approve":
        return f"approved:{job}"   # caller schedules via postiz.schedule_post(approved=True)
    if action in ("regen", "reject"):
        return f"{action}:{job}"
    raise ValueError(f"unknown callback {data}")

if __name__ == "__main__":
    print("set TELEGRAM_BOT_TOKEN and TELEGRAM_OWNER_CHAT_ID, then import notify_owner")
