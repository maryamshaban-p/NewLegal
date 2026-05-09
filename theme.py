# =========================
# theme.py
# All colors, fonts, and widget builder helpers.
# Import this in app.py — never put design here logic there.
# =========================

import customtkinter as ctk

# ── Color palette ──────────────────────────────────────────
COLORS = {
    "bg_dark":        "#0D0F14",
    "bg_panel":       "#13161E",
    "bg_card":        "#1A1E2A",
    "bg_input":       "#1F2435",
    "accent_gold":    "#C9A84C",
    "accent_dim":     "#8A6E32",
    "user_bubble":    "#1E3A5F",
    "bot_bubble":     "#1A1E2A",
    "border":         "#2A2F42",
    "text_primary":   "#E8E8E8",
    "text_secondary": "#8A8FA8",
    "text_gold":      "#C9A84C",
    "divider":        "#252A3A",
    "mic_active":     "#C0392B",
    "mic_idle":       "#2C3E50",
    "send_btn":       "#C9A84C",
    "send_hover":     "#A8873A",
    "clear_btn":      "#1F2435",
    "clear_hover":    "#2A3045",
}

# ── Font definitions ───────────────────────────────────────
FONTS = {
    "logo_icon":   ("Georgia", 38),
    "logo_title":  ("Georgia", 20, "bold"),
    "logo_sub":    ("Arial", 13),
    "section_hdr": ("Arial", 10, "bold"),
    "topic_item":  ("Arial", 12),
    "status":      ("Arial", 11),
    "topbar":      ("Georgia", 15, "bold"),
    "status_bar":  ("Arial", 12),
    "chat":        ("Arial", 15),
    "tag_label":   ("Arial", 13, "bold"),
    "tag_ts":      ("Arial", 10),
    "tag_msg":     ("Arial", 14),
    "tag_divider": ("Arial", 9),
    "entry":       ("Arial", 16),
    "btn_send":    ("Arial", 14, "bold"),
    "btn_mic":     ("Arial", 13),
    "btn_clear":   ("Arial", 16),
}

# ── Global CTk setup ───────────────────────────────────────
def apply_theme():
    """Call once at startup before creating any widgets."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")


# ── Chat text tags ─────────────────────────────────────────
def apply_chat_tags(textbox_widget):
    """
    Register all text tags on the underlying tk.Text widget.
    Pass the CTkTextbox instance; this accesses ._textbox internally.
    """
    tb = textbox_widget._textbox
    tb.tag_configure("user_tag",      foreground=COLORS["accent_gold"],    font=FONTS["tag_label"])
    tb.tag_configure("bot_tag",       foreground="#7EB8D4",                font=FONTS["tag_label"])
    tb.tag_configure("timestamp_tag", foreground=COLORS["text_secondary"], font=FONTS["tag_ts"])
    tb.tag_configure("divider_tag",   foreground=COLORS["border"],         font=FONTS["tag_divider"])
    tb.tag_configure("message_tag",   foreground=COLORS["text_primary"],   font=FONTS["tag_msg"])


# ── Widget builders ────────────────────────────────────────

def build_sidebar(parent, topics: list[tuple[str, str]]) -> ctk.CTkFrame:
    """
    Creates and returns the fully built sidebar frame.
    `topics` is a list of (icon, label) tuples.
    """
    sidebar = ctk.CTkFrame(
        parent, width=220, corner_radius=0,
        fg_color=COLORS["bg_panel"],
        border_width=1, border_color=COLORS["border"],
    )
    sidebar.pack_propagate(False)

    # Logo block
    logo_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
    logo_frame.pack(pady=(28, 6), padx=18, fill="x")

    ctk.CTkLabel(logo_frame, text="⚖",
                 font=FONTS["logo_icon"],
                 text_color=COLORS["accent_gold"]).pack()

    ctk.CTkLabel(logo_frame, text="Legal AI",
                 font=FONTS["logo_title"],
                 text_color=COLORS["text_primary"]).pack()

    ctk.CTkLabel(logo_frame, text="المساعد القانوني",
                 font=FONTS["logo_sub"],
                 text_color=COLORS["text_secondary"]).pack(pady=(2, 0))

    # Gold divider
    ctk.CTkFrame(sidebar, height=1,
                 fg_color=COLORS["accent_dim"]).pack(fill="x", padx=18, pady=16)

    # Section header
    ctk.CTkLabel(sidebar, text="TOPICS  |  المواضيع",
                 font=FONTS["section_hdr"],
                 text_color=COLORS["accent_gold"]).pack(anchor="w", padx=20, pady=(0, 8))

    # Topic rows
    for icon, label in topics:
        row = ctk.CTkFrame(sidebar, fg_color="transparent", cursor="hand2")
        row.pack(fill="x", padx=12, pady=2)
        ctk.CTkLabel(row, text=f"{icon}  {label}",
                     font=FONTS["topic_item"],
                     text_color=COLORS["text_secondary"],
                     anchor="w").pack(fill="x", padx=8, pady=4)

    # Bottom status
    ctk.CTkFrame(sidebar, height=1,
                 fg_color=COLORS["border"]).pack(fill="x", padx=18, pady=16, side="bottom")

    ctk.CTkLabel(sidebar, text="🟢  Online  |  متصل",
                 font=FONTS["status"],
                 text_color=COLORS["text_secondary"]).pack(side="bottom", pady=(0, 14))

    return sidebar


def build_topbar(parent, status_var) -> ctk.CTkFrame:
    """
    Creates and returns the top bar frame.
    `status_var` is a tk.StringVar displayed on the right.
    """
    topbar = ctk.CTkFrame(
        parent, height=58, corner_radius=0,
        fg_color=COLORS["bg_panel"],
        border_width=1, border_color=COLORS["border"],
    )
    topbar.pack_propagate(False)

    ctk.CTkLabel(topbar,
                 text="Legal AI Assistant  —  Ask in Arabic or English",
                 font=FONTS["topbar"],
                 text_color=COLORS["text_primary"]).pack(side="left", padx=24, pady=14)

    ctk.CTkLabel(topbar, textvariable=status_var,
                 font=FONTS["status_bar"],
                 text_color=COLORS["accent_gold"]).pack(side="right", padx=20)

    return topbar


def build_chat_box(parent) -> ctk.CTkTextbox:
    """Creates, configures, and returns the chat CTkTextbox."""
    chat_box = ctk.CTkTextbox(
        parent,
        font=FONTS["chat"],
        fg_color=COLORS["bg_card"],
        text_color=COLORS["text_primary"],
        border_width=1,
        border_color=COLORS["border"],
        corner_radius=12,
        wrap="word",
        spacing1=4,
        spacing3=4,
    )
    apply_chat_tags(chat_box)
    return chat_box


def build_input_bar(parent, send_cmd, voice_cmd, clear_cmd) -> tuple:
    """
    Builds the bottom input bar.
    Returns (input_frame, entry, mic_btn) so the caller can reference them.
    """
    input_frame = ctk.CTkFrame(
        parent,
        fg_color=COLORS["bg_panel"],
        corner_radius=12,
        border_width=1, border_color=COLORS["border"],
    )

    entry = ctk.CTkEntry(
        input_frame,
        height=50,
        font=FONTS["entry"],
        placeholder_text="اكتب سؤالك هنا...  /  Type your question here...",
        fg_color="transparent",
        border_width=0,
        text_color=COLORS["text_primary"],
        placeholder_text_color=COLORS["text_secondary"],
    )
    entry.pack(side="left", fill="both", expand=True, padx=(16, 8), pady=8)

    btn_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
    btn_frame.pack(side="right", padx=10, pady=8)

    ctk.CTkButton(
        btn_frame, text="Send  ›", command=send_cmd,
        width=100, height=38,
        font=FONTS["btn_send"],
        fg_color=COLORS["send_btn"],
        hover_color=COLORS["send_hover"],
        text_color="#1A1200",
        corner_radius=8,
    ).pack(side="left", padx=(0, 6))

    mic_btn = ctk.CTkButton(
        btn_frame, text="🎤  Speak", command=voice_cmd,
        width=110, height=38,
        font=FONTS["btn_mic"],
        fg_color=COLORS["mic_idle"],
        hover_color="#3D5268",
        text_color=COLORS["text_primary"],
        corner_radius=8,
    )
    mic_btn.pack(side="left", padx=(0, 6))

    ctk.CTkButton(
        btn_frame, text="🗑", command=clear_cmd,
        width=42, height=38,
        font=FONTS["btn_clear"],
        fg_color=COLORS["clear_btn"],
        hover_color=COLORS["clear_hover"],
        text_color=COLORS["text_secondary"],
        corner_radius=8,
    ).pack(side="left")

    return input_frame, entry, mic_btn