import flet as ft

def main(page: ft.Page):
    page.title = "Happy Birthday Nency!"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#1a1025"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 20
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # ==========================================
    # 1. REASONS LIST (6 Saal ki Masti & Ladai)
    # ==========================================
    reasons = [
        "1. 6 saal ho gaye, par hamari ladai aaj bhi WWE se kam nahi hoti! 😂",
        "2. Chahe kitna bhi jhagda ho jaye, tum hamesha meri sabse best choti behan rahogi. 💖",
        "3. Tumhari smile pure din ka mood theek kar deti hai. ✨",
        "4. Bina wajah gussa hone me tum number 1 ho, par manane me bhi sabse cute ho! 😜",
        "5. Har mushkil aur masti me tumhara saath hona sabse special hai. 🌟",
        "6. Duniya ki sabse best, thodi si shaitaan, aur sabse pyaari behan — Nency! 👑"
    ]
    reason_index = [0]

    # ==========================================
    # 2. MAIN CELEBRATION SCREEN
    # ==========================================
    def show_main_screen(e):
        page.controls.clear()

        # --- Virtual Cake ---
        candles_lit = [True]
        cake_emoji = ft.Text("🕯️🕯️🕯️\n🎂", size=58, text_align=ft.TextAlign.CENTER)
        cake_status = ft.Text(
            "Aankhein band karo, wish maango aur candles bujhao!",
            size=14,
            color="#e0c3fc",
            text_align=ft.TextAlign.CENTER
        )

        def toggle_candles(ev):
            if candles_lit[0]:
                candles_lit[0] = False
                cake_emoji.value = "✨🎉✨\n🎂"
                cake_status.value = "Yayy! Happy Birthday Nency! Tumhari har wish puri ho! 🥳💖"
                blow_btn.text = "Candles wapas jalao 🔥"
            else:
                candles_lit[0] = True
                cake_emoji.value = "🕯️🕯️🕯️\n🎂"
                cake_status.value = "Ek aur wish maang lo! ✨"
                blow_btn.text = "Blow Candles 💨"
            page.update()

        blow_btn = ft.ElevatedButton(
            text="Blow Candles 💨",
            bgcolor="#ff4d8d",
            color="#ffffff",
            height=45,
            on_click=toggle_candles
        )

        cake_card = ft.Container(
            bgcolor="#2d1b3d",
            border=ft.border.all(1, "#ff4d8d"),
            border_radius=18,
            padding=20,
            width=340,
            content=ft.Column(
                [
                    ft.Text("Make a Wish! 🎂", size=20, weight=ft.FontWeight.BOLD, color="#ff85b3"),
                    cake_emoji,
                    cake_status,
                    blow_btn
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12
            )
        )

        # --- Special Birthday Letter ---
        letter_text = (
            "Dear Nency,\n\n"
            "Happy Birthday meri pyaari choti behan! 🎉💖\n\n"
            "Dekhte hi dekhte 6 saal ho gaye tumhe meri behan bane hue. "
            "In 6 saalo me humne jitni ladaiyan ki hain, shayad hi kisi aur ne ki hongi — "
            "choti-choti baaton par jhagadna, ek dusre ko chidhana, aur phir thodi der baad "
            "sab bhool kar wapas saath hasna.\n\n"
            "Sach kahu toh tumhare bina sab kuch adhura lagta hai. Chahe hum kitna bhi lad lein, "
            "tum hamesha meri sabse special aur favourite rahogi. Bhagwan kare tum hamesha aise hi "
            "hasti raho, khush raho aur life me bohot aage badho.\n\n"
            "Once again, Happy Birthday Nency! 🎂✨\n"
            "Party banti hai ab! 🍕🍫"
        )

        letter_card = ft.Container(
            bgcolor="#2d1b3d",
            border=ft.border.all(1, "#9b5de5"),
            border_radius=18,
            padding=20,
            width=340,
            content=ft.Column(
                [
                    ft.Text("💌 Ek Chota Sa Letter", size=20, weight=ft.FontWeight.BOLD, color="#ff85b3"),
                    ft.Text(letter_text, size=15, color="#f5e6ff")
                ],
                spacing=10
            )
        )

        # --- Interactive Reasons Section ---
        reason_display = ft.Text(
            "Niche button dabao aur dekho tum kyun special ho 👇",
            size=15,
            color="#ffffff",
            text_align=ft.TextAlign.CENTER
        )

        def next_reason(ev):
            reason_display.value = reasons[reason_index[0]]
            reason_index[0] = (reason_index[0] + 1) % len(reasons)
            page.update()

        reason_card = ft.Container(
            bgcolor="#2d1b3d",
            border=ft.border.all(1, "#ff85b3"),
            border_radius=18,
            padding=20,
            width=340,
            content=ft.Column(
                [
                    ft.Text("💖 Why You're The Best", size=20, weight=ft.FontWeight.BOLD, color="#ff85b3"),
                    reason_display,
                    ft.ElevatedButton(
                        text="Next Reason ✨",
                        bgcolor="#9b5de5",
                        color="#ffffff",
                        height=45,
                        on_click=next_reason
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12
            )
        )

        # --- Main Screen Layout ---
        page.add(
            ft.Column(
                [
                    ft.Container(height=10),
                    ft.Text(
                        "🎉 Happy Birthday Nency! 🎉",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color="#ff4d8d",
                        text_align=ft.TextAlign.CENTER
                    ),
                    ft.Text(
                        "6 Saal ki Masti, Ladai aur Pyaar ✨",
                        size=14,
                        color="#e0c3fc",
                        text_align=ft.TextAlign.CENTER
                    ),
                    ft.Container(height=8),
                    cake_card,
                    letter_card,
                    reason_card,
                    ft.Container(height=20),
                    ft.Text("Made with ❤️ specially for Nency", size=12, color="#b892ff"),
                    ft.Container(height=15),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18
            )
        )
        page.update()

    # ==========================================
    # 3. WELCOME SURPRISE SCREEN
    # ==========================================
    welcome_screen = ft.Container(
        expand=True,
        alignment=ft.alignment.center,
        padding=20,
        content=ft.Column(
            [
                ft.Container(height=70),
                ft.Text("🎁", size=95),
                ft.Text(
                    "Hey Nency!",
                    size=34,
                    weight=ft.FontWeight.BOLD,
                    color="#ff85b3"
                ),
                ft.Text(
                    "Tumhare liye ek chota sa birthday surprise hai...",
                    size=16,
                    color="#e0c3fc",
                    text_align=ft.TextAlign.CENTER
                ),
                ft.Container(height=20),
                ft.ElevatedButton(
                    text="Open Your Surprise ✨",
                    bgcolor="#ff4d8d",
                    color="#ffffff",
                    height=52,
                    width=250,
                    on_click=show_main_screen
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=15
        )
    )

    page.add(welcome_screen)

ft.app(target=main)
