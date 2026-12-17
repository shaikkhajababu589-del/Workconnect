"""Theme palette and reusable UI helpers for Work Connect."""

import flet as ft

# Color palette derived from Work Connect Android XML resources
BG_DARK = "#0C0E0D"
CARD_DARK = "#161918"
CARD_SELECTED_LIME = "#142017"
CARD_SELECTED_ORANGE = "#231A12"
CARD_BORDER = "#262B28"
INPUT_BG = "#121514"
INPUT_BORDER = "#2A302D"
INPUT_BORDER_FOCUSED = "#D4FF38"
DIVIDER_COLOR = "#252927"

ORANGE_PRIMARY = "#E86320"
ORANGE_BRIGHT = "#F26522"
ORANGE_BORDER = "#E86320"
ACCENT_LIME = "#D4FF38"
BTN_ICON_TINT = "#0C0E0D"

TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#9DA3A0"
TEXT_HINT = "#6C7370"

STATUS_GREEN = "#22C55E"
STATUS_GRAY = "#6C7370"


def show_toast(page: ft.Page, message: str, is_error: bool = False) -> None:
    """Display a dark-themed SnackBar notification."""
    page.show_dialog(
        ft.SnackBar(
            content=ft.Text(
                message,
                color=TEXT_PRIMARY,
                size=13,
                weight=ft.FontWeight.W_500,
            ),
            bgcolor="#7F1D1D" if is_error else "#1F2924",
            duration=2500,
        )
    )


def circle_icon_button(icon: ft.IconData, tooltip: str, on_click=None) -> ft.Container:
    """Create a 42x42 circular dark button matching bg_circle_button.xml."""
    return ft.Container(
        width=42,
        height=42,
        border_radius=21,
        bgcolor=CARD_DARK,
        border=ft.Border.all(1, CARD_BORDER),
        alignment=ft.Alignment.CENTER,
        ink=True,
        tooltip=tooltip,
        on_click=on_click,
        content=ft.Icon(icon, color=TEXT_PRIMARY, size=20),
    )


def lime_cta_button(label: str, on_click=None, icon: ft.IconData = ft.Icons.AUTO_AWESOME) -> ft.Container:
    """Create the full-width rounded lime primary CTA button."""
    return ft.Container(
        height=54,
        border_radius=27,
        bgcolor=ACCENT_LIME,
        alignment=ft.Alignment.CENTER,
        ink=True,
        on_click=on_click,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
            controls=[
                ft.Icon(icon, color=BTN_ICON_TINT, size=20),
                ft.Text(
                    label,
                    color=BTN_ICON_TINT,
                    size=16,
                    weight=ft.FontWeight.BOLD,
                ),
            ],
        ),
    )


def orange_cta_button(label: str, on_click=None, icon: ft.IconData = ft.Icons.AUTO_AWESOME, height: int = 52) -> ft.Container:
    """Create a full-width rounded orange CTA button."""
    return ft.Container(
        height=height,
        border_radius=height // 2,
        bgcolor=ORANGE_PRIMARY,
        alignment=ft.Alignment.CENTER,
        ink=True,
        on_click=on_click,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
            controls=[
                ft.Icon(icon, color=TEXT_PRIMARY, size=18),
                ft.Text(
                    label,
                    color=TEXT_PRIMARY,
                    size=15,
                    weight=ft.FontWeight.BOLD,
                ),
            ],
        ),
    )


def styled_text_field(
    hint: str,
    *,
    value: str = "",
    password: bool = False,
    can_reveal_password: bool = False,
    keyboard_type: ft.KeyboardType = ft.KeyboardType.TEXT,
    multiline: bool = False,
    min_lines: int = 1,
    max_lines: int = 1,
    max_length: int | None = None,
    suffix: ft.Control | None = None,
    prefix_icon: ft.IconData | None = None,
    on_change=None,
    on_submit=None,
) -> ft.TextField:
    """Create a dark rounded input field matching bg_input_field.xml."""
    return ft.TextField(
        value=value,
        hint_text=hint,
        hint_style=ft.TextStyle(color=TEXT_HINT, size=14),
        text_style=ft.TextStyle(color=TEXT_PRIMARY, size=14),
        bgcolor=INPUT_BG,
        border_color=INPUT_BORDER,
        focused_border_color=ACCENT_LIME,
        border_width=1,
        focused_border_width=1.5,
        border_radius=14,
        cursor_color=ACCENT_LIME,
        password=password,
        can_reveal_password=can_reveal_password,
        keyboard_type=keyboard_type,
        multiline=multiline,
        min_lines=min_lines,
        max_lines=max_lines,
        max_length=max_length,
        prefix_icon=prefix_icon,
        suffix=suffix,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=14),
        on_change=on_change,
        on_submit=on_submit,
    )


def social_auth_button(svg_asset: str, label: str, on_click=None) -> ft.Container:
    """Create a Google/Apple social sign-in pill button."""
    return ft.Container(
        expand=True,
        height=52,
        border_radius=24,
        bgcolor=CARD_DARK,
        border=ft.Border.all(1, CARD_BORDER),
        ink=True,
        on_click=on_click,
        alignment=ft.Alignment.CENTER,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Image(src=svg_asset, width=20, height=20),
                ft.Text(label, color=TEXT_PRIMARY, size=14, weight=ft.FontWeight.W_500),
            ],
        ),
    )


def card_container(content: ft.Control, padding: int = 18, border_color: str = CARD_BORDER, bgcolor: str = CARD_DARK) -> ft.Container:
    """Create a dark rounded card container."""
    return ft.Container(
        bgcolor=bgcolor,
        border=ft.Border.all(1, border_color),
        border_radius=16,
        padding=padding,
        content=content,
    )
