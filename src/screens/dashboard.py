"""Live Radar Dashboard screen matching activity_dashboard.xml and item_worker.xml."""

from __future__ import annotations

import flet as ft

from i18n import localized_field, t
from state import AppState
from theme import (
    BG_DARK,
    CARD_BORDER,
    CARD_DARK,
    INPUT_BG,
    INPUT_BORDER,
    ORANGE_PRIMARY,
    STATUS_GRAY,
    STATUS_GREEN,
    TEXT_HINT,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    show_toast,
)


def build_dashboard_screen(
    page: ft.Page,
    state: AppState,
    url_launcher: ft.UrlLauncher,
) -> ft.Control:
    """Build the Work Connect Live Radar Dashboard with search, filters, and EN/TE/HI toggle."""
    lang = state.lang
    worker_list_col = ft.Column(scroll=ft.ScrollMode.AUTO, spacing=12, expand=True)
    filters_row = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=8)

    async def launch_call(worker: dict):
        phone = worker.get("phone", "")
        name = localized_field(worker, "name", state.lang)
        show_toast(page, f"Calling {name} ({phone})...")
        if phone:
            try:
                await url_launcher.launch_url(f"tel:{phone}")
            except Exception:
                pass

    def open_worker_details(worker_id: str):
        state.selected_worker_id = worker_id
        state.navigate("/worker-details")

    def switch_language(new_lang: str):
        def _handler(_):
            state.lang = new_lang
            state.navigate("/dashboard")

        return _handler

    def set_filter(filter_key: str):
        def _handler(_):
            state.status_filter = filter_key
            render_filters()
            render_workers()
            page.update()

        return _handler

    def on_search_change(e):
        state.search_query = (e.control.value or "").strip().lower()
        render_workers()
        page.update()

    def open_notifications(_):
        items = [
            ft.Container(
                padding=ft.Padding.symmetric(vertical=8, horizontal=10),
                border_radius=10,
                bgcolor=INPUT_BG,
                border=ft.Border.all(1, CARD_BORDER),
                content=ft.Text(msg, color=TEXT_PRIMARY, size=13),
            )
            for msg in state.notifications[:6]
        ]
        page.show_dialog(
            ft.AlertDialog(
                bgcolor=CARD_DARK,
                title=ft.Text("Notifications", color=TEXT_PRIMARY, weight=ft.FontWeight.BOLD),
                content=ft.Column(tight=True, spacing=8, controls=items),
                actions=[
                    ft.TextButton(
                        "Close",
                        on_click=lambda _: page.pop_dialog(),
                    )
                ],
            )
        )

    def render_filters():
        total = len(state.workers)
        avail = sum(1 for w in state.workers if w.get("available"))
        unavail = total - avail
        cur_lang = state.lang

        def chip(key: str, label: str, dot_color: str | None = None) -> ft.Container:
            active = state.status_filter == key
            controls = []
            if dot_color:
                controls.append(
                    ft.Container(
                        width=8,
                        height=8,
                        border_radius=4,
                        bgcolor=dot_color,
                    )
                )
            controls.append(
                ft.Text(
                    label,
                    color=TEXT_PRIMARY if active or key == "available" else TEXT_SECONDARY,
                    size=13,
                    weight=ft.FontWeight.BOLD if active else ft.FontWeight.W_500,
                )
            )
            return ft.Container(
                height=36,
                padding=ft.Padding.symmetric(horizontal=14),
                border_radius=18,
                bgcolor=ORANGE_PRIMARY if active else CARD_DARK,
                border=None if active else ft.Border.all(1, CARD_BORDER),
                alignment=ft.Alignment.CENTER,
                ink=True,
                on_click=set_filter(key),
                content=ft.Row(
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=controls,
                ),
            )

        filters_row.controls = [
            chip("all", t(cur_lang, "all_status_fmt", n=total)),
            chip("available", t(cur_lang, "available_status_fmt", n=avail), STATUS_GREEN),
            chip("unavailable", t(cur_lang, "not_available_status_fmt", n=unavail), STATUS_GRAY),
        ]

    def worker_card(worker: dict) -> ft.Container:
        cur_lang = state.lang
        is_avail = bool(worker.get("available"))
        name = localized_field(worker, "name", cur_lang)
        trade = localized_field(worker, "trade", cur_lang)
        location = localized_field(worker, "location", cur_lang)
        status_text = t(
            cur_lang, "status_available" if is_avail else "status_not_available"
        )
        dot_color = STATUS_GREEN if is_avail else STATUS_GRAY

        return ft.Container(
            bgcolor=CARD_DARK,
            border=ft.Border.all(1, CARD_BORDER),
            border_radius=16,
            padding=16,
            ink=True,
            on_click=lambda _, wid=worker["id"]: open_worker_details(wid),
            content=ft.Column(
                spacing=0,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                        controls=[
                            ft.Column(
                                expand=True,
                                spacing=2,
                                controls=[
                                    ft.Text(
                                        name,
                                        color=TEXT_PRIMARY,
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(trade, color=TEXT_SECONDARY, size=13),
                                ],
                            ),
                            ft.Container(
                                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                                border_radius=16,
                                bgcolor=CARD_DARK,
                                border=ft.Border.all(1, CARD_BORDER),
                                content=ft.Row(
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
                                            status_text,
                                            color=TEXT_PRIMARY,
                                            size=12,
                                            weight=ft.FontWeight.W_500,
                                        ),
                                    ],
                                ),
                            ),
                        ],
                    ),
                    ft.Container(height=12),
                    ft.Container(height=1, bgcolor=CARD_BORDER),
                    ft.Container(height=12),
                    ft.Row(
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(ft.Icons.STAR, color="#FACC15", size=16),
                            ft.Container(width=4),
                            ft.Text(
                                f"{worker.get('rating', 4.8)}",
                                color=TEXT_PRIMARY,
                                size=13,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Container(width=14),
                            ft.Icon(ft.Icons.LOCATION_ON, color=TEXT_SECONDARY, size=14),
                            ft.Container(width=4),
                            ft.Text(
                                location,
                                color=TEXT_SECONDARY,
                                size=13,
                                expand=True,
                            ),
                        ],
                    ),
                    ft.Container(height=10),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text(
                                f"₹{worker.get('hourly_rate', 350)} / hr",
                                color=ORANGE_PRIMARY,
                                size=14,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Container(
                                height=36,
                                padding=ft.Padding.symmetric(horizontal=16),
                                border_radius=18,
                                bgcolor=ORANGE_PRIMARY,
                                ink=True,
                                on_click=lambda _, w=worker: page.run_task(launch_call, w),
                                content=ft.Row(
                                    spacing=6,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    controls=[
                                        ft.Icon(ft.Icons.PHONE, color=TEXT_PRIMARY, size=14),
                                        ft.Text(
                                            t(cur_lang, "call_button"),
                                            color=TEXT_PRIMARY,
                                            size=13,
                                            weight=ft.FontWeight.BOLD,
                                        ),
                                    ],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
        )

    def render_workers():
        q = state.search_query
        f = state.status_filter
        filtered = []
        for w in state.workers:
            is_avail = bool(w.get("available"))
            if f == "available" and not is_avail:
                continue
            if f == "unavailable" and is_avail:
                continue
            if q:
                haystack = " ".join(
                    [
                        localized_field(w, "name", "en"),
                        localized_field(w, "name", state.lang),
                        localized_field(w, "trade", "en"),
                        localized_field(w, "trade", state.lang),
                        localized_field(w, "location", "en"),
                        localized_field(w, "location", state.lang),
                        w.get("category", ""),
                        " ".join(w.get("skills", [])),
                    ]
                ).lower()
                if q not in haystack:
                    continue
            filtered.append(w)

        if not filtered:
            worker_list_col.controls = [
                ft.Container(
                    padding=32,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text(t(state.lang, "no_workers"), color=TEXT_SECONDARY, size=14),
                )
            ]
        else:
            worker_list_col.controls = [worker_card(w) for w in filtered]

    def lang_pill(code: str, label: str) -> ft.Container:
        active = lang == code
        return ft.Container(
            height=30,
            padding=ft.Padding.symmetric(horizontal=9),
            border_radius=15,
            bgcolor=ORANGE_PRIMARY if active else None,
            alignment=ft.Alignment.CENTER,
            ink=True,
            on_click=switch_language(code),
            content=ft.Text(
                label,
                color=TEXT_PRIMARY if active else TEXT_SECONDARY,
                size=11,
                weight=ft.FontWeight.BOLD if active else ft.FontWeight.W_500,
            ),
        )

    render_filters()
    render_workers()

    header = ft.Container(
        padding=ft.Padding.only(left=16, right=16, top=16, bottom=10),
        content=ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=44,
                    height=44,
                    border_radius=12,
                    bgcolor="#F8F8F8",
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    alignment=ft.Alignment.CENTER,
                    ink=True,
                    on_click=lambda _: state.navigate("/role"),
                    content=ft.Image(
                        src="handshake_logo.svg",
                        width=44,
                        height=44,
                        fit=ft.BoxFit.CONTAIN,
                    ),
                ),
                ft.Container(width=10),
                ft.Column(
                    expand=True,
                    spacing=2,
                    controls=[
                        ft.Text(
                            t(lang, "dashboard_title"),
                            color=TEXT_PRIMARY,
                            size=17,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            f"{t(lang, 'live_radar')} • {'Cloud' if state.last_sync_source == 'supabase' else 'Local'}",
                            color=ORANGE_PRIMARY,
                            size=11,
                            weight=ft.FontWeight.BOLD,
                        ),
                    ],
                ),
                ft.Container(
                    height=36,
                    padding=3,
                    border_radius=18,
                    bgcolor=INPUT_BG,
                    border=ft.Border.all(1, INPUT_BORDER),
                    content=ft.Row(
                        spacing=2,
                        controls=[
                            lang_pill("en", "EN"),
                            lang_pill("te", "తెలుగు"),
                            lang_pill("hi", "हिन्दी"),
                        ],
                    ),
                ),
                ft.Container(width=6),
                ft.Container(
                    width=36,
                    height=36,
                    border_radius=18,
                    bgcolor=CARD_DARK,
                    border=ft.Border.all(1, CARD_BORDER),
                    alignment=ft.Alignment.CENTER,
                    ink=True,
                    tooltip="Refresh Live Radar",
                    on_click=lambda _: (
                        state.load_workers(),
                        show_toast(
                            page,
                            f"Synced {len(state.workers)} workers ({state.last_sync_source}).",
                        ),
                        state.navigate("/dashboard"),
                    ),
                    content=ft.Icon(ft.Icons.REFRESH, color=TEXT_PRIMARY, size=18),
                ),
                ft.Container(width=4),
                ft.Container(
                    width=36,
                    height=36,
                    border_radius=18,
                    bgcolor=CARD_DARK,
                    border=ft.Border.all(1, CARD_BORDER),
                    alignment=ft.Alignment.CENTER,
                    ink=True,
                    tooltip="Notifications",
                    on_click=open_notifications,
                    content=ft.Icon(ft.Icons.NOTIFICATIONS, color=TEXT_PRIMARY, size=18),
                ),
            ],
        ),
    )

    search_bar = ft.Container(
        margin=ft.Margin.symmetric(horizontal=16),
        content=ft.TextField(
            value=state.search_query,
            hint_text=t(lang, "search_hint"),
            hint_style=ft.TextStyle(color=TEXT_HINT, size=14),
            text_style=ft.TextStyle(color=TEXT_PRIMARY, size=14),
            bgcolor=INPUT_BG,
            border_color=INPUT_BORDER,
            focused_border_color=ORANGE_PRIMARY,
            border_width=1,
            border_radius=24,
            prefix_icon=ft.Icons.SEARCH,
            content_padding=ft.Padding.symmetric(horizontal=14, vertical=12),
            on_change=on_search_change,
        ),
    )

    return ft.Container(
        expand=True,
        bgcolor=BG_DARK,
        content=ft.Stack(
            expand=True,
            controls=[
                ft.Column(
                    expand=True,
                    spacing=0,
                    controls=[
                        header,
                        search_bar,
                        ft.Container(
                            padding=ft.Padding.only(left=16, right=16, top=14, bottom=12),
                            content=filters_row,
                        ),
                        ft.Container(
                            expand=True,
                            padding=ft.Padding.only(left=16, right=16, bottom=78),
                            content=worker_list_col,
                        ),
                    ],
                ),
                ft.Container(
                    right=18,
                    bottom=18,
                    height=46,
                    padding=ft.Padding.symmetric(horizontal=16),
                    border_radius=23,
                    bgcolor=ORANGE_PRIMARY,
                    ink=True,
                    on_click=lambda _: state.navigate("/worker-form"),
                    content=ft.Row(
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(ft.Icons.ADD, color=TEXT_PRIMARY, size=18),
                            ft.Text(
                                "Join as Worker",
                                color=TEXT_PRIMARY,
                                size=13,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )
