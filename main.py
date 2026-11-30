import flet as ft
import requests
import threading
import time
import random
import json
import os
from datetime import datetime

FIREBASE_API_KEY = "AIzaSyB40Ur3Jx-UdY37B0NuH2KCeI8IolSjkOc"
FIREBASE_DB_URL = "https://xtra-chat-eac08-default-rtdb.firebaseio.com"
OWNER_EMAIL = "kaushikgaming31@gmail.com"

BG_MAIN = "#0F1117"
BG_RAIL = "#090A0F"
BG_CARD = "#181B24"
BG_INPUT = "#222634"
ACCENT = "#6366F1"
CYAN = "#00E5FF"
DANGER = "#EF4444"
ONLINE = "#22C55E"
GOLD = "#FACC15"

STATUS_COLORS = {
    "Online": "#22C55E",
    "DND": "#EF4444",
    "Idle": "#F59E0B",
    "Invisible": "#6B7280",
}

DEFAULT_CHANNELS = ["general", "gaming", "lounge"]


def session_path():
    base = os.environ.get("FLET_APP_STORAGE_DATA") or os.path.expanduser("~")
    return os.path.join(base, "xtra_session.json")


def save_session(data):
    try:
        with open(session_path(), "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception:
        pass


def load_session():
    try:
        p = session_path()
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                d = json.load(f)
                if isinstance(d, dict) and d.get("uid") and d.get("email"):
                    return d
    except Exception:
        pass
    return None


def clear_session():
    try:
        p = session_path()
        if os.path.exists(p):
            os.remove(p)
    except Exception:
        pass


def format_time(ts):
    try:
        return datetime.fromtimestamp(int(ts)).strftime("%I:%M %p")
    except Exception:
        return ""


def main(page: ft.Page):
    page.title = "Xtra Chat"
    page.bgcolor = BG_MAIN
    page.padding = 0

    user = {
        "uid": "guest",
        "name": "Kaushik",
        "nickname": "Kaushik",
        "username": "kaushik_here",
        "email": "",
        "bio": "Developer for a reason",
        "status": "Online",
        "status_text": "Building Xtra Chat",
    }
    servers = [{"code": "GLOBAL", "name": "Xtra Global"}]
    state = {"code": "GLOBAL", "sname": "Xtra Global", "ch": "general", "run": False, "last_sig": "", "tab": "chat"}

    def is_owner():
        return (user.get("email") or "").strip().lower() == OWNER_EMAIL.lower()

    def display_name():
        return (user.get("nickname") or user.get("name") or "User").strip()

    def sync_profile_to_db():
        try:
            db = FIREBASE_DB_URL.rstrip("/")
            requests.put(f"{db}/users/{user['uid']}.json", json=user, timeout=10)
        except Exception:
            pass

    def load_profile_from_db():
        try:
            db = FIREBASE_DB_URL.rstrip("/")
            res = requests.get(f"{db}/users/{user['uid']}.json", timeout=10).json()
            if isinstance(res, dict) and "error" not in res:
                user.update(res)
                save_session(user)
        except Exception:
            pass

    def load_servers():
        db = FIREBASE_DB_URL.rstrip("/")
        servers.clear()
        servers.append({"code": "GLOBAL", "name": "Xtra Global"})
        try:
            res = requests.get(f"{db}/user_servers/{user['uid']}.json", timeout=10).json()
            if isinstance(res, dict) and "error" not in res:
                for c, info in res.items():
                    if c != "GLOBAL" and isinstance(info, dict):
                        servers.append({"code": c, "name": info.get("name", c)})
        except Exception:
            pass

    def bottom_nav():
        c1 = CYAN if state["tab"] == "chat" else "#9CA3AF"
        c2 = CYAN if state["tab"] == "profile" else "#9CA3AF"
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(content=ft.Text("Servers", color=c1, size=14, weight=ft.FontWeight.BOLD), padding=12, on_click=lambda e: show_chat(state["code"], state["sname"], state["ch"])),
                    ft.Container(content=ft.Text("Profile", color=c2, size=14, weight=ft.FontWeight.BOLD), padding=12, on_click=lambda e: show_profile()),
                ],
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
            ),
            bgcolor=BG_RAIL,
            padding=6,
        )

    def show_server_modal():
        state["run"] = False
        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        c_name = ft.TextField(label="Private Server Name", bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        j_code = ft.TextField(label="Invite Code (e.g. XTRA-4821)", bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        err = ft.Text("", color=DANGER, size=13)

        def create_srv(e):
            sn = (c_name.value or "").strip()
            if not sn:
                err.value = "Server ka naam likhein."
                page.update()
                return
            code = f"XTRA-{random.randint(1000, 9999)}"
            db = FIREBASE_DB_URL.rstrip("/")
            try:
                r = requests.put(f"{db}/servers/{code}/info.json", json={"name": sn, "code": code, "owner": display_name()}, timeout=10).json()
                if isinstance(r, dict) and "error" in r:
                    err.value = f"Firebase Error: {r['error']}"
                    page.update()
                    return
                requests.put(f"{db}/user_servers/{user['uid']}/{code}.json", json={"name": sn, "code": code}, timeout=10)
                load_servers()
                show_chat(code, sn, "general")
            except Exception as ex:
                err.value = f"Error: {ex}"
                page.update()

        def join_srv(e):
            code = (j_code.value or "").strip().upper()
            if not code:
                err.value = "Invite code dalein."
                page.update()
                return
            db = FIREBASE_DB_URL.rstrip("/")
            try:
                info = requests.get(f"{db}/servers/{code}/info.json", timeout=10).json()
                if not isinstance(info, dict) or "error" in info:
                    err.value = "Galat Invite Code ya Server nahi mila!"
                    page.update()
                    return
                sn = info.get("name", code)
                requests.put(f"{db}/user_servers/{user['uid']}/{code}.json", json={"name": sn, "code": code}, timeout=10)
                load_servers()
                show_chat(code, sn, "general")
            except Exception as ex:
                err.value = f"Error: {ex}"
                page.update()

        page.add(
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Private Server", size=20, weight=ft.FontWeight.BOLD, color="white"),
                        c_name,
                        ft.Container(content=ft.Row([ft.Text("Create Private Server", color="white", weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.CENTER), bgcolor=ACCENT, height=44, border_radius=10, on_click=create_srv),
                        ft.Text("— OR —", color="#9CA3AF", size=12),
                        j_code,
                        ft.Container(content=ft.Row([ft.Text("Join via Invite Code", color="white", weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.CENTER), bgcolor=ONLINE, height=44, border_radius=10, on_click=join_srv),
                        err,
                        ft.Container(content=ft.Text("Cancel", color=CYAN, size=13), padding=8, on_click=lambda e: show_chat(state["code"], state["sname"], state["ch"])),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=12,
                ),
                padding=22,
                width=340,
                bgcolor=BG_CARD,
                border_radius=16,
            )
        )
        page.update()

    def show_profile():
        state["run"] = False
        state["tab"] = "profile"
        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH

        selected_status = {"val": user.get("status", "Online")}

        n_in = ft.TextField(label="Full Name", value=user.get("name", ""), bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        nick_in = ft.TextField(label="Nickname (Chat mein dikhega)", value=user.get("nickname", ""), bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        u_in = ft.TextField(label="Username (bina @ ke)", value=user.get("username", ""), bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        st_in = ft.TextField(label="Custom Status Text", value=user.get("status_text", ""), bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        b_in = ft.TextField(label="Bio / About Me", value=user.get("bio", ""), bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)

        status_row = ft.Row(spacing=6)

        def render_status_chips():
            status_row.controls.clear()
            for s_name, s_col in STATUS_COLORS.items():
                act = selected_status["val"] == s_name
                status_row.controls.append(
                    ft.Container(
                        content=ft.Text(s_name, size=11, color="white", weight=ft.FontWeight.BOLD),
                        bgcolor=s_col if act else BG_INPUT,
                        padding=8,
                        border_radius=8,
                        on_click=lambda e, sn=s_name: set_status(sn),
                    )
                )

        def set_status(sn):
            selected_status["val"] = sn
            render_status_chips()
            page.update()

        render_status_chips()

        e_box = ft.Container(
            content=ft.Column(
                [
                    ft.Text("SELECT STATUS", size=11, weight=ft.FontWeight.BOLD, color="#9CA3AF"),
                    status_row,
                    n_in,
                    nick_in,
                    u_in,
                    st_in,
                    b_in,
                ],
                spacing=10,
            ),
            visible=False,
            bgcolor=BG_CARD,
            padding=15,
            border_radius=12,
        )
        e_txt = ft.Text("Edit Profile", color="white", size=15, weight=ft.FontWeight.BOLD)

        def toggle_edit(e):
            if e_box.visible:
                user["name"] = (n_in.value or user["name"]).strip()
                user["nickname"] = (nick_in.value or user["name"]).strip()
                user["username"] = (u_in.value or user["username"]).strip().lower().replace(" ", "_")
                user["status"] = selected_status["val"]
                user["status_text"] = (st_in.value or "").strip()
                user["bio"] = (b_in.value or "").strip()
                save_session(user)
                sync_profile_to_db()
                show_profile()
            else:
                e_box.visible = True
                e_txt.value = "Save Profile"
                page.update()

        def do_logout(e):
            state["run"] = False
            clear_session()
            show_auth()

        st_color = STATUS_COLORS.get(user.get("status", "Online"), ONLINE)
        badges_list = []
        if is_owner():
            badges_list.append(ft.Container(content=ft.Text("👑 OWNER", size=11, color=GOLD, weight=ft.FontWeight.BOLD), bgcolor=BG_INPUT, padding=6, border_radius=6))
        badges_list.extend([
            ft.Container(content=ft.Text("DEV", size=11, color=CYAN, weight=ft.FontWeight.BOLD), bgcolor=BG_INPUT, padding=6, border_radius=6),
            ft.Container(content=ft.Text("GAMER", size=11, color="#F472B6", weight=ft.FontWeight.BOLD), bgcolor=BG_INPUT, padding=6, border_radius=6),
            ft.Container(content=ft.Text("XTRA OG", size=11, color="#A78BFA", weight=ft.FontWeight.BOLD), bgcolor=BG_INPUT, padding=6, border_radius=6),
        ])

        body = ft.ListView(
            expand=True,
            spacing=12,
            padding=16,
            controls=[
                ft.Container(height=28),
                ft.Row(
                    [
                        ft.Container(
                            content=ft.Text(display_name()[:2].upper(), size=26, weight=ft.FontWeight.BOLD, color="white"),
                            width=72,
                            height=72,
                            bgcolor=ACCENT,
                            border_radius=36,
                            alignment=ft.Alignment(0, 0),
                        ),
                        ft.Column(
                            [
                                ft.Container(
                                    content=ft.Text(f"● {user.get('status', 'Online')}", size=12, color=st_color, weight=ft.FontWeight.BOLD),
                                    bgcolor=BG_CARD,
                                    padding=8,
                                    border_radius=16,
                                ),
                                ft.Text(user.get("status_text") or "Set a custom status...", size=12, color="#9CA3AF"),
                            ],
                            spacing=4,
                        ),
                    ],
                    spacing=14,
                ),
                ft.Column(
                    [
                        ft.Text(display_name(), size=24, weight=ft.FontWeight.BOLD, color="white"),
                        ft.Text(f"{user.get('name', '')}  •  @{user.get('username', '')}", size=13, color="#9CA3AF"),
                        ft.Text(user.get("email", ""), size=12, color="#6B7280"),
                    ],
                    spacing=2,
                ),
                ft.Row(badges_list, spacing=6),
                ft.Container(content=ft.Row([e_txt], alignment=ft.MainAxisAlignment.CENTER), bgcolor=ACCENT, height=44, border_radius=10, on_click=toggle_edit),
                e_box,
                ft.Container(
                    content=ft.Column([ft.Text("ABOUT ME", size=11, weight=ft.FontWeight.BOLD, color="#9CA3AF"), ft.Text(user.get("bio") or "No bio set", size=14, color="white")], spacing=6),
                    bgcolor=BG_CARD,
                    padding=15,
                    border_radius=12,
                ),
                ft.Container(
                    content=ft.Row([ft.Text("Log Out", color=DANGER, size=15, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.CENTER),
                    bgcolor=BG_CARD,
                    height=46,
                    border_radius=12,
                    on_click=do_logout,
                ),
            ],
        )
        page.add(ft.Column([body, bottom_nav()], expand=True, spacing=0))
        page.update()

    def show_chat(code="GLOBAL", sname="Xtra Global", ch="general"):
        state["run"] = False
        time.sleep(0.05)
        state["code"], state["sname"], state["ch"], state["tab"] = code, sname, ch, "chat"
        state["run"], state["last_sig"] = True, ""

        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH

        msgs = ft.ListView(expand=True, spacing=10, padding=12, auto_scroll=True)
        msgs.controls.append(ft.Text("Loading messages...", color="#9CA3AF", size=13))
        m_in = ft.TextField(hint_text=f"Message #{ch}...", bgcolor=BG_INPUT, color="white", border_color=BG_INPUT, border_radius=20, expand=True)

        def delete_msg(msg_id):
            if not msg_id:
                return
            try:
                requests.delete(f"{FIREBASE_DB_URL.rstrip('/')}/servers/{code}/messages/{ch}/{msg_id}.json", timeout=10)
                state["last_sig"] = ""
            except Exception:
                pass

        def clear_channel(e):
            if not is_owner():
                return
            try:
                requests.delete(f"{FIREBASE_DB_URL.rstrip('/')}/servers/{code}/messages/{ch}.json", timeout=10)
                state["last_sig"] = ""
                msgs.controls.clear()
                msgs.controls.append(ft.Text(f"Channel #{ch} cleared by Owner.", color=GOLD, size=13))
                page.update()
            except Exception:
                pass

        def make_bubble(msg_id, m):
            sender = m.get("user", "Unknown")
            text = m.get("text", "")
            ts = m.get("ts", 0)
            m_uid = m.get("uid", "")
            m_owner = m.get("owner", False)

            me = (m_uid == user["uid"]) or (sender == display_name())
            can_delete = me or is_owner()
            t_str = format_time(ts)

            name_label = f"👑 {sender}" if m_owner else sender
            name_color = GOLD if m_owner else (CYAN if me else "#A78BFA")

            right_items = [ft.Text(t_str, size=10, color="#9CA3AF")]
            if can_delete and msg_id:
                right_items.append(
                    ft.Container(
                        content=ft.Text("🗑", size=13, color=DANGER),
                        padding=4,
                        on_click=lambda e, mid=msg_id: delete_msg(mid),
                    )
                )

            return ft.Container(
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(name_label, size=12, weight=ft.FontWeight.BOLD, color=name_color),
                                ft.Row(right_items, spacing=6),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Text(text, size=14, color="white"),
                    ],
                    spacing=3,
                ),
                bgcolor=BG_INPUT if me else BG_CARD,
                padding=10,
                border_radius=12,
            )

        def fetch(sc, channel):
            db = FIREBASE_DB_URL.rstrip("/")
            while state["run"] and state["code"] == sc and state["ch"] == channel:
                try:
                    res = requests.get(f"{db}/servers/{sc}/messages/{channel}.json", timeout=10).json()
                    if isinstance(res, dict) and "error" in res:
                        msgs.controls.clear()
                        msgs.controls.append(ft.Text(f"Firebase Error: {res['error']}", color=DANGER, size=13))
                        page.update()
                    else:
                        pairs = [(k, v) for k, v in res.items() if isinstance(v, dict)] if isinstance(res, dict) else []
                        pairs.sort(key=lambda x: x[1].get("ts", 0))
                        sig = f"{len(pairs)}_{pairs[-1][0] if pairs else 'empty'}"
                        if sig != state["last_sig"]:
                            state["last_sig"] = sig
                            msgs.controls.clear()
                            if not pairs:
                                msgs.controls.append(ft.Text(f"Welcome to #{channel} in {sname}! Pehla message bhejein.", color="#9CA3AF", size=13))
                            else:
                                for mid, m in pairs[-50:]:
                                    msgs.controls.append(make_bubble(mid, m))
                            page.update()
                except Exception as ex:
                    if not state["last_sig"]:
                        msgs.controls.clear()
                        msgs.controls.append(ft.Text(f"Network error: {ex}", color=DANGER, size=13))
                        page.update()
                time.sleep(2)

        def send(e):
            txt = (m_in.value or "").strip()
            if not txt:
                return
            now = int(time.time())
            m_in.value = ""
            page.update()
            payload = {
                "uid": user["uid"],
                "user": display_name(),
                "owner": is_owner(),
                "text": txt,
                "ts": now,
            }
            try:
                r = requests.post(f"{FIREBASE_DB_URL.rstrip('/')}/servers/{code}/messages/{ch}.json", json=payload, timeout=10).json()
                if isinstance(r, dict) and "name" in r:
                    if state["last_sig"] in ("", "0_empty"):
                        msgs.controls.clear()
                    msgs.controls.append(make_bubble(r["name"], payload))
                    page.update()
            except Exception as ex:
                msgs.controls.append(ft.Text(f"Send error: {ex}", color=DANGER, size=12))
                page.update()

        def join_vc(e):
            try:
                page.launch_url(f"https://meet.jit.si/XtraChat_VC_{code.replace('-', '_')}")
            except Exception:
                pass

        rail = [ft.Container(height=34)]
        for s in servers:
            act = s["code"] == code
            rail.append(
                ft.Container(
                    content=ft.Text(s["name"][:2].upper(), color="white", size=14, weight=ft.FontWeight.BOLD),
                    width=46,
                    height=46,
                    bgcolor=ACCENT if act else BG_CARD,
                    border_radius=14 if act else 23,
                    alignment=ft.Alignment(0, 0),
                    on_click=lambda e, sc=s["code"], sn=s["name"]: show_chat(sc, sn, "general"),
                )
            )
        rail.append(ft.Container(content=ft.Text("+", color=ONLINE, size=24, weight=ft.FontWeight.BOLD), width=46, height=46, bgcolor=BG_CARD, border_radius=23, alignment=ft.Alignment(0, 0), on_click=lambda e: show_server_modal()))

        pills = [
            ft.Container(
                content=ft.Text(f"#{c}", size=12, color="white" if c == ch else "#9CA3AF", weight=ft.FontWeight.BOLD),
                bgcolor=ACCENT if c == ch else BG_INPUT,
                padding=8,
                border_radius=8,
                on_click=lambda e, c_id=c: show_chat(code, sname, c_id),
            )
            for c in DEFAULT_CHANNELS
        ]

        header_actions = [
            ft.Container(content=ft.Text("🔊 VC", color="white", size=12, weight=ft.FontWeight.BOLD), bgcolor=ONLINE, padding=8, border_radius=8, on_click=join_vc),
        ]
        if is_owner():
            header_actions.insert(
                0,
                ft.Container(content=ft.Text("Clear", color="white", size=12, weight=ft.FontWeight.BOLD), bgcolor=DANGER, padding=8, border_radius=8, on_click=clear_channel),
            )

        header = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=28),
                    ft.Row(
                        [
                            ft.Column([ft.Text(sname, size=16, weight=ft.FontWeight.BOLD, color="white"), ft.Text(f"Code: {code}", size=11, color=CYAN)], spacing=1),
                            ft.Row(header_actions, spacing=6),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Row(pills, spacing=6),
                ],
                spacing=8,
            ),
            bgcolor=BG_CARD,
            padding=12,
        )

        inp = ft.Container(
            content=ft.Row(
                [
                    m_in,
                    ft.Container(content=ft.Text("➤", color="white", size=18, weight=ft.FontWeight.BOLD), bgcolor=ACCENT, width=44, height=44, border_radius=22, alignment=ft.Alignment(0, 0), on_click=send),
                ],
                spacing=8,
            ),
            bgcolor=BG_CARD,
            padding=8,
        )

        left = ft.Container(content=ft.ListView(controls=rail, spacing=12), width=64, bgcolor=BG_RAIL, padding=8)
        chat = ft.Column([header, msgs, inp], expand=True, spacing=0)
        page.add(ft.Column([ft.Row([left, chat], expand=True, spacing=0), bottom_nav()], expand=True, spacing=0))
        page.update()
        threading.Thread(target=fetch, args=(code, ch), daemon=True).start()

    def show_auth():
        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        is_reg = False
        sub = ft.Text("Welcome back!", size=14, color="#9CA3AF")
        u_in = ft.TextField(label="Username", visible=False, bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        e_in = ft.TextField(label="Email", bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        p_in = ft.TextField(label="Password", password=True, can_reveal_password=True, bgcolor=BG_INPUT, color="white", border_color=BG_INPUT)
        st = ft.Text("", color=DANGER, size=13)
        btn_t = ft.Text("Log In", color="white", size=16, weight=ft.FontWeight.BOLD)
        tog_t = ft.Text("Need an account? Register", color=CYAN, size=13)

        def auth(e):
            em = (e_in.value or "").strip()
            pw = (p_in.value or "").strip()
            un = (u_in.value or "").strip()
            if not em or not pw:
                st.color, st.value = DANGER, "Email aur Password bharna zaroori hai."
                page.update()
                return
            url = f"https://identitytoolkit.googleapis.com/v1/accounts:{'signUp' if is_reg else 'signInWithPassword'}?key={FIREBASE_API_KEY}"
            try:
                res = requests.post(url, json={"email": em, "password": pw, "returnSecureToken": True}, timeout=15).json()
            except Exception as ex:
                st.color, st.value = DANGER, f"Network error: {ex}"
                page.update()
                return
            if "error" in res:
                st.color, st.value = DANGER, f"Error: {res['error']['message']}"
                page.update()
            else:
                user["uid"] = res.get("localId", "guest")
                if is_reg and un:
                    try:
                        requests.post(f"https://identitytoolkit.googleapis.com/v1/accounts:update?key={FIREBASE_API_KEY}", json={"idToken": res["idToken"], "displayName": un, "returnSecureToken": False}, timeout=10)
                    except Exception:
                        pass
                    user["name"], user["nickname"], user["username"] = un, un, un.lower().replace(" ", "_")
                else:
                    dn = res.get("displayName") or em.split("@")[0]
                    user["name"], user["nickname"], user["username"] = dn, dn, dn.lower().replace(" ", "_")
                user["email"] = em
                load_profile_from_db()
                save_session(user)
                load_servers()
                show_chat("GLOBAL", "Xtra Global", "general")

        def forgot(e):
            em = (e_in.value or "").strip()
            if not em:
                st.color, st.value = DANGER, "Pehle Email dalein."
                page.update()
                return
            try:
                res = requests.post(f"https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key={FIREBASE_API_KEY}", json={"requestType": "PASSWORD_RESET", "email": em}, timeout=15).json()
                st.color = DANGER if "error" in res else ONLINE
                st.value = f"Error: {res['error']['message']}" if "error" in res else "Reset link email par bhej diya gaya hai!"
            except Exception as ex:
                st.color, st.value = DANGER, f"Network error: {ex}"
            page.update()

        def toggle(e):
            nonlocal is_reg
            is_reg = not is_reg
            u_in.visible = is_reg
            sub.value = "Create an account" if is_reg else "Welcome back!"
            btn_t.value = "Register" if is_reg else "Log In"
            tog_t.value = "Already have an account? Log In" if is_reg else "Need an account? Register"
            st.value = ""
            page.update()

        page.add(
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Xtra Chat", size=26, weight=ft.FontWeight.BOLD, color="white"),
                        sub,
                        u_in,
                        e_in,
                        p_in,
                        ft.Container(content=ft.Text("Forgot your password?", color=CYAN, size=13), padding=4, on_click=forgot),
                        ft.Container(content=ft.Row([btn_t], alignment=ft.MainAxisAlignment.CENTER), bgcolor=ACCENT, width=300, height=46, border_radius=10, on_click=auth),
                        st,
                        ft.Container(content=tog_t, padding=4, on_click=toggle),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                ),
                padding=24,
                width=340,
                bgcolor=BG_CARD,
                border_radius=16,
            )
        )
        page.update()

    saved = load_session()
    if saved:
        user.update(saved)
        load_profile_from_db()
        load_servers()
        show_chat("GLOBAL", "Xtra Global", "general")
    else:
        show_auth()


ft.run(main)
