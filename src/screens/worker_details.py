"""Worker Profile Details screen matching activity_worker_details.xml."""

from __future__ import annotations

import flet as ft

from i18n import localized_field, t
from state import AppState
from theme import (
    ACCENT_LIME,
    BG_DARK,
    CARD_BORDER,
    CARD_DARK,
    CARD_SELECTED_ORANGE,
    INPUT_BG,
    ORANGE_PRIMARY,
    STATUS_GRAY,
    STATUS_GREEN,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    card_container,
    circle_icon_button,
    show_toast,
)


def build_worker_details_screen(
    page: ft.Page,
    state: AppState,
    url_launcher: ft.UrlLauncher,
) -> ft.Control:
    """Build the 6-card Worker Profile Details screen."""
    lang = state.lang
    worker = state.get_worker(state.selected_worker_id)
    if not worker and state.workers:
        worker = state.workers[0]
    if not worker:
        return ft.Container(
            expand=True,
            bgcolor=BG_DARK,
            alignment=ft.Alignment.CENTER,
            content=ft.Text("Worker not found", color=TEXT_PRIMARY),
        )

    name = localized_field(worker, "name", lang)
    trade = localized_field(worker, "trade", lang)
    location = localized_field(worker, "location", lang)
    is_avail = bool(worker.get("available"))
    status_label = t(
        lang, "status_available_for_work" if is_avail else "status_not_available"
    )
    dot_color = STATUS_GREEN if is_avail else STATUS_GRAY
    phone = worker.get("phone", "+919876543210")

    async def handle_call(_):
        show_toast(page, f"Dialing {name} ({phone})...")
        try:
            await url_launcher.launch_url(f"tel:{phone}")
        except Exception:
            pass

    async def handle_whatsapp(_):
        digits = "".join(ch for ch in phone if ch.isdigit())
        show_toast(page, f"Opening WhatsApp chat with {name}...")
        try:
            await url_launcher.launch_url(f"https://wa.me/{digits}")
        except Exception:
            pass

    card_1 = card_container(
        ft.Column(
            spacing=0,
            controls=[
                ft.Row(
                    spacing=16,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    controls=[
                        ft.Container(
                            width=72,
                            height=72,
                            border_radius=36,
                            bgcolor=INPUT_BG,
                            border=ft.Border.all(2, ORANGE_PRIMARY),
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(ft.Icons.PERSON, color=ACCENT_LIME, size=36),
                        ),
                        ft.Column(
                            expand=True,
                            spacing=4,
                            controls=[
                                ft.Text(
                                    name,
                                    color=TEXT_PRIMARY,
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(trade, color=TEXT_SECONDARY, size=14),
                                ft.Container(height=2),
                                ft.Container(
                                    padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                                    border_radius=16,
                                    bgcolor=CARD_DARK,
                                    border=ft.Border.all(1, CARD_BORDER),
                                    content=ft.Row(
                                        tight=True,
                                        spacing=6,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            ft.Container(
                                                width=8,
                                                height=8,
                                                border_radius=4,
                                                bgcolor=dot_color,
                                            ),
                                            ft.Text(
                                                status_label,
                                                color=TEXT_PRIMARY,
                                                size=12,
                                                weight=ft.FontWeight.W_500,
                                            ),
                                        ],
                                    ),
                                ),
                            ],
                        ),
                    ],
                ),
                ft.Container(height=16),
                ft.Container(height=1, bgcolor=CARD_BORDER),
                ft.Container(height=14),
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(ft.Icons.STAR, color="#FACC15", size=18),
                        ft.Container(width=6),
                        ft.Text(
                            f"{worker.get('rating', 4.8)} ★",
                            color=TEXT_PRIMARY,
                            size=15,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Container(width=8),
                        ft.Text(
                            f"({worker.get('jobs_completed', 32)} jobs completed • 98% satisfaction)",
                            color=TEXT_SECONDARY,
                            size=13,
                            expand=True,
                        ),
                    ],
                ),
            ],
        ),
        padding=20,
    )

    quick_actions = ft.Row(
        spacing=12,
        controls=[
            ft.Container(
                expand=True,
                height=52,
                border_radius=26,
                bgcolor=ORANGE_PRIMARY,
                ink=True,
                on_click=lambda _: page.run_task(handle_call, None),
                alignment=ft.Alignment.CENTER,
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Icon(ft.Icons.PHONE, color=TEXT_PRIMARY, size=18),
                        ft.Text(
                            t(lang, "call_now"),
                            color=TEXT_PRIMARY,
                            size=15,
                            weight=ft.FontWeight.BOLD,
                        ),
                    ],
                ),
            ),
            ft.Container(
                expand=True,
                height=52,
                border_radius=26,
                bgcolor=CARD_DARK,
                border=ft.Border.all(1, CARD_BORDER),
                ink=True,
                on_click=lambda _: page.run_task(handle_whatsapp, None),
                alignment=ft.Alignment.CENTER,
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=6,
                    controls=[
                        ft.Icon(ft.Icons.CHAT, color=TEXT_PRIMARY, size=17),
                        ft.Text(
                            t(lang, "whatsapp_chat"),
                            color=TEXT_PRIMARY,
                            size=14,
                            weight=ft.FontWeight.W_500,
                        ),
                    ],
                ),
            ),
        ],
    )

    card_3 = card_container(
        ft.Column(
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Text(
                    t(lang, "rates_area_title"),
                    color=ORANGE_PRIMARY,
                    size=15,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Container(height=14),
                ft.Text(t(lang, "base_charge_label"), color=TEXT_SECONDARY, size=13),
                ft.Container(height=2),
                ft.Text(
                    f"₹{worker.get('hourly_rate', 350)} / hr",
                    color=ORANGE_PRIMARY,
                    size=22,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Container(height=16),
                ft.Text(t(lang, "service_area_label"), color=TEXT_SECONDARY, size=13),
                ft.Container(height=4),
                ft.Row(
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(ft.Icons.LOCATION_ON, color=TEXT_SECONDARY, size=16),
                        ft.Text(
                            f"{location} ({worker.get('radius_km', 15)} km travel radius)",
                            color=TEXT_PRIMARY,
                            size=15,
                            weight=ft.FontWeight.W_500,
                            expand=True,
                        ),
                    ],
                ),
            ],
        ),
        padding=20,
    )

    skill_chips = [
        ft.Container(
            height=32,
            padding=ft.Padding.symmetric(horizontal=12),
            border_radius=16,
            bgcolor=CARD_SELECTED_ORANGE,
            border=ft.Border.all(1.5, ORANGE_PRIMARY),
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                f"✓ {skill}",
                color=ORANGE_PRIMARY,
                size=12,
                weight=ft.FontWeight.W_500,
            ),
        )
        for skill in worker.get("skills", ["General Service"])
    ]

    card_4 = card_container(
        ft.Column(
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Text(
                    t(lang, "skills_title"),
                    color=ORANGE_PRIMARY,
                    size=15,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Row(wrap=True, spacing=8, run_spacing=8, controls=skill_chips),
            ],
        ),
        padding=20,
    )

    verified = bool(worker.get("verified", True))
    card_5 = card_container(
        ft.Column(
            spacing=6,
            controls=[
                ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            ft.Icons.CHECK_CIRCLE if verified else ft.Icons.VERIFIED_USER_OUTLINED,
                            color=ACCENT_LIME if verified else TEXT_SECONDARY,
                            size=24,
                        ),
                        ft.Text(
                            t(lang, "verified_title") if verified else "Standard Registered Profile",
                            color=ACCENT_LIME if verified else TEXT_PRIMARY,
                            size=15,
                            weight=ft.FontWeight.BOLD,
                            expand=True,
                        ),
                    ],
                ),
                ft.Text(
                    t(lang, "verified_desc")
                    if verified
                    else "Worker can upload Government ID from registration to unlock verified badge.",
                    color=TEXT_SECONDARY,
                    size=12,
                ),
            ],
        ),
        padding=18,
    )

    card_6 = card_container(
        ft.Column(
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Text(
                    t(lang, "about_worker"),
                    color=ORANGE_PRIMARY,
                    size=15,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    worker.get("bio", ""),
                    color=TEXT_PRIMARY,
                    size=14,
                ),
            ],
        ),
        padding=20,
    )

    return ft.Container(
        expand=True,
        bgcolor=BG_DARK,
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                ft.Container(
                    padding=ft.Padding.only(left=20, right=20, top=16, bottom=12),
                    content=ft.Row(
                        spacing=14,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            circle_icon_button(
                                ft.Icons.ARROW_BACK,
                                "Back",
                                on_click=lambda _: state.navigate("/dashboard"),
                            ),
                            ft.Text(
                                t(lang, "worker_details_title"),
                                color=TEXT_PRIMARY,
                                size=20,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    expand=True,
                    padding=ft.Padding.only(left=20, right=20, top=8, bottom=24),
                    content=ft.Column(
                        scroll=ft.ScrollMode.AUTO,
                        spacing=16,
                        controls=[card_1, quick_actions, card_3, card_4, card_5, card_6],
                    ),
                ),
            ],
        ),
    )
