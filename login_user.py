"""
LoginUser module for CheckMyGrade Application.
Manages user authentication with encrypted passwords stored in CSV.
Uses the Caesar cipher (TextSecurity) provided in encdyc.py.
"""

import csv
import os
from encdyc import TextSecurity

# Shared cipher instance with a fixed shift value
_cipher = TextSecurity(4)


class LoginUser:
    """Manages login credentials with encrypted password storage."""

    FIELDNAMES = ["user_id", "password", "role"]

    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.filepath = os.path.join(data_dir, "login.csv")
        self.users = []
        self._current_user = None  # track logged-in user
        self._load()

    # ── persistence ──────────────────────────────────────────────────
    def _load(self):
        if not os.path.exists(self.filepath):
            self.users = []
            self._save()
            return
        with open(self.filepath, newline="") as f:
            self.users = list(csv.DictReader(f))

    def _save(self):
        os.makedirs(self.data_dir, exist_ok=True)
        with open(self.filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writeheader()
            writer.writerows(self.users)

    # ── encryption helpers ───────────────────────────────────────────
    @staticmethod
    def encrypt_password(plain_password):
        """Encrypt a plain-text password using Caesar cipher. Returns encrypted string."""
        return _cipher.encrypt(plain_password)

    @staticmethod
    def decrypt_password(encrypted_password):
        """Decrypt an encrypted password back to plain text using Caesar cipher."""
        return _cipher.decrypt(encrypted_password)

    # ── auth operations ──────────────────────────────────────────────
    def register(self, user_id, plain_password, role="student"):
        """Register a new user with an encrypted password."""
        if not user_id:
            raise ValueError("user_id cannot be empty.")
        if any(u["user_id"] == user_id for u in self.users):
            raise ValueError(f"User '{user_id}' already registered.")
        encrypted = self.encrypt_password(plain_password)
        record = {"user_id": user_id, "password": encrypted, "role": role}
        self.users.append(record)
        self._save()
        return record

    def login(self, user_id, plain_password):
        """Authenticate a user. Returns the user dict on success."""
        for u in self.users:
            if u["user_id"] == user_id:
                stored_plain = self.decrypt_password(u["password"])
                if stored_plain == plain_password:
                    self._current_user = u
                    return dict(u)
                else:
                    raise ValueError("Incorrect password.")
        raise ValueError(f"User '{user_id}' not found.")

    def logout(self):
        """Log out the current user."""
        self._current_user = None

    def get_current_user(self):
        """Return the currently logged-in user, or None."""
        return self._current_user

    def change_password(self, user_id, old_password, new_password):
        """Change password after verifying the old one."""
        for u in self.users:
            if u["user_id"] == user_id:
                stored_plain = self.decrypt_password(u["password"])
                if stored_plain != old_password:
                    raise ValueError("Old password does not match.")
                u["password"] = self.encrypt_password(new_password)
                self._save()
                return True
        raise ValueError(f"User '{user_id}' not found.")

    def delete_user(self, user_id):
        """Delete a login user."""
        before = len(self.users)
        self.users = [u for u in self.users if u["user_id"] != user_id]
        if len(self.users) == before:
            raise ValueError(f"User '{user_id}' not found.")
        self._save()
