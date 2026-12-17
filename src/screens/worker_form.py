"""Worker Profile Registration screen matching activity_worker_form.xml."""

from __future__ import annotations

import flet as ft

from i18n import t
from state import AppState
from theme import (
    BG_DARK,
    CARD_BORDER,
    CARD_DARK,
    CARD_SELECTED_ORANGE,
    INPUT_BG,
    ORANGE_PRIMARY,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    card_container,
    circle_icon_button,
    orange_cta_button,
    show_toast,
    styled_text_field,
)

CATEGORIES = ["Electrician", "Plumber", "AC Repair", "Carpenter", "Painter", "Cleaner"]
SUB_SKILLS_MAP = {
    "Electrician": ["House Wiring", "Inverter Setup", "MCB Fix", "Fan & Light"],
    "Plumber": ["Pipe Leakage", "Motor Install", "Tap Repair", "Tank Cleaning"],
    "AC Repair": ["Split AC Service", "Gas Refill", "PCB Repair", "Installation"],
    "Carpenter": ["Door Repair", "Modular Setup", "Lock Fitting", "Polishing"],
    "Painter": ["Interior Wall", "Waterproofing", "Texture Paint", "Exterior"],
    "Cleaner": ["Deep Cleaning", "Sofa Wash", "Kitchen Sanitize", "Bathroom"],
}


def build_worker_form_screen(
    page: ft.Page,
    state: AppState,
    file_picker: ft.FilePicker,
) -> ft.Control:
    """Build the 4-card Worker Registration Form with sticky bottom CTA."""
    lang = state.lang
    form_state = {
        "category": "Electrician",
        "skills": {"House Wiring"},
        "radius_km": 10,
        "available": True,
        "id_uploaded": False,
        "id_filename": "",
        "avatar_path": "",
    }

    name_field = styled_text_field("Alex Smith", value=state.current_user_name)
    phone_field = styled_text_field("+91 98765 43210", keyboard_type=ft.KeyboardType.PHONE)
    alt_phone_field = styled_text_field("Backup contact number", keyboard_type=ft.KeyboardType.PHONE)
    exp_field = styled_text_field("e.g. 5", keyboard_type=ft.KeyboardType.NUMBER)
    rate_field = styled_text_field("e.g. 350", keyboard_type=ft.KeyboardType.NUMBER)
    locality_field = styled_text_field(
        "Brodipet, Guntur, AP",
        keyboard_type=ft.KeyboardType.STREET_ADDRESS,
    )
    bio_field = styled_text_field(
        "Certified residential electrician with own tools...",
        multiline=True,
        min_lines=3,
        max_lines=4,
        max_length=150,
    )

    avatar_hint = ft.Text("+ Add Photo (Recommended)", color=TEXT_SECONDARY, size=12)
    avatar_preview = ft.Icon(ft.Icons.PERSON, color=ORANGE_PRIMARY, size=38)
    upload_status = ft.Text(
        "Upload Aadhaar / Driving License",
        color=ORANGE_PRIMARY,
        size=12,
        weight=ft.FontWeight.W_500,
    )
    radius_label = ft.Text(
        "Max Service Radius: 10 km",
        color=TEXT_PRIMARY,
        size=13,
        weight=ft.FontWeight.W_500,
    )

    category_row = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=8)
    skills_row = ft.Row(wrap=True, spacing=6, run_spacing=6)

    def refresh_chips():
        category_row.controls.clear()
        for cat in CATEGORIES:
            selected = form_state["category"] == cat
            category_row.controls.append(
                ft.Container(
                    height=36,
                    padding=ft.Padding.symmetric(horizontal=14),
                    border_radius=18,
                    bgcolor=CARD_SELECTED_ORANGE if selected else CARD_DARK,
                    border=ft.Border.all(
                        1.5 if selected else 1, ORANGE_PRIMARY if selected else CARD_BORDER
                    ),
                    alignment=ft.Alignment.CENTER,
                    ink=True,
                    on_click=lambda _, c=cat: select_category(c),
                    content=ft.Text(
                        cat,
                        color=ORANGE_PRIMARY if selected else TEXT_PRIMARY,
                        size=13,
                        weight=ft.FontWeight.BOLD if selected else ft.FontWeight.W_500,
                    ),
                )
            )

        skills_row.controls.clear()
        for skill in SUB_SKILLS_MAP.get(form_state["category"], []):
            selected = skill in form_state["skills"]
            skills_row.controls.append(
                ft.Container(
                    height=32,
                    padding=ft.Padding.symmetric(horizontal=12),
                    border_radius=16,
                    bgcolor=CARD_SELECTED_ORANGE if selected else CARD_DARK,
                    border=ft.Border.all(
                        1.5 if selected else 1, ORANGE_PRIMARY if selected else CARD_BORDER
                    ),
                    alignment=ft.Alignment.CENTER,
                    ink=True,
                    on_click=lambda _, s=skill: toggle_skill(s),
                    content=ft.Text(
                        f"✓ {skill}" if selected else skill,
                        color=ORANGE_PRIMARY if selected else TEXT_SECONDARY,
                        size=12,
                        weight=ft.FontWeight.W_500,
                    ),
                )
            )

    def select_category(cat: str):
        form_state["category"] = cat
        default_skills = SUB_SKILLS_MAP.get(cat, [])
        form_state["skills"] = {default_skills[0]} if default_skills else set()
        refresh_chips()
        page.update()

    def toggle_skill(skill: str):
        if skill in form_state["skills"]:
            form_state["skills"].remove(skill)
        else:
            form_state["skills"].add(skill)
        refresh_chips()
        page.update()

    refresh_chips()

    async def pick_avatar(_):
        files = await file_picker.pick_files(
            dialog_title="Select Profile Photo",
            allowed_extensions=["png", "jpg", "jpeg", "webp"],
        )
        if files:
            chosen = files[0]
            form_state["avatar_path"] = chosen.path or chosen.name
            avatar_hint.value = f"Photo selected: {chosen.name}"
            avatar_hint.color = ORANGE_PRIMARY
            avatar_preview.name = ft.Icons.CHECK_CIRCLE
            page.update()

    async def pick_id_proof(_):
        files = await file_picker.pick_files(
            dialog_title="Select Aadhaar / Driving License",
            allowed_extensions=["png", "jpg", "jpeg", "pdf"],
        )
        if files:
            chosen = files[0]
            form_state["id_uploaded"] = True
            form_state["id_filename"] = chosen.name
            form_state["id_proof_path"] = chosen.path or ""
            upload_status.value = f"✓ Uploaded: {chosen.name}"
            page.update()

    def fill_gps(_):
        locality_field.value = "Brodipet, Guntur, AP"
        show_toast(page, "GPS location set to Brodipet, Guntur, AP")
        page.update()

    def on_radius_change(e):
        val = max(1, int(round(e.control.value or 10)))
        form_state["radius_km"] = val
        radius_label.value = f"Max Service Radius: {val} km"
        page.update()

    def on_available_change(e):
        form_state["available"] = bool(e.control.value)

    def submit_worker(_):
        name = (name_field.value or "").strip()
        phone = (phone_field.value or "").strip()
        locality = (locality_field.value or "").strip()
        try:
            exp = int((exp_field.value or "").strip())
            rate = int(float((rate_field.value or "").strip()))
        except ValueError:
            show_toast(page, "Please enter valid numeric Experience and Hourly Rate.", is_error=True)
            return

        if not name or len(phone) < 7 or not locality:
            show_toast(page, "Please fill Name, Mobile Number, and Locality.", is_error=True)
            return

        worker = state.add_worker(
            name=name,
            phone=phone,
            alt_phone=alt_phone_field.value or "",
            category=form_state["category"],
            skills=sorted(form_state["skills"]),
            experience=max(0, exp),
            hourly_rate=max(50, rate),
            locality=locality,
            radius_km=form_state["radius_km"],
            available=form_state["available"],
            bio=bio_field.value or "",
            id_uploaded=form_state["id_uploaded"],
            avatar_path=form_state["avatar_path"],
            id_proof_path=form_state.get("id_proof_path", ""),
        )
        show_toast(page, f"Welcome {worker['name']}! Profile added to Live Radar.")
        state.navigate("/dashboard")

    def section_title(text: str) -> ft.Text:
        return ft.Text(text, color=ORANGE_PRIMARY, size=15, weight=ft.FontWeight.BOLD)

    def field_caption(text: str) -> ft.Text:
        return ft.Text(text, color=TEXT_PRIMARY, size=13, weight=ft.FontWeight.W_500)

    card_1 = card_container(
        ft.Column(
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                section_title("1. Profile & Identity"),
                ft.Container(height=16),
                ft.Container(
                    alignment=ft.Alignment.CENTER,
                    content=ft.Container(
                        width=84,
                        height=84,
                        border_radius=42,
                        bgcolor=INPUT_BG,
                        border=ft.Border.all(2, ORANGE_PRIMARY),
                        ink=True,
                        on_click=pick_avatar,
                        content=ft.Stack(
                            controls=[
                                ft.Container(alignment=ft.Alignment.CENTER, content=avatar_preview),
                                ft.Container(
                                    right=2,
                                    bottom=2,
                                    width=24,
                                    height=24,
                                    border_radius=12,
                                    bgcolor=CARD_DARK,
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Icon(
                                        ft.Icons.CAMERA_ALT, color=ORANGE_PRIMARY, size=14
                                    ),
                                ),
                            ]
                        ),
                    ),
                ),
                ft.Container(height=6),
                ft.Container(alignment=ft.Alignment.CENTER, content=avatar_hint),
                ft.Container(height=16),
                field_caption("Full Name*"),
                ft.Container(height=6),
                name_field,
                ft.Container(height=14),
                field_caption("Mobile Number (+91)*"),
                ft.Container(height=6),
                phone_field,
                ft.Container(height=14),
                field_caption("Alternate / WhatsApp Number (Optional)"),
                ft.Container(height=6),
                alt_phone_field,
            ],
        )
    )

    card_2 = card_container(
        ft.Column(
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                section_title("2. Trade & Expertise"),
                ft.Container(height=14),
                field_caption("Primary Trade / Category*"),
                ft.Container(height=8),
                category_row,
                ft.Container(height=16),
                field_caption("Specific Services / Sub-Skills"),
                ft.Container(height=8),
                skills_row,
                ft.Container(height=16),
                ft.Row(
                    spacing=12,
                    controls=[
                        ft.Column(
                            expand=True,
                            spacing=6,
                            controls=[field_caption("Experience (Yrs)*"), exp_field],
                        ),
                        ft.Column(
                            expand=True,
                            spacing=6,
                            controls=[field_caption("Hourly Rate (₹)*"), rate_field],
                        ),
                    ],
                ),
            ],
        )
    )

    card_3 = card_container(
        ft.Column(
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                section_title("3. Service Area & Availability"),
                ft.Container(height=14),
                field_caption("Area / Locality & City*"),
                ft.Container(height=6),
                ft.Row(
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Container(expand=True, content=locality_field),
                        ft.Container(
                            width=48,
                            height=48,
                            border_radius=14,
                            bgcolor=INPUT_BG,
                            border=ft.Border.all(1, CARD_BORDER),
                            alignment=ft.Alignment.CENTER,
                            tooltip="Use Current GPS Location",
                            ink=True,
                            on_click=fill_gps,
                            content=ft.Icon(ft.Icons.MY_LOCATION, color=ORANGE_PRIMARY, size=20),
                        ),
                    ],
                ),
                ft.Container(height=16),
                radius_label,
                ft.Slider(
                    min=1,
                    max=25,
                    divisions=24,
                    value=10,
                    active_color=ORANGE_PRIMARY,
                    thumb_color=ORANGE_PRIMARY,
                    on_change=on_radius_change,
                ),
                ft.Container(height=8),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Column(
                            expand=True,
                            spacing=2,
                            controls=[
                                ft.Text(
                                    "Available for work right now",
                                    color=TEXT_PRIMARY,
                                    size=13,
                                    weight=ft.FontWeight.W_500,
                                ),
                                ft.Text(
                                    "Show your profile on the live radar",
                                    color=TEXT_SECONDARY,
                                    size=11,
                                ),
                            ],
                        ),
                        ft.Switch(
                            value=True,
                            active_color=ORANGE_PRIMARY,
                            on_change=on_available_change,
                        ),
                    ],
                ),
            ],
        )
    )

    card_4 = card_container(
        ft.Column(
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                section_title("4. Verification & Bio"),
                ft.Container(height=14),
                field_caption("Short Bio / Experience Pitch"),
                ft.Container(height=6),
                bio_field,
                ft.Container(height=16),
                field_caption("ID Proof Upload (Unlocks Verified Badge)"),
                ft.Container(height=6),
                ft.Container(
                    height=82,
                    border_radius=14,
                    bgcolor=INPUT_BG,
                    border=ft.Border.all(1.5, ORANGE_PRIMARY),
                    alignment=ft.Alignment.CENTER,
                    ink=True,
                    on_click=pick_id_proof,
                    content=ft.Column(
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=4,
                        controls=[
                            ft.Icon(ft.Icons.UPLOAD_FILE, color=ORANGE_PRIMARY, size=24),
                            upload_status,
                        ],
                    ),
                ),
            ],
        )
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
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                        controls=[
                            circle_icon_button(
                                ft.Icons.ARROW_BACK,
                                "Back",
                                on_click=lambda _: state.navigate("/role"),
                            ),
                            ft.Column(
                                expand=True,
                                spacing=2,
                                controls=[
                                    ft.Text(
                                        t(lang, "worker_form_header"),
                                        color=TEXT_PRIMARY,
                                        size=20,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        t(lang, "worker_form_subtext"),
                                        color=TEXT_SECONDARY,
                                        size=12,
                                    ),
                                ],
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    expand=True,
                    padding=ft.Padding.symmetric(horizontal=20),
                    content=ft.Column(
                        scroll=ft.ScrollMode.AUTO,
                        spacing=16,
                        controls=[card_1, card_2, card_3, card_4, ft.Container(height=8)],
                    ),
                ),
                ft.Container(
                    bgcolor=BG_DARK,
                    border=ft.Border.only(top=ft.BorderSide(1, CARD_BORDER)),
                    padding=ft.Padding.symmetric(horizontal=20, vertical=10),
                    content=orange_cta_button(
                        t(lang, "register_worker_cta"),
                        on_click=submit_worker,
                        height=52,
                    ),
                ),
            ],
        ),
    )
