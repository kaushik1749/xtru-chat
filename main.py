import flet as ft
import requests
import threading
import time
import random
import json
import os

FIREBASE_API_KEY = "AIzaSyB40Ur3Jx-UdY37B0NuH2KCeI8IolSjkOc"
FIREBASE_DB_URL = "https://xtra-chat-eac08-default-rtdb.firebaseio.com"

BG_MAIN = "#0F1117"
BG_RAIL = "#090A0F"
BG_CARD = "#181B24"
BG_INPUT = "#222634"
ACCENT = "#6366F1"
CYAN = "#00E5FF"
DANGER = "#EF4444"
ONLINE = "#22C55E"

CHANNELS = ["general", "gaming", "lounge"]


def get_session_path():
    base_dir = os.environ.get("FLET_APP_STORAGE_DATA") or os.path.expanduser("~")
    return os.path.join(base_dir, "xtra_chat_session.json")


def save_session(user_data):
    try:
        with open(get_session_path(), "w", encoding="utf-8") as f:
            json.dump(user_data, f)
    except Exception:
        pass


def load_session():
    try:
        path = get_session_path()
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and data.get("uid") and data.get("email"):
                    return data
    except Exception:
        pass
    return None


def clear_session():
    try:
        path = get_session_path()
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def main(page: ft.Page):
    page.title = "Xtra Chat"
    page.bgcolor = BG_MAIN
    page.padding = 0

    user = {
        "uid": "guest",
        "name": "Kaushik",
        "username": "kaushik_here",
        "email": "",
        "bio": "Developer for a reason",
        "status": "Online",
    }

    servers = [{"code": "GLOBAL", "name": "Xtra Global"}]
    state = {
        "server_code": "GLOBAL",
        "server_name": "Xtra Global",
        "channel": "general",
        "running": False,
        "last_count": -1,
        "tab": "chat",
    }

    def load_user_servers():
        db_url = FIREBASE_DB_URL.rstrip("/")
        servers.clear()
        servers.append({"code": "GLOBAL", "name": "Xtra Global"})
        try:
            res = requests.get(f"{db_url}/user_servers/{user['uid']}.json", timeout=10).json()
            if isinstance(res, dict):
                for code, info in res.items():
                    if code != "GLOBAL" and isinstance(info, dict):
                        servers.append({"code": code, "name": info.get("name", code)})
        except Exception:
            pass

    # --- CREATE / JOIN SERVER SCREEN ---
    def show_server_modal():
        state["running"] = False
        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        create_name = ft.TextField(label="New Server Name (e.g. Xtra Gaming)", bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        join_code = ft.TextField(label="Invite Code (e.g. XTRA-4821)", bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        msg_text = ft.Text("", color=DANGER, size=13)

        def create_server(e):
            sname = (create_name.value or "").strip()
            if not sname:
                msg_text.value = "Server ka naam likhna zaroori hai."
                page.update()
                return
            code = f"XTRA-{random.randint(1000, 9999)}"
            db_url = FIREBASE_DB_URL.rstrip("/")
            try:
                requests.put(
                    f"{db_url}/servers/{code}/info.json",
                    json={"name": sname, "code": code, "owner": user["name"]},
                    timeout=10,
                )
                requests.put(
                    f"{db_url}/user_servers/{user['uid']}/{code}.json",
                    json={"name": sname, "code": code},
                    timeout=10,
                )
                load_user_servers()
                show_chat_screen(code, sname, "general")
            except Exception as ex:
                msg_text.value = f"Error: {ex}"
                page.update()

        def join_server(e):
            code = (join_code.value or "").strip().upper()
            if not code:
                msg_text.value = "Invite code dalein."
                page.update()
                return
            db_url = FIREBASE_DB_URL.rstrip("/")
            try:
                info = requests.get(f"{db_url}/servers/{code}/info.json", timeout=10).json()
                if not isinstance(info, dict):
                    msg_text.value = "Galat Invite Code! Server nahi mila."
                    page.update()
                    return
                sname = info.get("name", code)
                requests.put(
                    f"{db_url}/user_servers/{user['uid']}/{code}.json",
                    json={"name": sname, "code": code},
                    timeout=10,
                )
                load_user_servers()
                show_chat_screen(code, sname, "general")
            except Exception as ex:
                msg_text.value = f"Error: {ex}"
                page.update()

        card = ft.Container(
            content=ft.Column(
                [
                    ft.Text("Create or Join Server", size=20, weight=ft.FontWeight.BOLD, color="white"),
                    create_name,
                    ft.Container(
                        content=ft.Row([ft.Text("Create Server", color="white", weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.CENTER),
                        bgcolor=ACCENT,
                        height=44,
                        border_radius=10,
                        on_click=create_server,
                    ),
                    ft.Text("— OR —", color="#9CA3AF", size=12),
                    join_code,
                    ft.Container(
                        content=ft.Row([ft.Text("Join via Code", color="white", weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.CENTER),
                        bgcolor=ONLINE,
                        height=44,
                        border_radius=10,
                        on_click=join_server,
                    ),
                    msg_text,
                    ft.Container(
                        content=ft.Text("Cancel & Go Back", color=CYAN, size=13),
                        padding=8,
                        on_click=lambda e: show_chat_screen(state["server_code"], state["server_name"], state["channel"]),
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            padding=22,
            width=340,
            bgcolor=BG_CARD,
            border_radius=16,
        )
        page.add(card)
        page.update()

    # --- PROFILE SCREEN ---
    def show_profile_screen():
        state["running"] = False
        state["tab"] = "profile"
        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH

        name_input = ft.TextField(label="Display Name", value=user["name"], bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        bio_input = ft.TextField(label="Bio / Note", value=user["bio"], bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        edit_box = ft.Container(content=ft.Column([name_input, bio_input], spacing=10), visible=False, bgcolor=BG_CARD, padding=15, border_radius=12)
        edit_btn_text = ft.Text("Edit Profile", color="white", size=15, weight=ft.FontWeight.BOLD)

        def toggle_edit(e):
            if edit_box.visible:
                user["name"] = (name_input.value or user["name"]).strip()
                user["bio"] = (bio_input.value or "").strip()
                save_session(user)
                show_profile_screen()
            else:
                edit_box.visible = True
                edit_btn_text.value = "Save Profile"
                page.update()

        def logout(e):
            state["running"] = False
            clear_session()
            show_auth_screen()

        avatar = ft.Container(
            content=ft.Text(user["name"][:2].upper(), size=26, weight=ft.FontWeight.BOLD, color="white"),
            width=72,
            height=72,
            bgcolor=ACCENT,
            border_radius=36,
            alignment=ft.Alignment(0, 0),
        )

        badges = ft.Row(
            [
                ft.Container(content=ft.Text("DEV", size=11, color=CYAN, weight=ft.FontWeight.BOLD), bgcolor=BG_INPUT, padding=6, border_radius=6),
                ft.Container(content=ft.Text("GAMER", size=11, color="#F472B6", weight=ft.FontWeight.BOLD), bgcolor=BG_INPUT, padding=6, border_radius=6),
                ft.Container(content=ft.Text("XTRA OG", size=11, color="#A78BFA", weight=ft.FontWeight.BOLD), bgcolor=BG_INPUT, padding=6, border_radius=6),
            ],
            spacing=8,
        )

        profile_body = ft.ListView(
            expand=True,
            spacing=14,
            padding=16,
            controls=[
                ft.Container(height=28),
                ft.Row(
                    [
                        avatar,
                        ft.Container(
                            content=ft.Text(f"● {user['status']}", size=12, color=ONLINE, weight=ft.FontWeight.BOLD),
                            bgcolor=BG_CARD,
                            padding=10,
                            border_radius=20,
                        ),
                    ],
                    spacing=14,
                ),
                ft.Column(
                    [
                        ft.Text(user["name"], size=24, weight=ft.FontWeight.BOLD, color="white"),
                        ft.Text(f"@{user['username']}  •  {user['email']}", size=13, color="#9CA3AF"),
                    ],
                    spacing=2,
                ),
                badges,
                ft.Container(
                    content=ft.Row([edit_btn_text], alignment=ft.MainAxisAlignment.CENTER),
                    bgcolor=ACCENT,
                    height=44,
                    border_radius=10,
                    on_click=toggle_edit,
                ),
                edit_box,
                ft.Container(
                    content=ft.Column([ft.Text("ABOUT ME", size=11, weight=ft.FontWeight.BOLD, color="#9CA3AF"), ft.Text(user["bio"] or "No bio set", size=14, color="white")], spacing=6),
                    bgcolor=BG_CARD,
                    padding=15,
                    border_radius=12,
                ),
                ft.Container(
                    content=ft.Row([ft.Text("Log Out", color=DANGER, size=15, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.CENTER),
                    bgcolor=BG_CARD,
                    height=46,
                    border_radius=12,
                    on_click=logout,
                ),
            ],
        )

        page.add(ft.Column([profile_body, build_bottom_nav()], expand=True, spacing=0))
        page.update()

    # --- BOTTOM NAV ---
    def build_bottom_nav():
        chat_color = CYAN if state["tab"] == "chat" else "#9CA3AF"
        prof_color = CYAN if state["tab"] == "profile" else "#9CA3AF"
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Text("Servers", color=chat_color, size=14, weight=ft.FontWeight.BOLD),
                        padding=12,
                        on_click=lambda e: show_chat_screen(state["server_code"], state["server_name"], state["channel"]),
                    ),
                    ft.Container(
                        content=ft.Text("Profile", color=prof_color, size=14, weight=ft.FontWeight.BOLD),
                        padding=12,
                        on_click=lambda e: show_profile_screen(),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
            ),
            bgcolor=BG_RAIL,
            padding=6,
        )

    # --- MAIN SERVER + CHAT + VC SCREEN ---
    def show_chat_screen(server_code="GLOBAL", server_name="Xtra Global", channel="general"):
        state["running"] = False
        time.sleep(0.05)
        state["server_code"] = server_code
        state["server_name"] = server_name
        state["channel"] = channel
        state["tab"] = "chat"
        state["running"] = True
        state["last_count"] = -1

        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH

        messages_list = ft.ListView(expand=True, spacing=10, padding=12, auto_scroll=True)
        msg_input = ft.TextField(
            hint_text=f"Message #{channel}...",
            bgcolor=BG_INPUT,
            color="white",
            border_color=BG_INPUT,
            border_radius=20,
            expand=True,
        )

        def fetch_messages(scode, ch):
            db_url = FIREBASE_DB_URL.rstrip("/")
            while state["running"] and state["server_code"] == scode and state["channel"] == ch:
                try:
                    res = requests.get(f"{db_url}/servers/{scode}/messages/{ch}.json", timeout=10).json()
                    items = list(res.values()) if isinstance(res, dict) else []
                    if len(items) != state["last_count"]:
                        state["last_count"] = len(items)
                        messages_list.controls.clear()
                        if not items:
                            messages_list.controls.append(
                                ft.Text(f"Welcome to #{ch} in {server_name}! Pehla message bhejein.", color="#6B7280", size=13)
                            )
                        for m in items[-50:]:
                            sender = m.get("user", "Unknown")
                            text = m.get("text", "")
                            is_me = sender == user["name"]
                            messages_list.controls.append(
                                ft.Container(
                                    content=ft.Column(
                                        [
                                            ft.Text(sender, size=12, weight=ft.FontWeight.BOLD, color=CYAN if is_me else "#A78BFA"),
                                            ft.Text(text, size=14, color="white"),
                                        ],
                                        spacing=2,
                                    ),
                                    bgcolor=BG_INPUT if is_me else BG_CARD,
                                    padding=10,
                                    border_radius=12,
                                )
                            )
                        page.update()
                except Exception:
                    pass
                time.sleep(2)

        def send_message(e):
            text = (msg_input.value or "").strip()
            if not text:
                return
            msg_input.value = ""
            page.update()
            db_url = FIREBASE_DB_URL.rstrip("/")
            try:
                requests.post(
                    f"{db_url}/servers/{server_code}/messages/{channel}.json",
                    json={"user": user["name"], "text": text, "ts": int(time.time())},
                    timeout=10,
                )
            except Exception:
                pass

        def join_vc(e):
            vc_room = f"XtraChat_VC_{server_code.replace('-', '_')}"
            try:
                page.launch_url(f"https://meet.jit.si/{vc_room}")
            except Exception:
                pass

        # Left Server Rail
        rail_items = [ft.Container(height=34)]
        for s in servers:
            active = s["code"] == server_code
            label = s["name"][:2].upper()
            rail_items.append(
                ft.Container(
                    content=ft.Text(label, color="white", size=14, weight=ft.FontWeight.BOLD),
                    width=46,
                    height=46,
                    bgcolor=ACCENT if active else BG_CARD,
                    border_radius=14 if active else 23,
                    alignment=ft.Alignment(0, 0),
                    on_click=lambda e, sc=s["code"], sn=s["name"]: show_chat_screen(sc, sn, "general"),
                )
            )

        rail_items.append(
            ft.Container(
                content=ft.Text("+", color=ONLINE, size=24, weight=ft.FontWeight.BOLD),
                width=46,
                height=46,
                bgcolor=BG_CARD,
                border_radius=23,
                alignment=ft.Alignment(0, 0),
                on_click=lambda e: show_server_modal(),
            )
        )

        left_rail = ft.Container(
            content=ft.ListView(controls=rail_items, spacing=12),
            width=64,
            bgcolor=BG_RAIL,
            padding=8,
        )

        channel_pills = []
        for ch in CHANNELS:
            is_ch = ch == channel
            channel_pills.append(
                ft.Container(
                    content=ft.Text(f"#{ch}", size=12, color="white" if is_ch else "#9CA3AF", weight=ft.FontWeight.BOLD),
                    bgcolor=ACCENT if is_ch else BG_INPUT,
                    padding=8,
                    border_radius=8,
                    on_click=lambda e, c=ch: show_chat_screen(server_code, server_name, c),
                )
            )

        header = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=28),
                    ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(server_name, size=16, weight=ft.FontWeight.BOLD, color="white"),
                                    ft.Text(f"Code: {server_code}", size=11, color=CYAN),
                                ],
                                spacing=1,
                            ),
                            ft.Container(
                                content=ft.Text("🔊 VC", color="white", size=12, weight=ft.FontWeight.BOLD),
                                bgcolor=ONLINE,
                                padding=8,
                                border_radius=8,
                                on_click=join_vc,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Row(channel_pills, spacing=6),
                ],
                spacing=8,
            ),
            bgcolor=BG_CARD,
            padding=12,
        )

        send_btn = ft.Container(
            content=ft.Text("➤", color="white", size=18, weight=ft.FontWeight.BOLD),
            bgcolor=ACCENT,
            width=44,
            height=44,
            border_radius=22,
            alignment=ft.Alignment(0, 0),
            on_click=send_message,
        )

        input_bar = ft.Container(
            content=ft.Row([msg_input, send_btn], spacing=8),
            bgcolor=BG_CARD,
            padding=8,
        )

        chat_area = ft.Column([header, messages_list, input_bar], expand=True, spacing=0)
        main_row = ft.Row([left_rail, chat_area], expand=True, spacing=0)

        page.add(ft.Column([main_row, build_bottom_nav()], expand=True, spacing=0))
        page.update()
        threading.Thread(target=fetch_messages, args=(server_code, channel), daemon=True).start()

    # --- LOGIN / REGISTER SCREEN ---
    def show_auth_screen():
        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        is_register = False
        title_text = ft.Text("Xtra Chat", size=26, weight=ft.FontWeight.BOLD, color="white")
        sub_text = ft.Text("Welcome back!", size=14, color="#9CA3AF")
        username_field = ft.TextField(label="Username", visible=False, bgcolor=BG_INPUT, color="update()

    # --- BOTTOM NAV ---
    def build_bottom_nav():
        chat_color = CYAN if state["tab"] == "chat" else "#9CA3AF"
        prof_color = CYAN if state["tab"] == "profile" else "#9CA3AF"
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Text("Servers", color=chat_color, size=14, weight=ft.FontWeight.BOLD),
                        padding=12,
                        on_click=lambda e: show_chat_screen(state["server_code"], state["server_name"], state["channel"]),
                    ),
                    ft.Container(
                        content=ft.Text("Profile", color=prof_color, size=14, weight=ft.FontWeight.BOLD),
                        padding=12,
                        on_click=lambda e: show_profile_screen(),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
            ),
            bgcolor=BG_RAIL,
            padding=6,
        )

    # --- MAIN SERVER + CHAT + VC SCREEN ---
    def show_chat_screen(server_code="GLOBAL", server_name="Xtra Global", channel="general"):
        state["running"] = False
        time.sleep(0.05)
        state["server_code"] = server_code
        state["server_name"] = server_name
        state["channel"] = channel
        state["tab"] = "chat"
        state["running"] = True
        state["last_count"] = -1

        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH

        messages_list = ft.ListView(expand=True, spacing=10, padding=12, auto_scroll=True)
        msg_input = ft.TextField(
            hint_text=f"Message #{channel}...",
            bgcolor=BG_INPUT,
            color="white",
            border_color=BG_INPUT,
            border_radius=20,
            expand=True,
        )

        def fetch_messages(scode, ch):
            db_url = FIREBASE_DB_URL.rstrip("/")
            while state["running"] and state["server_code"] == scode and state["channel"] == ch:
                try:
                    res = requests.get(f"{db_url}/servers/{scode}/messages/{ch}.json", timeout=10).json()
                    items = list(res.values()) if isinstance(res, dict) else []
                    if len(items) != state["last_count"]:
                        state["last_count"] = len(items)
                        messages_list.controls.clear()
                        if not items:
                            messages_list.controls.append(
                                ft.Text(f"Welcome to #{ch} in {server_name}! Pehla message bhejein.", color="#6B7280", size=13)
                            )
                        for m in items[-50:]:
                            sender = m.get("user", "Unknown")
                            text = m.get("text", "")
                            is_me = sender == user["name"]
                            messages_list.controls.append(
                                ft.Container(
                                    content=ft.Column(
                                        [
                                            ft.Text(sender, size=12, weight=ft.FontWeight.BOLD, color=CYAN if is_me else "#A78BFA"),
                                            ft.Text(text, size=14, color="white"),
                                        ],
                                        spacing=2,
                                    ),
                                    bgcolor=BG_INPUT if is_me else BG_CARD,
                                    padding=10,
                                    border_radius=12,
                                )
                            )
                        page.update()
                except Exception:
                    pass
                time.sleep(2)

        def send_message(e):
            text = (msg_input.value or "").strip()
            if not text:
                return
            msg_input.value = ""
            page.update()
            db_url = FIREBASE_DB_URL.rstrip("/")
            try:
                requests.post(
                    f"{db_url}/servers/{server_code}/messages/{channel}.json",
                    json={"user": user["name"], "text": text, "ts": int(time.time())},
                    timeout=10,
                )
            except Exception:
                pass

        def join_vc(e):
            vc_room = f"XtraChat_VC_{server_code.replace('-', '_')}"
            try:
                page.launch_url(f"https://meet.jit.si/{vc_room}")
            except Exception:
                pass

        # Left Server Rail
        rail_items = [ft.Container(height=34)]
        for s in servers:
            active = s["code"] == server_code
            label = s["name"][:2].upper()
            rail_items.append(
                ft.Container(
                    content=ft.Text(label, color="white", size=14, weight=ft.FontWeight.BOLD),
                    width=46,
                    height=46,
                    bgcolor=ACCENT if active else BG_CARD,
                    border_radius=14 if active else 23,
                    alignment=ft.Alignment(0, 0),
                    on_click=lambda e, sc=s["code"], sn=s["name"]: show_chat_screen(sc, sn, "general"),
                )
            )

        # + Button to Create/Join Server
        rail_items.append(
            ft.Container(
                content=ft.Text("+", color=ONLINE, size=24, weight=ft.FontWeight.BOLD),
                width=46,
                height=46,
                bgcolor=BG_CARD,
                border_radius=23,
                alignment=ft.Alignment(0, 0),
                on_click=lambda e: show_server_modal(),
            )
        )

        left_rail = ft.Container(
            content=ft.ListView(controls=rail_items, spacing=12),
            width=64,
            bgcolor=BG_RAIL,
            padding=8,
        )

        # Channel Pills
        channel_pills = []
        for ch in CHANNELS:
            is_ch = ch == channel
            channel_pills.append(
                ft.Container(
                    content=ft.Text(f"#{ch}", size=12, color="white" if is_ch else "#9CA3AF", weight=ft.FontWeight.BOLD),
                    bgcolor=ACCENT if is_ch else BG_INPUT,
                    padding=8,
                    border_radius=8,
                    on_click=lambda e, c=ch: show_chat_screen(server_code, server_name, c),
                )
            )

        header = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=28),
                    ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(server_name, size=16, weight=ft.FontWeight.BOLD, color="white"),
                                    ft.Text(f"Code: {server_code}", size=11, color=CYAN),
                                ],
                                spacing=1,
                            ),
                            ft.Container(
                                content=ft.Text("🔊 VC", color="white", size=12, weight=ft.FontWeight.BOLD),
                                bgcolor=ONLINE,
                                padding=8,
                                border_radius=8,
                                on_click=join_vc,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Row(channel_pills, spacing=6),
                ],
                spacing=8,
            ),
            bgcolor=BG_CARD,
            padding=12,
        )

        send_btn = ft.Container(
            content=ft.Text("➤", color="white", size=18, weight=ft.FontWeight.BOLD),
            bgcolor=ACCENT,
            width=44,
            height=44,
            border_radius=22,
            alignment=ft.Alignment(0, 0),
            on_click=send_message,
        )

        input_bar = ft.Container(
            content=ft.Row([msg_input, send_btn], spacing=8),
            bgcolor=BG_CARD,
            padding=8,
        )

        chat_area = ft.Column([header, messages_list, input_bar], expand=True, spacing=0)
        main_row = ft.Row([left_rail, chat_area], expand=True, spacing=0)

        page.add(ft.Column([main_row, build_bottom_nav()], expand=True, spacing=0))
        page.update()
        threading.Thread(target=fetch_messages, args=(server_code, channel), daemon=True).start()

    # --- LOGIN / REGISTER SCREEN ---
    def show_auth_screen():
        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        is_register = False
        title_text = ft.Text("Xtra Chat", size=26, weight=ft.FontWeight.BOLD, color="white")
        sub_text = ft.Text("Welcome back!", size=14, color="#9CA3AF")
        username_field = ft.TextField(label="Username", visible=False, bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        email_field = ft.TextField(label="Email", bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        password_field = ft.TextField(label="Password", password=True, can_reveal_password=True, bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        status_text = ft.Text("", color=DANGER, size=13)
        submit_label = ft.Text("Log In", color="white", size=16, weight=ft.FontWeight.BOLD)
        toggle_label = ft.Text("Need an account? Register", color=CYAN, size=13)

        def firebase_auth(e):
            email = (email_field.value or "").strip()
            password = (password_field.value or "").strip()
            uname = (username_field.value or "").strip()

            if not email or not password:
                status_text.color = DANGER
                status_text.value = "Email aur Password dono bharna zaroori hai.te()

    show_auth_screen()

ft.run(main)
