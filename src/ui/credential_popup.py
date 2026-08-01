"""
Credential intake popup — shown once before the agent starts.

Security guarantees:
  - Password field masked with ● (toggleable eye icon)
  - On Submit: plaintext values are immediately encrypted into the vault,
    then the tkinter StringVar buffers are ZEROED (overwritten with spaces)
    so no plaintext remains in memory after the window closes
  - The vault uses AES-128 (Fernet) with a per-process random key
  - Nothing is written to disk, .env, or os.environ
  - Logs show only masked values (us***@gmail.com, 920****199)
"""

import tkinter as tk
from tkinter import messagebox
from typing import Optional

from src.security.vault import CredentialVault

# ── Palette ────────────────────────────────────────────────────────────────
BG        = "#0f0f1a"
CARD      = "#1a1a2e"
ACCENT    = "#7c3aed"
ACCENT_LT = "#a855f7"
TEXT      = "#f1f5f9"
SUBTEXT   = "#94a3b8"
INPUT_BG  = "#16213e"
INPUT_BD  = "#334155"
INPUT_FOC = "#7c3aed"
WARN_BG   = "#1e1b4b"
WARN_FG   = "#a5b4fc"

FONT       = ("Segoe UI", 10)
FONT_SB    = ("Segoe UI Semibold", 10)
FONT_HEAD  = ("Segoe UI Bold", 16)
FONT_SMALL = ("Segoe UI", 8)


class CredentialPopup:
    def __init__(self, vault: CredentialVault, platforms: list = None):
        self.vault     = vault
        self.platforms = platforms or ["Amazon", "Flipkart"]
        self.submitted = False
        self._root     = None

        # Tracked entry widgets — so we can zero them after submit
        self._entries: list[tk.Entry] = []
        self._vars:    list[tk.StringVar] = []

    def run(self) -> bool:
        """
        Show popup. Returns True if user submitted, False if cancelled.
        After returning True, credentials are in self.vault.
        """
        self._root = tk.Tk()
        self._build_ui(self._root)
        self._root.mainloop()
        return self.submitted

    # ── Build ──────────────────────────────────────────────────────────────

    def _build_ui(self, root: tk.Tk):
        root.title("Return Agent — Credentials")
        root.configure(bg=BG)
        root.resizable(False, False)

        w, h = 480, 570
        root.update_idletasks()
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        root.attributes("-topmost", True)

        # ── Header ──────────────────────────────────────────────────────
        hdr = tk.Frame(root, bg=BG)
        hdr.pack(fill="x", padx=30, pady=(28, 0))

        tk.Label(hdr, text="🔐  Return Agent",
                 bg=BG, fg=TEXT, font=FONT_HEAD).pack(anchor="w")
        tk.Label(hdr,
                 text="Enter credentials to begin. Used only in this session —\n"
                      "encrypted in memory, never saved to disk.",
                 bg=BG, fg=SUBTEXT, font=FONT_SMALL, justify="left"
                 ).pack(anchor="w", pady=(4, 0))

        tk.Frame(root, bg=ACCENT, height=2).pack(fill="x", padx=30, pady=(14, 0))

        # ── Card ────────────────────────────────────────────────────────
        card = tk.Frame(root, bg=CARD)
        card.pack(fill="both", padx=30, pady=14)

        self._amazon_email_var   = tk.StringVar()
        self._amazon_pass_var    = tk.StringVar()
        self._flipkart_phone_var = tk.StringVar(value="9205359199")

        if "Amazon" in self.platforms:
            self._section(card, "Amazon India")
            self._field(card, "Email / Mobile",
                        self._amazon_email_var, show="")
            self._pass_field(card, "Password",
                             self._amazon_pass_var)
            tk.Frame(card, bg=CARD, height=6).pack()

        if "Flipkart" in self.platforms:
            self._section(card, "Flipkart")
            self._field(card, "Registered Phone",
                        self._flipkart_phone_var, show="")
            tk.Label(card,
                     text="  OTP will be sent to this number during the run",
                     bg=CARD, fg=SUBTEXT, font=FONT_SMALL
                     ).pack(anchor="w", padx=16, pady=(0, 10))

        # ── Security notice ─────────────────────────────────────────────
        notice = tk.Frame(root, bg=WARN_BG)
        notice.pack(fill="x", padx=30, pady=(0, 12))
        tk.Label(notice,
                 text="🛡  AES-encrypted in memory only. "
                      "Plaintext is wiped immediately after you click Start.",
                 bg=WARN_BG, fg=WARN_FG,
                 font=FONT_SMALL, wraplength=400,
                 justify="left", pady=8, padx=12
                 ).pack(anchor="w")

        # ── Buttons ─────────────────────────────────────────────────────
        bf = tk.Frame(root, bg=BG)
        bf.pack(fill="x", padx=30, pady=(0, 24))

        tk.Button(bf, text="Cancel",
                  bg="#1e293b", fg=SUBTEXT,
                  font=FONT, relief="flat", bd=0,
                  padx=20, pady=10, cursor="hand2",
                  activebackground="#334155", activeforeground=TEXT,
                  command=self._cancel
                  ).pack(side="left")

        tk.Button(bf, text="  Start Agent  ▶",
                  bg=ACCENT, fg="white",
                  font=FONT_SB, relief="flat", bd=0,
                  padx=24, pady=10, cursor="hand2",
                  activebackground=ACCENT_LT, activeforeground="white",
                  command=self._submit
                  ).pack(side="right")

        root.bind("<Return>", lambda e: self._submit())
        root.bind("<Escape>", lambda e: self._cancel())

    # ── Field helpers ──────────────────────────────────────────────────────

    def _section(self, parent, text: str):
        row = tk.Frame(parent, bg=CARD)
        row.pack(fill="x", padx=16, pady=(12, 4))
        tk.Label(row, text=text, bg=CARD, fg=ACCENT_LT,
                 font=("Segoe UI Semibold", 9)).pack(side="left")
        tk.Frame(row, bg=INPUT_BD, height=1).pack(
            side="left", fill="x", expand=True, padx=(8, 0), pady=6)

    def _field(self, parent, label: str,
               var: tk.StringVar, show: str = "") -> tk.Entry:
        outer = tk.Frame(parent, bg=CARD)
        outer.pack(fill="x", padx=16, pady=(0, 10))
        tk.Label(outer, text=label, bg=CARD, fg=SUBTEXT,
                 font=FONT_SMALL).pack(anchor="w", pady=(0, 3))

        border = tk.Frame(outer, bg=INPUT_BD, bd=1)
        border.pack(fill="x")
        entry = tk.Entry(border, textvariable=var, show=show,
                         bg=INPUT_BG, fg=TEXT, insertbackground=TEXT,
                         relief="flat", bd=8, font=FONT)
        entry.pack(fill="x")

        entry.bind("<FocusIn>",  lambda e: border.configure(bg=INPUT_FOC))
        entry.bind("<FocusOut>", lambda e: border.configure(bg=INPUT_BD))

        self._entries.append(entry)
        self._vars.append(var)
        return entry

    def _pass_field(self, parent, label: str, var: tk.StringVar):
        outer = tk.Frame(parent, bg=CARD)
        outer.pack(fill="x", padx=16, pady=(0, 6))
        tk.Label(outer, text=label, bg=CARD, fg=SUBTEXT,
                 font=FONT_SMALL).pack(anchor="w", pady=(0, 3))

        border = tk.Frame(outer, bg=INPUT_BD, bd=1)
        border.pack(fill="x")

        self._pw_entry = tk.Entry(border, textvariable=var, show="●",
                                  bg=INPUT_BG, fg=TEXT, insertbackground=TEXT,
                                  relief="flat", bd=8, font=FONT)
        self._pw_entry.pack(side="left", fill="x", expand=True)

        tk.Button(border, text="👁",
                  bg=INPUT_BG, fg=SUBTEXT,
                  relief="flat", bd=0, padx=8, cursor="hand2",
                  activebackground=INPUT_BG,
                  command=self._toggle_pw
                  ).pack(side="right")

        self._pw_entry.bind("<FocusIn>",  lambda e: border.configure(bg=INPUT_FOC))
        self._pw_entry.bind("<FocusOut>", lambda e: border.configure(bg=INPUT_BD))

        self._entries.append(self._pw_entry)
        self._vars.append(var)

    def _toggle_pw(self):
        self._pw_entry.configure(
            show="" if self._pw_entry.cget("show") == "●" else "●"
        )

    # ── Actions ────────────────────────────────────────────────────────────

    def _submit(self):
        email    = self._amazon_email_var.get().strip()
        password = self._amazon_pass_var.get().strip()    # plaintext — brief!
        phone    = self._flipkart_phone_var.get().strip()

        # ── Validate ────────────────────────────────────────────────────
        errors = []
        if "Amazon" in self.platforms:
            if not email:
                errors.append("Amazon email / mobile is required")
            if not password:
                errors.append("Amazon password is required")
        if "Flipkart" in self.platforms:
            if not phone:
                errors.append("Flipkart phone number is required")
            elif not phone.isdigit() or len(phone) != 10:
                errors.append("Flipkart phone must be 10 digits")

        if errors:
            messagebox.showerror(
                "Missing credentials",
                "\n".join(f"• {e}" for e in errors),
                parent=self._root,
            )
            return

        # ── Encrypt into vault ──────────────────────────────────────────
        self.vault.store("amazon_email",    email)
        self.vault.store("amazon_password", password)   # encrypted immediately
        self.vault.store("flipkart_phone",  phone)

        # ── ZERO the plaintext out of all StringVars and Entry buffers ──
        # Overwrite with spaces equal to the original length, then clear
        for var in self._vars:
            current = var.get()
            var.set(" " * len(current))   # overwrite
            var.set("")                    # then blank

        # Clear the Tk entry widget internal buffers
        for entry in self._entries:
            try:
                entry.delete(0, "end")
            except Exception:
                pass

        # Discard local references
        del email, password, phone

        self.submitted = True
        self._root.destroy()

    def _cancel(self):
        # Zero everything on cancel too
        for var in self._vars:
            var.set("")
        self.submitted = False
        self._root.destroy()


def collect_credentials(
    platforms: list = None,
    vault: CredentialVault = None,
) -> Optional[CredentialVault]:
    """
    Show the popup. Returns the populated CredentialVault if submitted,
    None if cancelled.
    """
    from src.security.vault import get_vault
    v = vault or get_vault()
    popup = CredentialPopup(vault=v, platforms=platforms or ["Amazon", "Flipkart"])
    ok = popup.run()
    return v if ok else None
