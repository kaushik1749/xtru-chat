import flet as ft
import requests

FIREBASE_API_KEY = "AIzaSyB40Ur3Jx-UdY37B0NuH2KCeI8IolSjkOc"

def main(page: ft.Page):
    page.title = "Xtra Chat"
    page.bgcolor = "#313338"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    is_register = False

    title_text = ft.Text("Welcome back!", size=24, weight=ft.FontWeight.BOLD, color="white")
    username_field = ft.TextField(
        label="Username",
        visible=False,
        bgcolor="#1E1F22",
        color="white",
        border_color="#1E1F22",
    )
    email_field = ft.TextField(
        label="Email",
        bgcolor="#1E1F22",
        color="white",
        border_color="#1E1F22",
    )
    password_field = ft.TextField(
        label="Password",
        password=True,
        can_reveal_password=True,
        bgcolor="#1E1F22",
        color="white",
        border_color="#1E1F22",
    )
    status_text = ft.Text("", color="#F23F42", size=13)

    submit_label = ft.Text("Log In", color="white", size=16, weight=ft.FontWeight.BOLD)
    toggle_label = ft.Text("Need an account? Register", color="#00A8FC", size=13)

    def firebase_auth(e):
        email = (email_field.value or "").strip()
        password = (password_field.value or "").strip()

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

            if "error" in res:
                status_text.color = "#F23F42"
                status_text.value = f"Error: {res['error']['message']}"
            else:
                status_text.color = "#23A559"
                status_text.value = "Account created!" if is_register else "Login successful!"
        except Exception as ex:
            status_text.color = "#F23F42"
            status_text.value = f"Network error: {ex}"
        page.update()

    def forgot_password(e):
        email = (email_field.value or "").strip()
        if not email:
            status_text.color = "#F23F42"
            status_text.value = "Reset link ke liye pehle apna Email dalein."
            page.update()
            return

        url = f"https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key={FIREBASE_API_KEY}"
        try:
            res = requests.post(
                url,
                json={"requestType": "PASSWORD_RESET", "email": email},
                timeout=15,
            ).json()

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

    forgot_btn = ft.Container(
        content=ft.Text("Forgot your password?", color="#00A8FC", size=13),
        padding=5,
        on_click=forgot_password,
    )

    toggle_btn = ft.Container(
        content=toggle_label,
        padding=5,
        on_click=toggle_mode,
    )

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

ft.run(main)
