import flet as ft
import requests
import threading
import time

FIREBASE_API_KEY = "AIzaSyB40Ur3Jx-UdY37B0NuH2KCeI8IolSjkOc"
FIREBASE_DB_URL = "https://xtra-chat-eac08-default-rtdb.firebaseio.com"

def main(page: ft.Page):
    page.title = "Xtra Chat"
    page.bgcolor = "#313338"
    page.padding = 0

    current_user = {"name": "User", "email": ""}
    chat_active = {"running": False}
    last_msg_count = {"count": 0}

    # --- CHAT SCREEN ---
    def show_chat_screen():
        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
        chat_active["running"] = True
        last_msg_count["count"] = 0

        messages_list = ft.ListView(expand=True, spacing=10, padding=15, auto_scroll=True)
        msg_input = ft.TextField(
            hint_text="Message #general...",
            bgcolor="#383A40",
            color="white",
            border_color="#383A40",
            border_radius=8,
            expand=True,
        )

        def fetch_messages():
            db_url = FIREBASE_DB_URL.rstrip("/")
            while chat_active["running"]:
                try:
                    res = requests.get(f"{db_url}/messages.json", timeout=10).json()
                    if isinstance(res, dict):
                        items = list(res.values())
                        if len(items) != last_msg_count["count"]:
                            last_msg_count["count"] = len(items)
                            messages_list.controls.clear()
                            for m in items[-50:]:
                                sender = m.get("user", "Unknown")
                                text = m.get("text", "")
                                messages_list.controls.append(
                                    ft.Container(
                                        content=ft.Column(
                                            [
                                                ft.Text(sender, size=13, weight=ft.FontWeight.BOLD, color="#5865F2"),
                                                ft.Text(text, size=15, color="white"),
                                            ],
                                            spacing=2,
                                        ),
                                        bgcolor="#2B2D31",
                                        padding=10,
                                        border_radius=8,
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
                    f"{db_url}/messages.json",
                    json={"user": current_user["name"], "text": text, "ts": int(time.time())},
                    timeout=10,
                )
            except Exception:
                pass

        def logout(e):
            chat_active["running"] = False
            show_auth_screen()

        top_spacer = ft.Container(height=35, bgcolor="#2B2D31")
        header = ft.Container(
            content=ft.Row(
                [
                    ft.Text("# general", size=18, weight=ft.FontWeight.BOLD, color="white"),
                    ft.Container(
                        content=ft.Text("Logout", color="#F23F42", size=13, weight=ft.FontWeight.BOLD),
                        padding=8,
                        on_click=logout,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            bgcolor="#2B2D31",
            padding=15,
        )

        send_btn = ft.Container(
            content=ft.Text("Send", color="white", weight=ft.FontWeight.BOLD),
            bgcolor="#5865F2",
            padding=14,
            border_radius=8,
            on_click=send_message,
        )

        input_bar = ft.Container(
            content=ft.Row([msg_input, send_btn], spacing=8),
            bgcolor="#2B2D31",
            padding=10,
        )

        page.add(ft.Column([top_spacer, header, messages_list, input_bar], expand=True, spacing=0))
        page.update()
        threading.Thread(target=fetch_messages, daemon=True).start()

    # --- LOGIN / REGISTER SCREEN ---
    def show_auth_screen():
        page.controls.clear()
        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        is_register = False

        title_text = ft.Text("Welcome back!", size=24, weight=ft.FontWeight.BOLD, color="white")
        username_field = ft.TextField(label="Username", visible=False, bgcolor="#1E1F22", color="white", border_color="#1E1F22")
        email_field = ft.TextField(label="Email", bgcolor="#1E1F22", color="white", border_color="#1E1F22")
        password_field = ft.TextField(label="Password", password=True, can_reveal_password=True, bgcolor="#1E1F22", color="white", border_color="#1E1F22")
        status_text = ft.Text("", color="#F23F42", size=13)

        submit_label = ft.Text("Log In", color="white", size=16, weight=ft.FontWeight.BOLD)
        toggle_label = ft.Text("Need an account? Register", color="#00A8FC", size=13)

        def firebase_auth(e):
            email = (email_field.value or "").strip()
            password = (password_field.value or "").strip()
            uname = (username_field.value or "").strip()

            if not email or not password:
                status_text.color = "#F23F42"
                status_text.value = "Email aur Password dono bharna zaroori hai."
                page.update()
                return

            if is_register:
                url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_API_KEY}"
            else:
                url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"

            try:
                res = requests.post(
                    url,
                    json={"email": email, "password": password, "returnSecureToken": True},
                    timeout=15,
                ).json()
            except Exception as ex:
                status_text.color = "#F23F42"
                status_text.value = f"Network error: {ex}"
                page.update()
                return

            if "error" in res:
                status_text.color = "#F23F42"
                status_text.value = f"Error: {res['error']['message']}"
                page.update()
            else:
                if is_register and uname:
                    try:
                        requests.post(
                            f"https://identitytoolkit.googleapis.com/v1/accounts:update?key={FIREBASE_API_KEY}",
                            json={"idToken": res["idToken"], "displayName": uname, "returnSecureToken": False},
                            timeout=10,
                        )
                    except Exception:
                        pass
                    current_user["name"] = uname
                else:
                    current_user["name"] = res.get("displayName") or email.split("@")[0]

                current_user["email"] = email
                show_chat_screen()

        def forgot_password(e):
            email = (email_field.value or "").strip()
            if not email:
                status_text.color = "#F23F42"
                status_text.value = "Reset link ke liye pehle apna Email dalein."
                page.update()
                return

            url = f"https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key={FIREBASE_API_KEY}"
            try:
                res = requests.post(url, json={"requestType": "PASSWORD_RESET", "email": email}, timeout=15).json()
                if "error" in res:
                    status_text.color = "#F23F42"
                    status_text.value = f"Error: {res['error']['message']}"
                else:
                    status_text.color = "#23A559"
                    status_text.value = "Password reset link aapke email par bhej diya gaya hai!"
            except Exception as ex:
                status_text.color = "#F23F42"
                status_text.value = f"Network error: {ex}"
            page.update()

        def toggle_mode(e):
            nonlocal is_register
            is_register = not is_register
            username_field.visible = is_register
            title_text.value = "Create an account" if is_register else "Welcome back!"
            submit_label.value = "Register" if is_register else "Log In"
            toggle_label.value = "Already have an account? Log In" if is_register else "Need an account? Register"
            status_text.value = ""
            page.update()

        submit_btn = ft.Container(
            content=ft.Row([submit_label], alignment=ft.MainAxisAlignment.CENTER),
            bgcolor="#5865F2",
            width=300,
            height=45,
            border_radius=6,
            on_click=firebase_auth,
        )
        forgot_btn = ft.Container(content=ft.Text("Forgot your password?", color="#00A8FC", size=13), padding=5, on_click=forgot_password)
        toggle_btn = ft.Container(content=toggle_label, padding=5, on_click=toggle_mode)

        card = ft.Container(
            content=ft.Column(
                [title_text, username_field, email_field, password_field, forgot_btn, submit_btn, status_text, toggle_btn],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            padding=25,
            width=350,
            bgcolor="#2B2D31",
            border_radius=10,
        )
        page.add(card)
        page.update()

    show_auth_screen()

ft.run(main)
