import flet as ft

def main(page: ft.Page):
    page.title = "Happy Birthday Nency!"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#1a1025"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 20
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # ==========================================
    # 1. BACKGROUND MUSIC SETUP
    # ==========================================
    bday_music = ft.Audio(
        src="bday_music.mp3",  # assets folder se load hoga
        autoplay=False,
        volume=0.8,
        release_mode=ft.audio.ReleaseMode.LOOP  # Song repeat hota rahega
    )
    page.overlay.append(bday_music)
    is_playing = [False]

    def toggle_music(e):
        if is_playing[0]:
            bday_music.pause()
            music_btn.text = "Play Music 🎵"
            is_playing[0] = False
        else:
            bday_music.resume()
            music_btn.text = "Pause Music ⏸️"
            is_playing[0] = True
        page.update()

    music_btn = ft.ElevatedButton(
        text="Pause Music ⏸️",
        bgcolor="#9b5de5",
        color="#ffffff",
        on_click=toggle_music
    )

    # ==========================================
    # 2. REASONS LIST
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
    # 3. MAIN CELEBRATION SCREEN
    # ==========================================
    def show_main_screen(e):
        page.controls.clear()

        # Surprise khulte hi music start karein
        bday_music.play()
        is_playing[0] = True

        # --- Virtual Cake ---
        candles_lit = [True]
        cake_emoji = ft.Text("🕯️🕯️🕯️\n🎂", size=55, text_align=ft.TextAlign.CENTER)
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
            on_click=toggle_candles
        )

        cake_card = ft.Container(
            bgcolor="#2d1b3d",
            border_radius=16,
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

        # --- Photo Gallery (Memories) ---
        photo_gallery = ft.Container(
            bgcolor="#2d1b3d",
            border_radius=16,
            padding=20,
            width=340,
            content=ft.Column(
                [
                    ft.Text("📸 Best Memories", size=20, weight=ft.FontWeight.BOLD, color="#ff85b3"),
                    ft.Row(
                        [
                            ft.Image(src="photo1.jpg", width=260, height=260, fit=ft.ImageFit.COVER, border_radius=12),
                            ft.Image(src="photo2.jpg", width=260, height=260, fit=ft.ImageFit.COVER, border_radius=12),
                        ],
                        scroll=ft.ScrollMode.AUTO,  # Side me swipe karne ke liye
                        spacing=12
                    ),
                    ft.Text("Swipe karke aur photos dekho 👉", size=12, color="#e0c3fc")
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10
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
            border_radius=16,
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

        # --- Interactive Reasons ---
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
            border_radius=16,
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
                        on_click=next_reason
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12
            )
        )

        page.add(
            ft.Column(
                [
                    ft.Container(height=10),
                    ft.Text("🎉 Happy Birthday Nency! 🎉", size=28, weight=ft.FontWeight.BOLD, color="#ff4d8d", text_align=ft.TextAlign.CENTER),
                    ft.Text("6 Saal ki Masti, Ladai aur Pyaar ✨", size=14, color="#e0c3fc", text_align=ft.TextAlign.CENTER),
                    music_btn,
                    cake_card,
                    photo_gallery,
                    letter_card,
                    reason_card,
                    ft.Container(height=20),
                    ft.Text("Made with ❤️ specially for Nency", size=12, color="#b892ff")
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18
            )
        )
        page.update()

    # ==========================================
    # 4. WELCOME SURPRISE SCREEN
    # ==========================================
    welcome_screen = ft.Container(
        expand=True,
        alignment=ft.alignment.center,
        padding=20,
        content=ft.Column(
            [
                ft.Container(height=60),
                ft.Text("🎁", size=90),
                ft.Text("Hey Nency!", size=32, weight=ft.FontWeight.BOLD, color="#ff85b3"),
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
                    height=50,
                    width=240,
                    on_click=show_main_screen
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=15
        )
    )

    page.add(welcome_screen)

# assets_dir="assets" likhna zaroori hai taaki photos aur mp3 load hon
ft.app(target=main, assets_dir="assets")
