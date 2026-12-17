"""Application state and local JSON persistence for Work Connect."""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from i18n import DEFAULT_WORKERS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
WORKERS_FILE = DATA_DIR / "workers.json"


@dataclass
class AppState:
    lang: str = "en"
    current_user_email: str = ""
    current_user_name: str = ""
    selected_role: str = "worker"  # "worker" or "dashboard"
    status_filter: str = "all"  # "all", "available", "unavailable"
    search_query: str = ""
    selected_worker_id: str | None = None
    workers: list[dict] = field(default_factory=list)
    notifications: list[str] = field(
        default_factory=lambda: [
            "Ramesh Kumar is now Available in Brodipet, Guntur.",
            "Venkatesh Rao received a 4.9★ rating on AC Service.",
            "Welcome to Work Connect Live Radar!",
        ]
    )
    navigate: Callable[[str], None] | None = None

    def sign_in(self, email: str, password: str) -> tuple[bool, str]:
        """Sign in locally for the session."""
        del password
        self.current_user_email = email or "demo@workconnect.in"
        self.current_user_name = self.current_user_email.split("@")[0].title()
        return True, f"Welcome back, {self.current_user_name}!"

    def sign_up(self, full_name: str, email: str, password: str) -> tuple[bool, str]:
        """Create a local user session."""
        del password
        self.current_user_name = full_name
        self.current_user_email = email
        return True, f"Account created for {full_name}!"

    def reset_password(self, email: str) -> tuple[bool, str]:
        """Simulate sending a 5-digit verification code."""
        return True, f"5-digit verification code sent to {email}!"

    def load_workers(self) -> None:
        """Load workers from disk or initialize with default seed data."""
        if WORKERS_FILE.exists():
            try:
                loaded = json.loads(WORKERS_FILE.read_text(encoding="utf-8"))
                if isinstance(loaded, list) and loaded:
                    self.workers = loaded
                    return
            except (json.JSONDecodeError, OSError):
                pass
        self.workers = copy.deepcopy(DEFAULT_WORKERS)
        self.save_workers()

    def save_workers(self) -> None:
        """Persist worker profiles to local JSON storage."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        WORKERS_FILE.write_text(
            json.dumps(self.workers, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def add_worker(
        self,
        *,
        name: str,
        phone: str,
        alt_phone: str,
        category: str,
        skills: list[str],
        experience: int,
        hourly_rate: int,
        locality: str,
        radius_km: int,
        available: bool,
        bio: str,
        id_uploaded: bool,
        avatar_path: str = "",
        id_proof_path: str = "",
    ) -> dict:
        """Create and persist a new worker profile at the top of the radar list."""
        clean_name = name.strip()
        clean_loc = locality.strip()
        worker = {
            "id": f"w{len(self.workers) + 1}",
            "name": clean_name,
            "trade": f"{category} • {experience} yrs exp",
            "location": clean_loc,
            "category": category,
            "experience": experience,
            "hourly_rate": hourly_rate,
            "rating": 5.0,
            "jobs_completed": 1,
            "available": available,
            "phone": phone.strip(),
            "alt_phone": alt_phone.strip(),
            "radius_km": radius_km,
            "skills": skills or [category],
            "verified": id_uploaded,
            "avatar_path": avatar_path,
            "id_proof_path": id_proof_path,
            "bio": bio.strip()
            or f"Certified {category.lower()} with {experience} years of experience in {clean_loc}.",
        }
        self.workers.insert(0, worker)
        self.save_workers()
        self.notifications.insert(
            0, f"New worker registered: {clean_name} ({category}) in {clean_loc}."
        )
        return worker

    def get_worker(self, worker_id: str | None) -> dict | None:
        """Find worker by ID."""
        if not worker_id:
            return None
        for worker in self.workers:
            if worker.get("id") == worker_id:
                return worker
        return None
