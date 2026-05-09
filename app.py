import customtkinter as ctk
from datetime import datetime
from chatbot import get_response
from voice import listen_text, speak_text
from theme import (
    apply_theme, COLORS,
    build_sidebar, build_topbar, build_chat_box, build_input_bar,
)


# =========================
# LANGUAGE DETECTION
# =========================

def detect_language(text: str) -> str:
    return "ar" if any("\u0600" <= c <= "\u06FF" for c in text) else "en"


# =========================
# TOPICS (data only — styling handled in theme.py)
# =========================

TOPICS = [
    ("👨‍👩‍👧", "Family Law"),
    ("📜",     "Civil Law"),
    ("👷",     "Labor Law"),
    ("🏢",     "Commercial Law"),
    ("🏛️",    "Company Law"),
    ("⚖️",    "Civil Rights"),
    ("🔒",     "Criminal Law"),
    ("💰",     "Tax Law"),
    ("🏠",     "Real Estate"),
    ("💡",     "IP Law"),
]


# =========================
# HELPERS
# =========================

def now() -> str:
    return datetime.now().strftime("%H:%M")


def insert(chat_box, text: str, tag: str):
    chat_box._textbox.insert("end", text, tag)


def post_message(chat_box, speaker_tag: str, speaker_label: str,
                 message: str, timestamp: str):
    insert(chat_box, f"  {timestamp}\n", "timestamp_tag")
    insert(chat_box, f"{speaker_label}\n", speaker_tag)
    insert(chat_box, f"{message}\n\n", "message_tag")
    insert(chat_box, "─" * 55 + "\n\n", "divider_tag")
    chat_box.see("end")


# =========================
# MAIN APP
# =========================

def main():
    apply_theme()

    app = ctk.CTk()
    app.geometry("980x760")
    app.title("Legal AI Assistant — المساعد القانوني")
    app.resizable(True, True)
    app.minsize(680, 540)
    app.configure(fg_color=COLORS["bg_dark"])

    # ── Sidebar ────────────────────────────────────────────
    sidebar = build_sidebar(app, TOPICS)
    sidebar.pack(side="left", fill="y")

    # ── Main area ──────────────────────────────────────────
    main_frame = ctk.CTkFrame(app, fg_color=COLORS["bg_dark"])
    main_frame.pack(side="right", fill="both", expand=True)

    # ── Top bar ────────────────────────────────────────────
    status_var = ctk.StringVar(value="")
    topbar = build_topbar(main_frame, status_var)
    topbar.pack(fill="x")

    # ── Chat box ───────────────────────────────────────────
    chat_outer = ctk.CTkFrame(main_frame, fg_color=COLORS["bg_dark"])
    chat_outer.pack(fill="both", expand=True, padx=20, pady=(16, 8))

    chat_box = build_chat_box(chat_outer)
    chat_box.pack(fill="both", expand=True)

    # Welcome message
    insert(chat_box, f"  {now()}\n", "timestamp_tag")
    insert(chat_box, "⚖️  BOT\n", "bot_tag")
    insert(chat_box,
           "مرحباً! اكتب سؤالك القانوني أو اضغط 🎤 للتحدث.\n"
           "Hello! Type your legal question or press 🎤 to speak.\n\n",
           "message_tag")
    insert(chat_box, "─" * 55 + "\n\n", "divider_tag")

    # ── Handlers ───────────────────────────────────────────

    def send_message(event=None):
        user_message = entry.get().strip()
        if not user_message:
            return

        post_message(chat_box, "user_tag", "👤  YOU", user_message, now())
        entry.delete(0, "end")
        status_var.set("⚙️  Processing...")
        app.update()

        response = get_response(user_message)
        post_message(chat_box, "bot_tag", "⚖️  BOT", response, now())
        status_var.set("")

    mic_active = {"state": False}

    def voice_input():
        if mic_active["state"]:
            return
        mic_active["state"] = True
        mic_btn.configure(fg_color=COLORS["mic_active"], text="🔴  Listening...")
        status_var.set("🎤  جارٍ الاستماع... / Listening...")
        app.update()

        text, err, detected_lang = listen_text(preferred_lang="ar-EG")

        if not text:
            insert(chat_box, f"❌  {err}\n\n", "message_tag")
            chat_box.see("end")
            status_var.set("")
            mic_btn.configure(fg_color=COLORS["mic_idle"], text="🎤  Speak")
            mic_active["state"] = False
            return

        status_var.set("⚙️  Processing...")
        app.update()

        response = get_response(text)
        post_message(chat_box, "user_tag",
                     f"🎤  YOU  ({detected_lang.upper()})", text, now())
        post_message(chat_box, "bot_tag", "⚖️  BOT", response, now())

        status_var.set("")
        mic_btn.configure(fg_color=COLORS["mic_idle"], text="🎤  Speak")
        mic_active["state"] = False
        speak_text(response, lang=detected_lang)

    def clear_chat():
        chat_box.delete("1.0", "end")

    # ── Input bar ──────────────────────────────────────────
    input_frame, entry, mic_btn = build_input_bar(
        main_frame,
        send_cmd=send_message,
        voice_cmd=voice_input,
        clear_cmd=clear_chat,
    )
    input_frame.pack(fill="x", padx=20, pady=(0, 16))
    entry.bind("<Return>", send_message)

    app.mainloop()


if __name__ == "__main__":
    main()