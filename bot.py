import os
import threading
import telebot
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.environ.get("TOKEN")
if not TOKEN:
    raise RuntimeError("TOKEN environment variable is not set.")

bot = telebot.TeleBot(TOKEN, threaded=False)

# ── Handlers ──────────────────────────────────────────────────────────────────

@bot.message_handler(commands=["start", "hello"])
def handle_start(message):
    bot.reply_to(message, f"👋 Hello, {message.from_user.first_name}! I'm alive and listening.")

@bot.message_handler(func=lambda m: True)
def handle_echo(message):
    bot.reply_to(message, f"Echo: {message.text}")

# ── Health-check HTTP server (port 8000) ──────────────────────────────────────

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, *args):
        pass  # suppress access logs

def run_health_server():
    server = HTTPServer(("0.0.0.0", 8000), HealthHandler)
    server.serve_forever()

# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    health_thread = threading.Thread(target=run_health_server, daemon=True)
    health_thread.start()
    print("Health server started on :8000", flush=True)
    print("Starting Telegram bot polling...", flush=True)
    bot.infinity_polling(timeout=20, long_polling_timeout=20)
