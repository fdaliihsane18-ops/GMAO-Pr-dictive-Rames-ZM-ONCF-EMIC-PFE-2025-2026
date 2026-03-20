"""
GMAO Prédictive — Rames ZM · ONCF (EMIC)
Application de bureau Python — tkinter + matplotlib
PFE 2025-2026 · FDALI Ihsane & ELKETTANI Rahma · FST-BM

INSTALLATION & UTILISATION :
  1. Avoir Python 3.8+ installé (https://python.org)
  2. Installer les dépendances : pip install matplotlib pillow
  3. Lancer : python gmao_oncf.py
  4. Entrer identifiant + mot de passe ONCF2026
"""

import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
import math, json, datetime, io, base64
from functools import partial

# ── matplotlib ──────────────────────────────────────────────────────────────
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

# ── PIL (optionnel pour le logo) ─────────────────────────────────────────────
try:
    from PIL import Image, ImageTk
    PIL_OK = True
except ImportError:
    PIL_OK = False

# ═══════════════════════════════════════════════════════════════════════════════
#  COULEURS & STYLES
# ═══════════════════════════════════════════════════════════════════════════════
C = {
    "bg":       "#F4F6FA",
    "bg2":      "#FFFFFF",
    "sidebar":  "#FFFFFF",
    "border":   "#E5E7EB",
    "accent":   "#F97316",
    "accent2":  "#EA580C",
    "red":      "#DC2626",
    "orange":   "#F97316",
    "green":    "#16A34A",
    "yellow":   "#D97706",
    "text":     "#111827",
    "text2":    "#6B7280",
    "text3":    "#9CA3AF",
    "nav_act":  "#FFF7ED",
    "nav_bord": "#FDBA74",
}

FONT_BODY  = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 9)
FONT_MONO  = ("Courier New", 9)
FONT_H1    = ("Segoe UI", 16, "bold")
FONT_H2    = ("Segoe UI", 13, "bold")
FONT_H3    = ("Segoe UI", 11, "bold")
FONT_KPI   = ("Segoe UI", 26, "bold")

# ═══════════════════════════════════════════════════════════════════════════════
#  DONNÉES
# ═══════════════════════════════════════════════════════════════════════════════
USERS = {
    "FDALI IHSANE":    {"initials": "FI", "role": "INGÉNIEURE MAINTENANCE"},
    "RAHMA ELKETTANI": {"initials": "RE", "role": "INGÉNIEURE MAINTENANCE"},
    "AZIZ HABBAN":     {"initials": "AH", "role": "ENCADRANT INDUSTRIEL"},
    "IHSSANE KHALID":  {"initials": "IK", "role": "ENCADRANT INDUSTRIEL"},
}
MASTER_PASSWORD = "ONCF2026"

RAMES = [
    {"id":"ZM02","pannes":55, "mtbf":34.0,"lastPanne":"2026-01-16","retard":64.2, "score":35.3, "prio":"P2","composant":"Thyristors / Transducteur",    "action":"Vérification modules thyristors",                     "urgence":"surveillance"},
    {"id":"ZM03","pannes":76, "mtbf":23.4,"lastPanne":"2025-11-11","retard":26.5, "score":20.1, "prio":"P1","composant":"Relais Q30 prototype",            "action":"Test relais Q30 + vérification alimentation",         "urgence":"planifié"},
    {"id":"ZM04","pannes":93, "mtbf":19.9,"lastPanne":"2026-01-10","retard":47.9, "score":44.6, "prio":"P1","composant":"Microcontact boîtier levier",     "action":"Remplacement microcontact + test",                    "urgence":"<1 mois"},
    {"id":"ZM05","pannes":83, "mtbf":22.3,"lastPanne":"2026-01-17","retard":19.8, "score":16.4, "prio":"P1","composant":"Chaîne traction",                 "action":"Diagnostic complet chaîne traction",                  "urgence":"<1 mois"},
    {"id":"ZM06","pannes":96, "mtbf":16.0,"lastPanne":"2026-01-31","retard":135.5,"score":96.0, "prio":"P1","composant":"Hacheur",                         "action":"Inspection hacheur + remplacement module",            "urgence":"immédiat"},
    {"id":"ZM08","pannes":100,"mtbf":18.1,"lastPanne":"2026-01-13","retard":104.7,"score":100.0,"prio":"P1","composant":"Hacheur / Compresseur",            "action":"Révision complète chaîne traction",                   "urgence":"<1 mois"},
    {"id":"ZM11","pannes":100,"mtbf":18.5,"lastPanne":"2026-01-08","retard":66.4, "score":66.4, "prio":"P1","composant":"CVS SEIRA / Hacheur",              "action":"Test isolation + vérif. masse câble MT1",             "urgence":"<1 mois"},
    {"id":"ZM13","pannes":100,"mtbf":16.6,"lastPanne":"2025-08-02","retard":45.3, "score":45.3, "prio":"P1","composant":"Relais thermique / GPTA",          "action":"Inspection préventive complète",                      "urgence":"planifié"},
    {"id":"ZM14","pannes":45, "mtbf":13.1,"lastPanne":"2026-01-09","retard":31.0, "score":14.0, "prio":"P1","composant":"Appareillage BMT",                 "action":"Remplacement appareillage préventif",                 "urgence":"immédiat"},
    {"id":"ZM15","pannes":97, "mtbf":18.7,"lastPanne":"2025-12-04","retard":19.8, "score":19.2, "prio":"P1","composant":"Pneumatique / Frein",              "action":"Vérification circuit frein + détendeur CG",           "urgence":"planifié"},
    {"id":"ZM16","pannes":90, "mtbf":16.4,"lastPanne":"2025-02-16","retard":21.7, "score":19.5, "prio":"P1","composant":"Ventilation hacheur",              "action":"Révision système ventilation hacheur HA01",           "urgence":"planifié"},
]

YEARLY  = [("2021",140),("2022",83),("2023",166),("2024",280),("2025",252),("2026",14)]
MONTHLY = [96,79,70,84,84,64,71,90,77,85,82,53]
MOIS    = ["Jan","Fév","Mar","Avr","Mai","Jun","Jul","Aoû","Sep","Oct","Nov","Déc"]

PARETO = [
    ("Hacheur",         100, 20.8, 20.8),
    ("Chaîne traction",  88, 18.3, 39.1),
    ("Disjonction",      46,  9.6, 48.7),
    ("Appareillage BMT", 29,  6.0, 54.7),
    ("Appareillage HT",  29,  6.0, 60.7),
    ("Compresseur",      24,  5.0, 65.7),
    ("CVS SEIRA",        20,  4.2, 69.9),
    ("Défaut traction",  15,  3.1, 73.0),
    ("Hors PM",          13,  2.7, 75.7),
    ("Impuissance",      10,  2.1, 77.8),
]

INCIDENTS = [
    {"date":"2026-01-31","rame":"ZM06","type":"Traction",  "composant":"Hacheur",            "lieu":"Bouskoura",    "retard":48,"gravite":"critique","desc":"Disjonction et isolement hacheur. Remplacement module thyristor principal."},
    {"date":"2026-01-16","rame":"ZM02","type":"Traction",  "composant":"Thyristors",          "lieu":"Casa Port",   "retard":14,"gravite":"mineur", "desc":"Défaut de traction — remplacement transducteur de courant."},
    {"date":"2026-01-13","rame":"ZM08","type":"Traction",  "composant":"Compresseur",         "lieu":"El Jadida",   "retard":48,"gravite":"critique","desc":"Avarie relais thermique KMCP GPTA — ZM08 partie avec retard."},
    {"date":"2026-01-10","rame":"ZM04","type":"Traction",  "composant":"Microcontact",        "lieu":"Tnine Chtouka","retard":19,"gravite":"majeur", "desc":"Disjonction 2 hacheurs — avarie microcontact boîtier levier ZMC."},
    {"date":"2026-01-09","rame":"ZM14","type":"Traction",  "composant":"Appareillage BMT",    "lieu":"Casa Port",   "retard":35,"gravite":"critique","desc":"Pannes fréquentes appareillage — intervention préventive en cours."},
    {"date":"2026-01-08","rame":"ZM11","type":"Traction",  "composant":"CVS SEIRA",           "lieu":"Roches Noires","retard":22,"gravite":"majeur", "desc":"Masse câble MT1 suite infiltration eau. Test isolation effectué."},
    {"date":"2026-01-07","rame":"ZM02","type":"Traction",  "composant":"Appareillage BMT",    "lieu":"Bouskoura",   "retard":10,"gravite":"mineur", "desc":"Défaut traction — remplacement capteur patinage."},
    {"date":"2025-12-04","rame":"ZM15","type":"Matériel",  "composant":"Pneumatique / Frein", "lieu":"Casa Port",   "retard":24,"gravite":"majeur", "desc":"Blocage bogie — instabilité CG, remplacement détendeur CG ZMC."},
    {"date":"2025-11-11","rame":"ZM03","type":"Traction",  "composant":"Relais Q30",          "lieu":"Bouskoura",   "retard":11,"gravite":"mineur", "desc":"Avarie relais Q30 prototype — isolement hacheur n°2."},
    {"date":"2025-08-02","rame":"ZM13","type":"Traction",  "composant":"Relais thermique",    "lieu":"El Jadida",   "retard":30,"gravite":"critique","desc":"Avarie relais thermique KMCP. Révision préventive programmée."},
    {"date":"2025-02-16","rame":"ZM16","type":"Traction",  "composant":"Ventilation hacheur", "lieu":"Nouasser",    "retard":18,"gravite":"majeur", "desc":"Relais temporisé ventilation HA01 défaillant. Remplacement effectué."},
    {"date":"2025-01-02","rame":"ZM15","type":"Traction",  "composant":"Pneumatique / Frein", "lieu":"Bouskoura",   "retard":34,"gravite":"critique","desc":"Instabilité CG — fonctionnement anormal circuit frein."},
    {"date":"2025-01-01","rame":"ZM03","type":"Matériel",  "composant":"Portes d'accès",      "lieu":"Casa Port",   "retard":9, "gravite":"mineur", "desc":"Défaut autorisation ouverture portes. RAS après vérification."},
]

# ═══════════════════════════════════════════════════════════════════════════════
#  LOGO BASE64 (ONCF)
# ═══════════════════════════════════════════════════════════════════════════════
LOGO_B64 = """/9j/4AAQSkZJRgABAQAAAQABAAD/4gHYSUNDX1BST0ZJTEUAAQEAAAHIAAAAAAQwAABtbnRyUkdCIFhZWiAH4AABAAEAAAAAAABhY3NwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAA9tYAAQAAAADTLQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAlkZXNjAAAA8AAAACRyWFlaAAABFAAAABRnWFlaAAABKAAAABRiWFlaAAABPAAAABR3dHB0AAABUAAAABRyVFJDAAABZAAAAChnVFJDAAABZAAAAChiVFJDAAABZAAAAChjcHJ0AAABjAAAADxtbHVjAAAAAAAAAAEAAAAMZW5VUwAAAAgAAAAcAHMAUgBHAEJYWVogAAAAAAAAb6IAADj1AAADkFhZWiAAAAAAAABimQAAt4UAABjaWFlaIAAAAAAAACSgAAAPhAAAts9YWVogAAAAAAAA9tYAAQAAAADTLXBhcmEAAAAAAAQAAAACZmYAAPKnAAANWQAAE9AAAApbAAAAAAAAAABtbHVjAAAAAAAAAAEAAAAMZW5VUwAAACAAAAAcAEcAbwBvAGcAbABlACAASQBuAGMALgAgADIAMAAxADb/2wBDAAUDBAQEAwUEBAQFBQUGBwwIBwcHBw8LCwkMEQ8SEhEPERETFhwXExQaFRERGCEYGh0dHx8fExciJCIeJBweHx7/2wBDAQUFBQcGBw4ICA4eFBEUHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh7/wAARCADhAOEDASIAAhEBAxEB/8QAHAABAAIDAQEBAAAAAAAAAAAAAAYHBAUIAwEC/8QARhAAAQMDAQUFBAUHCgcAAAAAAQACAwQFEQYHEiExURNBYXGRFCIygQgjUmKhFTNCcoKxwRY0U5KissLR4fAXJFRzhJPS/8QAGwEBAAIDAQEAAAAAAAAAAAAAAAQFAgMGBwH/xAA0EQACAQMBBQUHBAIDAAAAAAAAAQIDBBEFEiExQVEGYXGB8BMUIjKRocEjUtHhFbFCYqL/2gAMAwEAAhEDEQA/AOy0REAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAEREAREQBERAERRXVus6OyGWGKM1VTFhnYs4l8zx9XE3q48CejefNudVavToR26jwjbRoVK89imssksE8cz5WRuBMT9x/gcA49CF6rVaUoamgs0UddIJa6Uumqnjk6V53nY8BnA8AFtVlSk5QTksMxqRUZNReUgiIszAIiIAiIgCIiAIiIAiIgCIiAIiIAiIgCIiAIsO9XShs9smuNxqGwU0Lcve78AB3k8gBzWv0zqWi1BVVrbce1p6Xs2mYcWue4EloPI4G7yJ4laZXFKNRU3JbT5c/W42xoVJU3VUXsrny9bzeIThCVUG2PX+42bTllqPfOW1tSw/D1jaevU93LnnEfUdQpWFF1aj8F1fQlabp1bUK6o0l4vkl1ZYVbqSj9opaG3vbVVlXKWRMaeAa345SfsN48e8jAW8HAKvNjGlaqz2914uoeK6siayON44wQj4W8eWenIANHct1tE1lRaTtm87dnr5gfZ6fPE/ed0aP8AQLTb3so2vvV18C446L+X/RtuLGMrv3W0e2+Ger/hdfFmLtQ1rDpe29jSubJdKhv1EZ4iMf0jh0HcO8/NQTY3pOovd1/lVeS+WCKUyQdpxM02cl58AfU+S1GidM3XaBqGa7XiaU0Qk3qmfl2hz+bZ04dOQ8V0BQ00FFSRUlLCyGCJgZGxgwGgcgFTWdKrrFyryusUo/JHq+rLy+q0tFtXZUHmrL55dF+1ev69hyREXWnHhERAEREAREQBERAEREAREQBERAEREAREQBYV7utBZrbLcLjUsgp4h7znd/QAd5PcFFtc7RbNpxr6aJwr7jjAgidwYfvu7vLiVVkNNrDaddxPMSKVjiBIQW09OO8NH6TvU9SAqHUNchRl7C2W3VfJcvH19DoNN0GpXj7xcv2dFcW+fgvXdk+akvd+2k6kioLfTvFO1x9npg73Y298kh6+PdyGSeN06D0xTaVsLLfC/tZnO7SomxjtHnv8AOQHRfdGaTtOlLeYbfGXSvA7eofxfKR1PcOeAOAUI2obTI6Rk1o05MH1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"""

# ═══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════════════════════
def calc_p(mtbf, T):
    return round((1 - math.exp(-T / mtbf)) * 100, 1)

def prob_color(p):
    return C["red"] if p >= 80 else C["orange"] if p >= 65 else C["green"]

def urg_color(u):
    return C["red"] if u == "immédiat" else C["orange"] if u == "<1 mois" else C["accent"] if u == "planifié" else C["text2"]

def days_since(date_str):
    d = datetime.date.fromisoformat(date_str)
    now = datetime.date(2026, 3, 20)
    return (now - d).days

def fmt_date(date_str):
    d = datetime.date.fromisoformat(date_str)
    return d.strftime("%d %b %Y")

def get_p30(r):
    return calc_p(r["mtbf"], 30)

# ═══════════════════════════════════════════════════════════════════════════════
#  WIDGET HELPERS
# ═══════════════════════════════════════════════════════════════════════════════
def styled_frame(parent, bg=None, **kw):
    bg = bg or C["bg2"]
    return tk.Frame(parent, bg=bg, **kw)

def label(parent, text, font=FONT_BODY, fg=None, bg=None, **kw):
    fg = fg or C["text"]
    bg = bg or C["bg2"]
    return tk.Label(parent, text=text, font=font, fg=fg, bg=bg, **kw)

def sep(parent, bg=None):
    bg = bg or C["border"]
    return tk.Frame(parent, height=1, bg=bg)

# ═══════════════════════════════════════════════════════════════════════════════
#  APPLICATION PRINCIPALE
# ═══════════════════════════════════════════════════════════════════════════════
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GMAO Prédictive — Rames ZM · ONCF")
        self.configure(bg=C["bg"])
        self.geometry("1280x760")
        self.minsize(1100, 680)
        self.current_user = None
        self._clock_id = None
        self._build_login()
        self._start_clock()

    # ── CLOCK ─────────────────────────────────────────────────────────────────
    def _start_clock(self):
        self._tick()

    def _tick(self):
        now = datetime.datetime.now()
        ts  = now.strftime("%H:%M:%S")
        dt  = now.strftime("%A %d %B %Y").capitalize()
        if hasattr(self, "lbl_clock") and self.lbl_clock.winfo_exists():
            self.lbl_clock.config(text=ts)
        if hasattr(self, "lbl_date") and self.lbl_date.winfo_exists():
            self.lbl_date.config(text=dt)
        if hasattr(self, "lbl_topbar_clock") and self.lbl_topbar_clock.winfo_exists():
            self.lbl_topbar_clock.config(text=ts)
        self._clock_id = self.after(1000, self._tick)

    # ══════════════════════════════════════════════════════════════════════════
    #  LOGIN
    # ══════════════════════════════════════════════════════════════════════════
    def _build_login(self):
        self.login_frame = tk.Frame(self, bg=C["bg2"])
        self.login_frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        # ── panneau gauche orange ──────────────────────────────────────────────
        left = tk.Frame(self.login_frame, bg=C["accent2"], width=480)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        inner = tk.Frame(left, bg=C["accent2"])
        inner.place(relx=0.5, rely=0.5, anchor="center")

        # Logo ONCF
        if PIL_OK:
            try:
                img_data = base64.b64decode(LOGO_B64)
                img = Image.open(io.BytesIO(img_data)).resize((160, 160), Image.LANCZOS)
                # Rendre blanc (logo sur fond orange)
                img = img.convert("RGBA")
                data = img.getdata()
                new_data = []
                for item in data:
                    # Garder la transparence, teindre en blanc
                    if item[3] > 30:
                        new_data.append((255, 255, 255, item[3]))
                    else:
                        new_data.append((0, 0, 0, 0))
                img.putdata(new_data)
                bg_img = Image.new("RGBA", img.size, C["accent2"].lstrip("#"))
                # simple overlay
                self._logo_img = ImageTk.PhotoImage(img)
                tk.Label(inner, image=self._logo_img, bg=C["accent2"]).pack(pady=(0, 20))
            except Exception:
                tk.Label(inner, text="ONCF", font=("Segoe UI", 36, "bold"), fg="white", bg=C["accent2"]).pack(pady=(0, 20))
        else:
            tk.Label(inner, text="ONCF", font=("Segoe UI", 36, "bold"), fg="white", bg=C["accent2"]).pack(pady=(0, 20))

        # Horloge
        self.lbl_clock = tk.Label(inner, text="00:00:00",
                                  font=("Courier New", 38, "bold"), fg="white", bg=C["accent2"])
        self.lbl_clock.pack()
        self.lbl_date = tk.Label(inner, text="",
                                 font=("Courier New", 11), fg="#FFE0CC", bg=C["accent2"])
        self.lbl_date.pack(pady=(2, 18))

        tk.Label(inner, text="GMAO · RAMES ZM",
                 font=("Segoe UI", 18, "bold"), fg="white", bg=C["accent2"]).pack()
        tk.Frame(inner, height=2, width=60, bg="white").pack(pady=12)
        tk.Label(inner, text="Rame automotrice ZM\nONCF (EMIC) · Casablanca",
                 font=("Segoe UI", 11), fg="#FFE8D6", bg=C["accent2"], justify="center").pack()
        tk.Frame(inner, height=2, width=60, bg="white").pack(pady=12)
        tk.Label(inner, text="CASABLANCA · MAROC · 2026",
                 font=("Courier New", 10), fg="#FBBF94", bg=C["accent2"]).pack()

        # ── panneau droit (formulaire) ─────────────────────────────────────────
        right = tk.Frame(self.login_frame, bg=C["bg2"])
        right.pack(side="right", fill="both", expand=True)

        form = tk.Frame(right, bg=C["bg2"])
        form.place(relx=0.5, rely=0.5, anchor="center", width=360)

        tk.Label(form, text="Connexion au système",
                 font=("Segoe UI", 18, "bold"), fg=C["text"], bg=C["bg2"]).pack(anchor="w")
        tk.Label(form, text="Système de maintenance prédictive · ONCF EMIC",
                 font=FONT_SMALL, fg=C["text2"], bg=C["bg2"]).pack(anchor="w", pady=(4, 20))

        # Identifiant
        tk.Label(form, text="IDENTIFIANT", font=FONT_MONO, fg=C["text3"], bg=C["bg2"]).pack(anchor="w")
        self.entry_user = tk.Entry(form, font=FONT_BODY, relief="flat",
                                   bg="#F9FAFB", fg=C["text"], insertbackground=C["text"])
        self.entry_user.pack(fill="x", ipady=8, pady=(4, 14))
        self.entry_user.config(highlightthickness=1, highlightbackground=C["border"],
                               highlightcolor=C["accent"])
        self.entry_user.bind("<Return>", lambda e: self.entry_pass.focus())

        # Mot de passe
        tk.Label(form, text="MOT DE PASSE", font=FONT_MONO, fg=C["text3"], bg=C["bg2"]).pack(anchor="w")
        self.entry_pass = tk.Entry(form, show="•", font=FONT_BODY, relief="flat",
                                   bg="#F9FAFB", fg=C["text"], insertbackground=C["text"])
        self.entry_pass.pack(fill="x", ipady=8, pady=(4, 20))
        self.entry_pass.config(highlightthickness=1, highlightbackground=C["border"],
                               highlightcolor=C["accent"])
        self.entry_pass.bind("<Return>", lambda e: self._do_login())

        # Bouton
        btn = tk.Button(form, text="SE CONNECTER", font=("Segoe UI", 11, "bold"),
                        fg="white", bg=C["accent"], activebackground=C["accent2"],
                        activeforeground="white", relief="flat", cursor="hand2",
                        command=self._do_login)
        btn.pack(fill="x", ipady=10)

        # Erreur
        self.lbl_err = tk.Label(form, text="", font=FONT_MONO, fg=C["red"], bg=C["bg2"])
        self.lbl_err.pack(pady=(8, 0))

        # Footer
        tk.Label(form, text="PFE 2025-2026 · FDALI Ihsane & ELKETTANI Rahma · FST-BM",
                 font=("Segoe UI", 8), fg=C["text3"], bg=C["bg2"]).pack(pady=(30, 0))

    def _do_login(self):
        u = self.entry_user.get().strip().upper()
        p = self.entry_pass.get().strip()
        if not u:
            self.lbl_err.config(text="Veuillez entrer votre identifiant.")
            return
        if not p:
            self.lbl_err.config(text="Veuillez entrer le mot de passe.")
            return
        if u not in USERS:
            self.lbl_err.config(text="Identifiant non reconnu. Vérifiez votre saisie.")
            return
        if p != MASTER_PASSWORD:
            self.lbl_err.config(text="Mot de passe incorrect.")
            return
        self.current_user = u
        self.login_frame.destroy()
        self._build_app()

    # ══════════════════════════════════════════════════════════════════════════
    #  APPLICATION
    # ══════════════════════════════════════════════════════════════════════════
    def _build_app(self):
        self._main = tk.Frame(self, bg=C["bg"])
        self._main.pack(fill="both", expand=True)
        self._build_sidebar()
        self._build_content_area()
        self._show_page("dashboard")

    # ── SIDEBAR ───────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        sb = tk.Frame(self._main, bg=C["sidebar"], width=210,
                      relief="flat", bd=0,
                      highlightthickness=1, highlightbackground=C["border"])
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        # Logo
        logo_f = tk.Frame(sb, bg=C["sidebar"])
        logo_f.pack(fill="x", padx=14, pady=(14, 10))
        icon = tk.Frame(logo_f, bg="#FFF7ED", width=32, height=32,
                        highlightthickness=1, highlightbackground="#FDBA74")
        icon.pack(side="left")
        icon.pack_propagate(False)
        tk.Label(icon, text="⚡", font=("Segoe UI", 14), fg=C["accent"], bg="#FFF7ED").pack(expand=True)
        txt_f = tk.Frame(logo_f, bg=C["sidebar"])
        txt_f.pack(side="left", padx=(8, 0))
        tk.Label(txt_f, text="GMAO·ZM", font=("Courier New", 11, "bold"),
                 fg=C["text"], bg=C["sidebar"]).pack(anchor="w")
        tk.Label(txt_f, text="ONCF · EMIC", font=("Courier New", 8),
                 fg=C["text3"], bg=C["sidebar"]).pack(anchor="w")
        sep(sb).pack(fill="x")

        # Navigation
        nav = tk.Frame(sb, bg=C["sidebar"])
        nav.pack(fill="both", expand=True, padx=8, pady=8)

        self._nav_btns = {}
        self._current_page = None

        def nav_label(text):
            tk.Label(nav, text=text, font=("Courier New", 8),
                     fg=C["text3"], bg=C["sidebar"]).pack(anchor="w", padx=6, pady=(10, 3))

        def nav_btn(txt, icon_txt, page, badge=None):
            f = tk.Frame(nav, bg=C["sidebar"], cursor="hand2")
            f.pack(fill="x", pady=1)
            lbl = tk.Label(f, text=f" {icon_txt}  {txt}", font=FONT_BODY,
                           fg=C["text2"], bg=C["sidebar"], anchor="w")
            lbl.pack(side="left", fill="x", expand=True, ipady=7, padx=6)
            if badge:
                b = tk.Label(f, text=badge, font=("Courier New", 8),
                             fg=C["red"], bg="#FEE2E2", padx=5)
                b.pack(side="right", padx=6)
            def on_click(p=page):
                self._show_page(p)
            for w in [f, lbl]:
                w.bind("<Button-1>", lambda e, p=page: on_click(p))
                w.bind("<Enter>", lambda e, ff=f, ll=lbl: (
                    ff.config(bg="#F9FAFB"), ll.config(bg="#F9FAFB")))
                w.bind("<Leave>", lambda e, ff=f, ll=lbl, p=page: (
                    ff.config(bg=C["nav_act"] if self._current_page == p else C["sidebar"]),
                    ll.config(bg=C["nav_act"] if self._current_page == p else C["sidebar"],
                              fg=C["accent"] if self._current_page == p else C["text2"])))
            self._nav_btns[page] = (f, lbl)

        nav_label("PRINCIPAL")
        nav_btn("Tableau de bord", "▦", "dashboard")
        nav_btn("État des rames",  "🚆", "fleet",     badge="10")
        nav_btn("Historique pannes","⏱", "history")
        nav_label("ANALYSE")
        nav_btn("Analyses & Graphiques", "📈", "analytics")
        nav_btn("Pareto & Criticité",    "▬", "pareto")
        nav_label("GESTION")
        nav_btn("Ajouter incident", "＋", "add")
        nav_btn("Alertes actives",  "🔔", "alerts", badge="10")

        sep(sb).pack(fill="x")

        # User footer
        user_f = tk.Frame(sb, bg=C["sidebar"])
        user_f.pack(fill="x", padx=10, pady=10)
        u = self.current_user
        info = USERS[u]
        av = tk.Label(user_f, text=info["initials"], font=("Segoe UI", 10, "bold"),
                      fg="white", bg=C["accent"], width=3, height=1)
        av.pack(side="left")
        txt = tk.Frame(user_f, bg=C["sidebar"])
        txt.pack(side="left", padx=8)
        tk.Label(txt, text=u, font=("Segoe UI", 9, "bold"),
                 fg=C["text"], bg=C["sidebar"]).pack(anchor="w")
        tk.Label(txt, text=info["role"], font=("Courier New", 7),
                 fg=C["text3"], bg=C["sidebar"]).pack(anchor="w")
        tk.Button(user_f, text="⏻", font=("Segoe UI", 11),
                  fg=C["text3"], bg=C["sidebar"], relief="flat",
                  cursor="hand2", command=self._logout,
                  activebackground=C["bg"], activeforeground=C["red"]).pack(side="right")

    def _set_nav_active(self, page):
        for p, (f, lbl) in self._nav_btns.items():
            if p == page:
                f.config(bg=C["nav_act"])
                lbl.config(bg=C["nav_act"], fg=C["accent"])
            else:
                f.config(bg=C["sidebar"])
                lbl.config(bg=C["sidebar"], fg=C["text2"])
        self._current_page = page

    # ── TOPBAR ────────────────────────────────────────────────────────────────
    def _build_content_area(self):
        right = tk.Frame(self._main, bg=C["bg"])
        right.pack(side="right", fill="both", expand=True)

        # Topbar
        tb = tk.Frame(right, bg=C["bg2"], height=56,
                      highlightthickness=1, highlightbackground=C["border"])
        tb.pack(fill="x")
        tb.pack_propagate(False)

        self.lbl_page_title = tk.Label(tb, text="", font=FONT_H2,
                                       fg=C["text"], bg=C["bg2"])
        self.lbl_page_title.pack(side="left", padx=20)
        self.lbl_page_sub = tk.Label(tb, text="", font=FONT_SMALL,
                                     fg=C["text2"], bg=C["bg2"])
        self.lbl_page_sub.pack(side="left", padx=(0, 20))

        # Live + clock (right)
        clk_f = tk.Frame(tb, bg=C["bg2"])
        clk_f.pack(side="right", padx=20)
        dot = tk.Label(clk_f, text="●", font=("Segoe UI", 10),
                       fg=C["green"], bg=C["bg2"])
        dot.pack(side="left")
        tk.Label(clk_f, text=" TEMPS RÉEL", font=("Courier New", 9),
                 fg=C["green"], bg=C["bg2"]).pack(side="left")
        self.lbl_topbar_clock = tk.Label(clk_f, text="", font=("Courier New", 11, "bold"),
                                         fg=C["accent"], bg=C["bg2"])
        self.lbl_topbar_clock.pack(side="left", padx=(12, 0))

        # Scrollable content area
        self._content = tk.Frame(right, bg=C["bg"])
        self._content.pack(fill="both", expand=True)

    def _clear_content(self):
        for w in self._content.winfo_children():
            w.destroy()

    def _show_page(self, name):
        self._set_nav_active(name)
        self._clear_content()
        titles = {
            "dashboard": ("Tableau de bord",         "Vue d'ensemble · Rames ZM · ONCF-EMIC"),
            "fleet":     ("État des rames",           "Surveillance temps réel · 11 rames ZM"),
            "history":   ("Historique des pannes",    "Journal complet 2021–2026"),
            "analytics": ("Analyses & Graphiques",    "Modèle prédictif · MTBF · Courbes de défaillance"),
            "pareto":    ("Pareto & Criticité",       "Analyse des composants défaillants"),
            "add":       ("Ajouter un incident",      "Enregistrement et mise à jour temps réel"),
            "alerts":    ("Alertes actives",          "Plan d'action maintenance prédictive"),
        }
        t, s = titles.get(name, ("", ""))
        self.lbl_page_title.config(text=t)
        self.lbl_page_sub.config(text=s)

        pages = {
            "dashboard": self._page_dashboard,
            "fleet":     self._page_fleet,
            "history":   self._page_history,
            "analytics": self._page_analytics,
            "pareto":    self._page_pareto,
            "add":       self._page_add,
            "alerts":    self._page_alerts,
        }
        pages.get(name, lambda: None)()

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE : DASHBOARD
    # ═══════════════════════════════════════════════════════════════════════════
    def _page_dashboard(self):
        # Scrollable
        canvas = tk.Canvas(self._content, bg=C["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(self._content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        frame = tk.Frame(canvas, bg=C["bg"])
        win = canvas.create_window((0, 0), window=frame, anchor="nw")
        def on_conf(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(win, width=canvas.winfo_width())
        frame.bind("<Configure>", on_conf)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        pad = tk.Frame(frame, bg=C["bg"])
        pad.pack(fill="both", expand=True, padx=18, pady=16)

        # ── KPIs ──────────────────────────────────────────────────────────────
        kpi_row = tk.Frame(pad, bg=C["bg"])
        kpi_row.pack(fill="x", pady=(0, 16))
        kpis = [
            ("TOTAL PANNES",    "966",       "2021 – 2026",          C["accent"],  "↑ +28 ce mois"),
            ("RAMES CRITIQUES", "10",        "Probabilité >70% / 30j", C["red"],   "P1 · Priorité max"),
            ("MTBF MOYEN PARC", "18.5 j",   "Médiane 11 rames",      C["accent2"],"ZM02 : 34j max"),
            ("COMPOSANT #1",    "Hacheur",   "100 pannes · 20.8%",   C["green"],   "Pareto critique"),
        ]
        for i, (lbl_txt, val, sub, color, trend) in enumerate(kpis):
            kpi_row.columnconfigure(i, weight=1, uniform="kpi")
            f = tk.Frame(kpi_row, bg=C["bg2"], padx=16, pady=14,
                         highlightthickness=1, highlightbackground=C["border"])
            f.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            # top bar couleur
            tk.Frame(f, bg=color, height=3).pack(fill="x")
            tk.Label(f, text=lbl_txt, font=("Courier New", 8), fg=C["text3"], bg=C["bg2"]).pack(anchor="w", pady=(6, 2))
            tk.Label(f, text=val, font=("Segoe UI", 22, "bold"), fg=color, bg=C["bg2"]).pack(anchor="w")
            tk.Label(f, text=sub, font=FONT_SMALL, fg=C["text2"], bg=C["bg2"]).pack(anchor="w")
            tk.Label(f, text=trend, font=("Courier New", 8), fg=C["text3"], bg=C["bg2"]).pack(anchor="w", pady=(4, 0))

        # ── Graphiques ligne 1 ─────────────────────────────────────────────────
        row1 = tk.Frame(pad, bg=C["bg"])
        row1.pack(fill="x", pady=(0, 14))
        row1.columnconfigure(0, weight=1, uniform="g")
        row1.columnconfigure(1, weight=1, uniform="g")

        self._chart_card(row1, 0, "ÉVOLUTION ANNUELLE DES PANNES  2021–2026", self._chart_yearly)
        self._chart_card(row1, 1, "SAISONNALITÉ MENSUELLE  cumul 2021–2026",  self._chart_monthly)

        # ── Graphiques ligne 2 ─────────────────────────────────────────────────
        row2 = tk.Frame(pad, bg=C["bg"])
        row2.pack(fill="x", pady=(0, 14))
        row2.columnconfigure(0, weight=1, uniform="g2")
        row2.columnconfigure(1, weight=1, uniform="g2")

        self._chart_card(row2, 0, "PROBABILITÉ DE PANNE À 30J PAR RAME",  self._chart_prob30)
        self._chart_card(row2, 1, "RÉPARTITION PAR NATURE DE PANNE",       self._chart_nature)

        # ── Alertes ────────────────────────────────────────────────────────────
        tk.Label(pad, text="Alertes prioritaires", font=FONT_H3,
                 fg=C["text"], bg=C["bg"]).pack(anchor="w", pady=(0, 8))
        top = sorted(RAMES, key=lambda r: -get_p30(r))[:5]
        for r in top:
            p = get_p30(r)
            self._alert_row(pad, r, p)

    def _chart_card(self, parent, col, title, chart_fn):
        f = tk.Frame(parent, bg=C["bg2"],
                     highlightthickness=1, highlightbackground=C["border"])
        f.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 10, 0))
        tk.Label(f, text=title, font=("Courier New", 8), fg=C["text2"],
                 bg=C["bg2"]).pack(anchor="w", padx=14, pady=(12, 4))
        sep(f, C["border"]).pack(fill="x", padx=14)
        chart_fn(f)

    def _alert_row(self, parent, r, p):
        color = C["red"] if p >= 80 else C["orange"]
        f = tk.Frame(parent, bg=C["bg2"],
                     highlightthickness=1, highlightbackground=C["border"])
        f.pack(fill="x", pady=3)
        bar = tk.Frame(f, bg=color, width=4)
        bar.pack(side="left", fill="y")
        body = tk.Frame(f, bg=C["bg2"])
        body.pack(side="left", fill="both", expand=True, padx=12, pady=8)
        tk.Label(body, text=f"{r['id']} — {r['composant']}  ·  P(30j) = {p}%",
                 font=("Segoe UI", 10, "bold"), fg=C["text"], bg=C["bg2"]).pack(anchor="w")
        tk.Label(body, text=f"{r['action']}  ·  MTBF: {r['mtbf']}j  ·  Urgence: {r['urgence']}",
                 font=FONT_SMALL, fg=C["text2"], bg=C["bg2"]).pack(anchor="w")
        tk.Label(body, text=f"Dernière panne : {fmt_date(r['lastPanne'])}  ({days_since(r['lastPanne'])}j)",
                 font=("Courier New", 8), fg=C["text3"], bg=C["bg2"]).pack(anchor="w", pady=(2, 0))

    # ── CHARTS ────────────────────────────────────────────────────────────────
    def _make_fig(self, parent, w=4.2, h=2.2):
        plt.rcParams.update({
            "axes.facecolor":  "#FFFFFF",
            "figure.facecolor":"#FFFFFF",
            "axes.edgecolor":  "#E5E7EB",
            "grid.color":      "#F3F4F6",
            "text.color":      "#6B7280",
            "xtick.color":     "#6B7280",
            "ytick.color":     "#6B7280",
        })
        fig = Figure(figsize=(w, h), dpi=96)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)
        return fig

    def _chart_yearly(self, parent):
        fig = self._make_fig(parent)
        ax  = fig.add_subplot(111)
        years = [y for y, _ in YEARLY]
        vals  = [v for _, v in YEARLY]
        colors= ["#F97316" if y != "2024" else "#DC2626" for y in years]
        ax.bar(years, vals, color=colors, edgecolor="none", width=0.5)
        ax.set_ylim(0, max(vals)*1.2)
        ax.grid(axis="y", linewidth=0.5)
        ax.tick_params(labelsize=8)
        fig.tight_layout(pad=1.2)
        FigureCanvasTkAgg(fig, master=parent).get_tk_widget()

    def _chart_monthly(self, parent):
        fig = self._make_fig(parent)
        ax  = fig.add_subplot(111)
        x = range(len(MOIS))
        ax.fill_between(x, MONTHLY, alpha=0.1, color="#F97316")
        ax.plot(x, MONTHLY, color="#F97316", linewidth=2, marker="o", markersize=3)
        ax.set_xticks(list(x)); ax.set_xticklabels(MOIS, fontsize=7)
        ax.grid(axis="y", linewidth=0.5)
        ax.tick_params(labelsize=8)
        fig.tight_layout(pad=1.2)

    def _chart_prob30(self, parent):
        fig = self._make_fig(parent)
        ax  = fig.add_subplot(111)
        ids   = [r["id"] for r in RAMES]
        probs = [get_p30(r) for r in RAMES]
        colors= [("#DC2626" if p >= 80 else "#F97316" if p >= 65 else "#16A34A") for p in probs]
        ax.bar(ids, probs, color=colors, edgecolor="none", width=0.55)
        ax.set_ylim(0, 100); ax.axhline(80, color="#DC2626", linestyle="--", linewidth=0.8, alpha=0.5)
        ax.axhline(65, color="#F97316", linestyle="--", linewidth=0.8, alpha=0.5)
        ax.tick_params(axis="x", labelsize=7, rotation=30)
        ax.tick_params(axis="y", labelsize=8)
        ax.set_ylabel("%", fontsize=8)
        ax.grid(axis="y", linewidth=0.5)
        fig.tight_layout(pad=1.2)

    def _chart_nature(self, parent):
        fig = self._make_fig(parent)
        ax  = fig.add_subplot(111)
        lbs = ["Traction", "Matériel", "Indéterminé", "Confort"]
        vals= [471, 375, 41, 5]
        cols= ["#DC2626CC", "#22D3EECC", "#F97316CC", "#7C3AEDCC"]
        wedges, texts, autotexts = ax.pie(vals, labels=lbs, colors=cols,
                                           autopct="%1.0f%%", startangle=90,
                                           wedgeprops={"linewidth": 0})
        for t in texts:     t.set_fontsize(7)
        for t in autotexts: t.set_fontsize(7)
        fig.tight_layout(pad=0.5)

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE : FLEET
    # ═══════════════════════════════════════════════════════════════════════════
    def _page_fleet(self):
        top = tk.Frame(self._content, bg=C["bg"])
        top.pack(fill="x", padx=18, pady=(14, 8))
        tk.Label(top, text="État temps réel — Parc ZM", font=FONT_H2,
                 fg=C["text"], bg=C["bg"]).pack(side="left")

        # Filtres
        self._fleet_filter = tk.StringVar(value="all")
        for txt, val in [("Toutes","all"),("Critique","critical"),("Stable","ok")]:
            rb = tk.Radiobutton(top, text=txt, variable=self._fleet_filter, value=val,
                                font=FONT_SMALL, fg=C["text2"], bg=C["bg"],
                                activebackground=C["bg"], cursor="hand2",
                                command=self._render_fleet_grid,
                                selectcolor=C["bg"])
            rb.pack(side="right", padx=4)

        # Grid scrollable
        canvas = tk.Canvas(self._content, bg=C["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(self._content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        self._fleet_frame = tk.Frame(canvas, bg=C["bg"])
        win = canvas.create_window((0, 0), window=self._fleet_frame, anchor="nw")
        self._fleet_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self._render_fleet_grid()

    def _render_fleet_grid(self):
        for w in self._fleet_frame.winfo_children():
            w.destroy()
        filt = self._fleet_filter.get()
        data = RAMES if filt == "all" else [r for r in RAMES if (get_p30(r) >= 70) == (filt == "critical")]
        pad = tk.Frame(self._fleet_frame, bg=C["bg"])
        pad.pack(fill="both", expand=True, padx=18, pady=8)
        COLS = 4
        for i, r in enumerate(data):
            p = get_p30(r)
            row_, col_ = divmod(i, COLS)
            pad.columnconfigure(col_, weight=1, uniform="rc")
            bc = C["red"] if p >= 80 else C["orange"] if p >= 65 else C["green"]
            card = tk.Frame(pad, bg=C["bg2"],
                            highlightthickness=1, highlightbackground=bc,
                            cursor="hand2")
            card.grid(row=row_, column=col_, sticky="nsew", padx=5, pady=5)
            card.bind("<Button-1>", lambda e, rid=r["id"]: self._open_rame_detail(rid))
            # left border
            tk.Frame(card, bg=bc, width=4).pack(side="left", fill="y")
            body = tk.Frame(card, bg=C["bg2"])
            body.pack(fill="both", expand=True, padx=10, pady=10)
            # header
            h = tk.Frame(body, bg=C["bg2"])
            h.pack(fill="x")
            tk.Label(h, text=r["id"], font=("Courier New", 14, "bold"),
                     fg=C["text"], bg=C["bg2"]).pack(side="left")
            badge_txt = "CRITIQUE" if p >= 80 else "ALERTE" if p >= 65 else "STABLE"
            badge_bg  = "#FEE2E2" if p >= 80 else "#FEF3C7" if p >= 65 else "#DCFCE7"
            badge_fg  = C["red"] if p >= 80 else C["yellow"] if p >= 65 else C["green"]
            tk.Label(h, text=badge_txt, font=("Courier New", 7), fg=badge_fg,
                     bg=badge_bg, padx=5).pack(side="right")
            # prob bar
            tk.Label(body, text=f"P(30j)  {p}%", font=("Courier New", 9),
                     fg=bc, bg=C["bg2"]).pack(anchor="w", pady=(6, 2))
            bar_bg = tk.Frame(body, bg=C["border"], height=5)
            bar_bg.pack(fill="x")
            tk.Frame(bar_bg, bg=bc, height=5, width=int(p * 1.6)).place(x=0, y=0)
            # meta
            tk.Label(body, text=f"MTBF: {r['mtbf']}j   ·   {r['pannes']} pannes",
                     font=("Courier New", 8), fg=C["text3"], bg=C["bg2"]).pack(anchor="w", pady=(6, 0))

    def _open_rame_detail(self, rame_id):
        r = next((x for x in RAMES if x["id"] == rame_id), None)
        if not r:
            return
        win = tk.Toplevel(self)
        win.title(f"Détail — {rame_id}")
        win.geometry("680x700")
        win.configure(bg=C["bg2"])
        win.resizable(True, True)

        p30 = get_p30(r); p60 = calc_p(r["mtbf"], 60); p90 = calc_p(r["mtbf"], 90)
        ds  = days_since(r["lastPanne"])

        # Header
        hdr = tk.Frame(win, bg=C["accent2"], padx=20, pady=14)
        hdr.pack(fill="x")
        tk.Label(hdr, text=r["id"], font=("Courier New", 22, "bold"),
                 fg="white", bg=C["accent2"]).pack(side="left")
        tk.Label(hdr, text=r["composant"], font=FONT_SMALL,
                 fg="#FFE0CC", bg=C["accent2"]).pack(side="left", padx=(12, 0))

        body = tk.Frame(win, bg=C["bg2"])
        body.pack(fill="both", expand=True, padx=20, pady=14)

        def row(lbl_txt, val_txt, val_color=C["text"]):
            f = tk.Frame(body, bg=C["bg2"])
            f.pack(fill="x", pady=2)
            tk.Label(f, text=lbl_txt, font=FONT_SMALL, fg=C["text2"],
                     bg=C["bg2"], width=22, anchor="w").pack(side="left")
            tk.Label(f, text=val_txt, font=("Courier New", 9, "bold"),
                     fg=val_color, bg=C["bg2"]).pack(side="left")
            sep(body, C["border"]).pack(fill="x")

        row("Total pannes 2021–26",  str(r["pannes"]))
        row("MTBF",                  f"{r['mtbf']} jours")
        row("Dernière panne",        fmt_date(r["lastPanne"]))
        row("Jours depuis panne",    f"{ds} j", C["red"] if ds > r["mtbf"] else C["green"])
        row("Retard moyen",          f"{r['retard']} min")
        row("Score criticité",       str(r["score"]))

        # Probabilités
        tk.Label(body, text="PROBABILITÉ DE DÉFAILLANCE", font=("Courier New", 8),
                 fg=C["text3"], bg=C["bg2"]).pack(anchor="w", pady=(12, 4))
        for label_txt, pval in [("30 jours", p30), ("60 jours", p60), ("90 jours", p90)]:
            f = tk.Frame(body, bg=C["bg2"])
            f.pack(fill="x", pady=3)
            tk.Label(f, text=label_txt, font=("Courier New", 9),
                     fg=C["text2"], bg=C["bg2"], width=10, anchor="w").pack(side="left")
            bar_bg = tk.Frame(f, bg=C["border"], height=8, width=200)
            bar_bg.pack(side="left", padx=(0, 10))
            clr = prob_color(pval)
            tk.Frame(bar_bg, bg=clr, height=8,
                     width=int(pval * 2)).place(x=0, y=0)
            tk.Label(f, text=f"{pval}%", font=("Courier New", 9, "bold"),
                     fg=clr, bg=C["bg2"]).pack(side="left")

        # Action
        tk.Label(body, text="ACTION RECOMMANDÉE", font=("Courier New", 8),
                 fg=C["text3"], bg=C["bg2"]).pack(anchor="w", pady=(12, 4))
        af = tk.Frame(body, bg="#F9FAFB",
                      highlightthickness=1, highlightbackground=C["border"])
        af.pack(fill="x", pady=2)
        tk.Label(af, text=r["action"], font=FONT_BODY, fg=C["text"], bg="#F9FAFB",
                 anchor="w").pack(anchor="w", padx=12, pady=6)
        tk.Label(af, text=f"Urgence :  {r['urgence']}", font=("Courier New", 9),
                 fg=urg_color(r["urgence"]), bg="#F9FAFB").pack(anchor="w", padx=12, pady=(0, 6))

        # Historique
        tk.Label(body, text="HISTORIQUE RÉCENT", font=("Courier New", 8),
                 fg=C["text3"], bg=C["bg2"]).pack(anchor="w", pady=(12, 4))
        hist = [i for i in INCIDENTS if i["rame"] == rame_id][-5:][::-1]
        for inc in hist:
            hf = tk.Frame(body, bg="#F9FAFB",
                          highlightthickness=1, highlightbackground=C["border"])
            hf.pack(fill="x", pady=2)
            clr2 = C["red"] if inc["gravite"] == "critique" else C["orange"] if inc["gravite"] == "majeur" else C["accent"]
            tk.Frame(hf, bg=clr2, width=3).pack(side="left", fill="y")
            hb = tk.Frame(hf, bg="#F9FAFB")
            hb.pack(fill="both", expand=True, padx=8, pady=5)
            tk.Label(hb, text=fmt_date(inc["date"]), font=("Courier New", 8),
                     fg=C["text3"], bg="#F9FAFB").pack(anchor="w")
            tk.Label(hb, text=f"{inc['composant']}  ·  {inc['lieu']}  ·  {inc['retard']} min",
                     font=FONT_SMALL, fg=C["text"], bg="#F9FAFB").pack(anchor="w")
            tk.Label(hb, text=inc["gravite"].upper(), font=("Courier New", 7),
                     fg=clr2, bg="#F9FAFB").pack(anchor="w")

        # Courbe probabilité
        tk.Label(body, text="COURBE DE PROBABILITÉ", font=("Courier New", 8),
                 fg=C["text3"], bg=C["bg2"]).pack(anchor="w", pady=(12, 4))
        fig = Figure(figsize=(5.5, 1.8), dpi=90,
                     facecolor=C["bg2"])
        ax  = fig.add_subplot(111)
        ax.set_facecolor(C["bg2"])
        ts  = [0, 10, 20, 30, 45, 60, 90]
        ps  = [calc_p(r["mtbf"], t) for t in ts]
        clr3= C["red"] if p30 >= 80 else C["orange"] if p30 >= 65 else C["accent"]
        ax.fill_between(ts, ps, alpha=0.1, color=clr3)
        ax.plot(ts, ps, color=clr3, linewidth=2, marker="o", markersize=3)
        ax.set_xlabel("Jours", fontsize=8, color=C["text2"])
        ax.set_ylabel("%", fontsize=8, color=C["text2"])
        ax.tick_params(labelsize=7, colors=C["text2"])
        ax.set_ylim(0, 100)
        ax.grid(color="#F3F4F6", linewidth=0.5)
        for spine in ax.spines.values():
            spine.set_edgecolor(C["border"])
        fig.tight_layout(pad=1.0)
        FigureCanvasTkAgg(fig, master=body).get_tk_widget().pack(fill="x")

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE : HISTORY
    # ═══════════════════════════════════════════════════════════════════════════
    def _page_history(self):
        top = tk.Frame(self._content, bg=C["bg"])
        top.pack(fill="x", padx=18, pady=(14, 8))
        tk.Label(top, text="Historique des pannes", font=FONT_H2,
                 fg=C["text"], bg=C["bg"]).pack(side="left")

        # Filtres
        self._hist_rame = tk.StringVar(value="Toutes")
        self._hist_year = tk.StringVar(value="Toutes")
        filt_f = tk.Frame(top, bg=C["bg"])
        filt_f.pack(side="right")
        rame_opts = ["Toutes"] + [r["id"] for r in RAMES]
        year_opts = ["Toutes","2026","2025","2024","2023","2022","2021"]
        for var, opts, lbl_txt in [(self._hist_rame, rame_opts, "Rame :"),
                                    (self._hist_year, year_opts, "Année :")]:
            tk.Label(filt_f, text=lbl_txt, font=FONT_SMALL,
                     fg=C["text2"], bg=C["bg"]).pack(side="left", padx=(8, 2))
            cb = ttk.Combobox(filt_f, textvariable=var, values=opts,
                              width=10, state="readonly")
            cb.pack(side="left")
            cb.bind("<<ComboboxSelected>>", lambda e: self._refresh_history())

        # Scrollable list
        canvas = tk.Canvas(self._content, bg=C["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(self._content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        self._hist_frame = tk.Frame(canvas, bg=C["bg"])
        win = canvas.create_window((0, 0), window=self._hist_frame, anchor="nw")
        self._hist_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self._refresh_history()

    def _refresh_history(self):
        for w in self._hist_frame.winfo_children():
            w.destroy()
        fr = self._hist_rame.get() if hasattr(self, "_hist_rame") else "Toutes"
        fy = self._hist_year.get() if hasattr(self, "_hist_year") else "Toutes"
        data = sorted(INCIDENTS, key=lambda x: x["date"], reverse=True)
        if fr != "Toutes": data = [i for i in data if i["rame"] == fr]
        if fy != "Toutes": data = [i for i in data if i["date"].startswith(fy)]

        pad = tk.Frame(self._hist_frame, bg=C["bg"])
        pad.pack(fill="both", expand=True, padx=18, pady=8)

        if not data:
            tk.Label(pad, text="Aucun incident trouvé.", font=FONT_BODY,
                     fg=C["text3"], bg=C["bg"]).pack(pady=40)
            return

        # Timeline vertical
        for inc in data:
            clr = C["red"] if inc["gravite"] == "critique" else \
                  C["orange"] if inc["gravite"] == "majeur" else C["accent"]
            row = tk.Frame(pad, bg=C["bg"])
            row.pack(fill="x", pady=3)
            # dot + line
            dot_f = tk.Frame(row, bg=C["bg"], width=20)
            dot_f.pack(side="left", fill="y")
            tk.Label(dot_f, text="●", font=("Segoe UI", 8), fg=clr, bg=C["bg"]).pack(pady=(12, 0))
            # content
            cf = tk.Frame(row, bg=C["bg2"],
                          highlightthickness=1, highlightbackground=C["border"])
            cf.pack(side="left", fill="both", expand=True, padx=(4, 0))
            tk.Frame(cf, bg=clr, width=4).pack(side="left", fill="y")
            inner = tk.Frame(cf, bg=C["bg2"])
            inner.pack(fill="both", expand=True, padx=10, pady=8)
            tk.Label(inner, text=fmt_date(inc["date"]), font=("Courier New", 8),
                     fg=C["text3"], bg=C["bg2"]).pack(anchor="w")
            tk.Label(inner, text=f"{inc['rame']}  —  {inc['composant']}",
                     font=("Segoe UI", 10, "bold"), fg=C["text"], bg=C["bg2"]).pack(anchor="w")
            tk.Label(inner, text=inc["desc"], font=FONT_SMALL,
                     fg=C["text2"], bg=C["bg2"], wraplength=700, justify="left").pack(anchor="w", pady=(2, 0))
            tags = tk.Frame(inner, bg=C["bg2"])
            tags.pack(anchor="w", pady=(4, 0))
            for txt, bg_, fg_ in [
                (inc["gravite"].upper(), "#FEE2E2" if inc["gravite"] == "critique" else "#FEF3C7" if inc["gravite"] == "majeur" else "#EFF6FF",
                 clr),
                (inc["type"], "#F3F4F6", C["text2"]),
                (inc["lieu"], "#F3F4F6", C["text2"]),
                (f"{inc['retard']} min", "#F3F4F6", C["text2"]),
            ]:
                tk.Label(tags, text=f" {txt} ", font=("Courier New", 7),
                         fg=fg_, bg=bg_, padx=3).pack(side="left", padx=(0, 4))
            if inc.get("_new"):
                tk.Label(tags, text=" NOUVEAU ", font=("Courier New", 7),
                         fg=C["accent"], bg="#FFF7ED", padx=3).pack(side="left", padx=(0, 4))

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE : ANALYTICS
    # ═══════════════════════════════════════════════════════════════════════════
    def _page_analytics(self):
        canvas = tk.Canvas(self._content, bg=C["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(self._content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        frame = tk.Frame(canvas, bg=C["bg"])
        win = canvas.create_window((0, 0), window=frame, anchor="nw")
        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        pad = tk.Frame(frame, bg=C["bg"])
        pad.pack(fill="both", expand=True, padx=18, pady=16)

        # ── Courbes de probabilité ─────────────────────────────────────────────
        cf = tk.Frame(pad, bg=C["bg2"],
                      highlightthickness=1, highlightbackground=C["border"])
        cf.pack(fill="x", pady=(0, 14))
        tk.Label(cf, text="COURBES DE PROBABILITÉ — MODÈLE EXPONENTIEL MTBF",
                 font=("Courier New", 8), fg=C["text2"], bg=C["bg2"]).pack(anchor="w", padx=14, pady=(10, 4))
        sep(cf, C["border"]).pack(fill="x", padx=14)
        fig = Figure(figsize=(8, 3.2), dpi=90, facecolor=C["bg2"])
        ax  = fig.add_subplot(111)
        ax.set_facecolor(C["bg2"])
        ts  = list(range(0, 121, 5))
        sel = ["ZM06","ZM08","ZM11","ZM14","ZM02"]
        clrs= ["#DC2626","#D97706","#F97316","#EA580C","#16A34A"]
        for rid, clr in zip(sel, clrs):
            r = next(x for x in RAMES if x["id"] == rid)
            ps = [calc_p(r["mtbf"], t) for t in ts]
            ax.plot(ts, ps, color=clr, linewidth=2, label=f"{rid} (MTBF={r['mtbf']}j)")
        ax.set_xlabel("Jours depuis dernière panne", fontsize=8, color=C["text2"])
        ax.set_ylabel("Probabilité (%)", fontsize=8, color=C["text2"])
        ax.set_ylim(0, 100); ax.set_xlim(0, 120)
        ax.legend(fontsize=7, loc="lower right")
        ax.grid(color="#F3F4F6", linewidth=0.5)
        ax.tick_params(labelsize=8, colors=C["text2"])
        for sp in ax.spines.values(): sp.set_edgecolor(C["border"])
        fig.tight_layout(pad=1.2)
        FigureCanvasTkAgg(fig, master=cf).get_tk_widget().pack(fill="x", padx=6, pady=6)

        # ── Ligne 2 ───────────────────────────────────────────────────────────
        row2 = tk.Frame(pad, bg=C["bg"])
        row2.pack(fill="x")
        row2.columnconfigure(0, weight=1, uniform="an")
        row2.columnconfigure(1, weight=1, uniform="an")

        # Pannes par rame
        f1 = tk.Frame(row2, bg=C["bg2"],
                      highlightthickness=1, highlightbackground=C["border"])
        f1.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(f1, text="PANNES PAR RAME (total cumulé)", font=("Courier New", 8),
                 fg=C["text2"], bg=C["bg2"]).pack(anchor="w", padx=14, pady=(10, 4))
        sep(f1, C["border"]).pack(fill="x", padx=14)
        fig2 = Figure(figsize=(4, 2.5), dpi=90, facecolor=C["bg2"])
        ax2  = fig2.add_subplot(111); ax2.set_facecolor(C["bg2"])
        ids  = [r["id"] for r in RAMES]
        vals = [r["pannes"] for r in RAMES]
        ax2.barh(ids, vals, color="#F9731680", edgecolor="none")
        ax2.tick_params(labelsize=7, colors=C["text2"])
        ax2.set_xlabel("Pannes", fontsize=7, color=C["text2"])
        ax2.grid(axis="x", color="#F3F4F6", linewidth=0.5)
        for sp in ax2.spines.values(): sp.set_edgecolor(C["border"])
        fig2.tight_layout(pad=1.0)
        FigureCanvasTkAgg(fig2, master=f1).get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)

        # Matrice de risque
        f2 = tk.Frame(row2, bg=C["bg2"],
                      highlightthickness=1, highlightbackground=C["border"])
        f2.grid(row=0, column=1, sticky="nsew")
        tk.Label(f2, text="MATRICE DE RISQUE — FRÉQUENCE × IMPACT",
                 font=("Courier New", 8), fg=C["text2"], bg=C["bg2"]).pack(anchor="w", padx=14, pady=(10, 4))
        sep(f2, C["border"]).pack(fill="x", padx=14)
        fig3 = Figure(figsize=(4, 2.5), dpi=90, facecolor=C["bg2"])
        ax3  = fig3.add_subplot(111); ax3.set_facecolor(C["bg2"])
        # Scatter des rames
        freq_map = {"ZM06":5,"ZM08":5,"ZM11":5,"ZM13":5,"ZM04":4,"ZM05":4,
                    "ZM15":4,"ZM16":4,"ZM14":3,"ZM03":3,"ZM02":2}
        imp_map  = {"ZM06":5,"ZM08":5,"ZM11":4,"ZM13":4,"ZM04":4,"ZM05":3,
                    "ZM15":3,"ZM16":3,"ZM14":4,"ZM03":3,"ZM02":3}
        for r in RAMES:
            f_v = freq_map.get(r["id"], 3)
            i_v = imp_map.get(r["id"], 3)
            clr2 = "#DC2626" if f_v + i_v >= 8 else "#F97316" if f_v + i_v >= 6 else "#16A34A"
            ax3.scatter(f_v, i_v, s=80, color=clr2, zorder=3)
            ax3.annotate(r["id"], (f_v, i_v), fontsize=6, color=C["text2"],
                         xytext=(4, 4), textcoords="offset points")
        ax3.set_xlim(0.5, 5.5); ax3.set_ylim(0.5, 5.5)
        ax3.set_xlabel("Fréquence", fontsize=7, color=C["text2"])
        ax3.set_ylabel("Impact", fontsize=7, color=C["text2"])
        ax3.grid(color="#F3F4F6", linewidth=0.5)
        ax3.tick_params(labelsize=7, colors=C["text2"])
        for sp in ax3.spines.values(): sp.set_edgecolor(C["border"])
        fig3.tight_layout(pad=1.0)
        FigureCanvasTkAgg(fig3, master=f2).get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE : PARETO
    # ═══════════════════════════════════════════════════════════════════════════
    def _page_pareto(self):
        canvas = tk.Canvas(self._content, bg=C["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(self._content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        frame = tk.Frame(canvas, bg=C["bg"])
        win = canvas.create_window((0, 0), window=frame, anchor="nw")
        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        pad = tk.Frame(frame, bg=C["bg"])
        pad.pack(fill="both", expand=True, padx=18, pady=16)

        # Pareto chart
        cf = tk.Frame(pad, bg=C["bg2"],
                      highlightthickness=1, highlightbackground=C["border"])
        cf.pack(fill="x", pady=(0, 14))
        tk.Label(cf, text="ANALYSE PARETO — COMPOSANTS TRACTION DÉFAILLANTS",
                 font=("Courier New", 8), fg=C["text2"], bg=C["bg2"]).pack(anchor="w", padx=14, pady=(10, 4))
        sep(cf, C["border"]).pack(fill="x", padx=14)
        fig = Figure(figsize=(8, 3.0), dpi=90, facecolor=C["bg2"])
        ax  = fig.add_subplot(111)
        ax2 = ax.twinx()
        ax.set_facecolor(C["bg2"])
        names = [p[0] for p in PARETO]
        vals  = [p[1] for p in PARETO]
        cums  = [p[3] for p in PARETO]
        colors= ["#DC262680" if c <= 50 else "#F9731670" if c <= 80 else "#7C3AED60" for c in cums]
        ax.bar(names, vals, color=colors, edgecolor="none", width=0.6)
        ax2.plot(names, cums, color="#22D3EE", linewidth=2, marker="o", markersize=4)
        ax.tick_params(axis="x", labelsize=7, rotation=20, colors=C["text2"])
        ax.tick_params(axis="y", labelsize=7, colors=C["text2"])
        ax2.tick_params(labelsize=7, colors="#22D3EE")
        ax2.set_ylim(0, 100)
        ax.set_ylabel("Nombre de pannes", fontsize=7, color=C["text2"])
        ax2.set_ylabel("% Cumulé", fontsize=7, color="#22D3EE")
        ax.grid(axis="y", color="#F3F4F6", linewidth=0.5)
        for sp in ax.spines.values(): sp.set_edgecolor(C["border"])
        fig.tight_layout(pad=1.2)
        FigureCanvasTkAgg(fig, master=cf).get_tk_widget().pack(fill="x", padx=6, pady=6)

        # Tableau criticité
        tf = tk.Frame(pad, bg=C["bg2"],
                      highlightthickness=1, highlightbackground=C["border"])
        tf.pack(fill="x")
        tk.Label(tf, text="TABLEAU DE CRITICITÉ — TOP 10 COMPOSANTS",
                 font=("Courier New", 8), fg=C["text2"], bg=C["bg2"]).pack(anchor="w", padx=14, pady=(10, 4))
        sep(tf, C["border"]).pack(fill="x", padx=14)

        # Header
        cols = ["#", "Composant", "Pannes", "% Total", "% Cumulé", "Criticité"]
        widths= [3, 22, 8, 8, 8, 10]
        hrow = tk.Frame(tf, bg="#F9FAFB")
        hrow.pack(fill="x", padx=14)
        for col_txt, w in zip(cols, widths):
            tk.Label(hrow, text=col_txt, font=("Courier New", 8), fg=C["text3"],
                     bg="#F9FAFB", width=w, anchor="w").pack(side="left", pady=6)
        sep(tf, C["border"]).pack(fill="x", padx=14)

        for i, (name, v, pct, cum) in enumerate(PARETO):
            bg_ = C["bg2"] if i % 2 == 0 else "#FAFAFA"
            rw = tk.Frame(tf, bg=bg_)
            rw.pack(fill="x", padx=14)
            crit_txt = "CRITIQUE" if cum <= 50 else "MAJEUR" if cum <= 80 else "MODÉRÉ"
            crit_fg  = C["red"] if cum <= 50 else C["orange"] if cum <= 80 else C["text3"]
            for val, w in zip([str(i+1), name, str(v), f"{pct}%", f"{cum}%", crit_txt], widths):
                fg_ = crit_fg if val in (crit_txt,) else C["accent"] if val == str(v) else C["text"]
                tk.Label(rw, text=val, font=("Courier New", 8) if val != name else FONT_SMALL,
                         fg=fg_, bg=bg_, width=w, anchor="w").pack(side="left", pady=5)
            sep(tf, C["border"]).pack(fill="x", padx=14)

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE : ADD INCIDENT
    # ═══════════════════════════════════════════════════════════════════════════
    def _page_add(self):
        canvas = tk.Canvas(self._content, bg=C["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(self._content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        frame = tk.Frame(canvas, bg=C["bg"])
        win = canvas.create_window((0, 0), window=frame, anchor="nw")
        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        pad = tk.Frame(frame, bg=C["bg"])
        pad.pack(fill="both", expand=True, padx=18, pady=16)

        form = tk.Frame(pad, bg=C["bg2"],
                        highlightthickness=1, highlightbackground=C["border"])
        form.pack(fill="x")
        tk.Label(form, text="Enregistrer un nouvel incident",
                 font=FONT_H2, fg=C["text"], bg=C["bg2"]).pack(anchor="w", padx=20, pady=(16, 2))
        tk.Label(form, text="Les données seront intégrées à l'historique et les probabilités recalculées",
                 font=FONT_SMALL, fg=C["text2"], bg=C["bg2"]).pack(anchor="w", padx=20, pady=(0, 12))
        sep(form, C["border"]).pack(fill="x")

        body = tk.Frame(form, bg=C["bg2"])
        body.pack(fill="x", padx=20, pady=16)

        def field(lbl_txt, widget_fn, row_, col_):
            f = tk.Frame(body, bg=C["bg2"])
            f.grid(row=row_, column=col_, sticky="ew", padx=(0 if col_ == 0 else 12, 0), pady=5)
            body.columnconfigure(col_, weight=1, uniform="fc")
            tk.Label(f, text=lbl_txt.upper(), font=("Courier New", 8),
                     fg=C["text3"], bg=C["bg2"]).pack(anchor="w", pady=(0, 3))
            w = widget_fn(f)
            w.pack(fill="x", ipady=5)
            return w

        def entry(parent):
            e = tk.Entry(parent, font=FONT_BODY, relief="flat",
                         bg="#F9FAFB", fg=C["text"],
                         highlightthickness=1, highlightbackground=C["border"],
                         highlightcolor=C["accent"])
            return e

        def combo(parent, values):
            c = ttk.Combobox(parent, values=values, state="readonly", font=FONT_BODY)
            return c

        self._inc = {}
        self._inc["date"]      = field("Date de l'incident",   entry,   0, 0)
        self._inc["date"].insert(0, "2026-03-20")
        self._inc["rame"]      = field("Rame",    lambda p: combo(p, [r["id"] for r in RAMES]), 0, 1)
        self._inc["type"]      = field("Type d'incident", lambda p: combo(p,
            ["Traction","Matériel","Pneumatique et Frein","Électrique","Mécanique","Autre"]), 1, 0)
        self._inc["composant"] = field("Composant / Organe", lambda p: combo(p,
            ["Hacheur","Chaîne de traction","Disjonction","Appareillage BMT","Appareillage HT",
             "Compresseur","CVS SEIRA","Pantographe","Portes d'accès","Pneumatique / Frein",
             "Relais thermique","Microcontact","Thyristors","Autre"]), 1, 1)
        self._inc["lieu"]      = field("Lieu", lambda p: combo(p,
            ["Casa Port","Casa Voyageurs","Bouskoura","Aéroport Mohammed V","El Jadida",
             "Roches Noires","Nouasser","Mers Sultan","L'Oasis","En cours de route"]), 2, 0)
        self._inc["retard"]    = field("Retard engendré (min)", entry, 2, 1)
        self._inc["gravite"]   = field("Gravité", lambda p: combo(p,
            ["critique","majeur","mineur"]), 3, 0)

        # Description
        tk.Label(body, text="DESCRIPTION / SIGNALEMENT", font=("Courier New", 8),
                 fg=C["text3"], bg=C["bg2"]).grid(row=4, column=0, columnspan=2,
                 sticky="w", pady=(8, 3))
        self._inc["desc"] = tk.Text(body, height=4, font=FONT_BODY, relief="flat",
                                    bg="#F9FAFB", fg=C["text"],
                                    highlightthickness=1, highlightbackground=C["border"],
                                    highlightcolor=C["accent"])
        self._inc["desc"].grid(row=5, column=0, columnspan=2, sticky="ew")

        # Boutons
        btn_f = tk.Frame(body, bg=C["bg2"])
        btn_f.grid(row=6, column=0, columnspan=2, sticky="w", pady=(14, 0))
        tk.Button(btn_f, text="  Enregistrer l'incident  ",
                  font=("Segoe UI", 10, "bold"), fg="white", bg=C["accent"],
                  activebackground=C["accent2"], activeforeground="white",
                  relief="flat", cursor="hand2",
                  command=self._submit_incident).pack(side="left", ipady=8)
        tk.Button(btn_f, text="  Effacer  ",
                  font=("Segoe UI", 10), fg=C["text2"], bg=C["bg2"],
                  relief="flat", cursor="hand2",
                  highlightthickness=1, highlightbackground=C["border"],
                  command=self._clear_form).pack(side="left", ipady=8, padx=(10, 0))

    def _submit_incident(self):
        vals = {k: (w.get() if not isinstance(w, tk.Text) else w.get("1.0", "end-1c"))
                for k, w in self._inc.items()}
        if not vals["date"] or not vals["rame"] or not vals["type"] or not vals["composant"]:
            messagebox.showerror("Champs manquants", "Veuillez remplir tous les champs obligatoires.")
            return
        try:
            retard = int(vals["retard"]) if vals["retard"] else 0
        except ValueError:
            retard = 0
        inc = {
            "date":      vals["date"],
            "rame":      vals["rame"],
            "type":      vals["type"],
            "composant": vals["composant"],
            "lieu":      vals["lieu"],
            "retard":    retard,
            "gravite":   vals["gravite"] or "mineur",
            "desc":      vals["desc"] or "—",
            "_new":      True,
        }
        INCIDENTS.insert(0, inc)

        # Recalcul MTBF
        r = next((x for x in RAMES if x["id"] == vals["rame"]), None)
        if r:
            r["pannes"] += 1
            r["lastPanne"] = vals["date"]
            rIncs = sorted([i for i in INCIDENTS if i["rame"] == vals["rame"]],
                           key=lambda x: x["date"])
            if len(rIncs) >= 2:
                gaps = []
                for i in range(1, len(rIncs)):
                    d1 = datetime.date.fromisoformat(rIncs[i-1]["date"])
                    d2 = datetime.date.fromisoformat(rIncs[i]["date"])
                    diff = (d2 - d1).days
                    if diff > 0: gaps.append(diff)
                if gaps:
                    new_mtbf = round(sum(gaps) / len(gaps), 1)
                    if new_mtbf > 0:
                        r["mtbf"] = new_mtbf

        messagebox.showinfo("✓ Enregistré",
                            f"Incident enregistré avec succès !\n\n"
                            f"Rame : {vals['rame']}\n"
                            f"Composant : {vals['composant']}\n"
                            f"Probabilité recalculée.")
        self._show_page("history")

    def _clear_form(self):
        for k, w in self._inc.items():
            if isinstance(w, tk.Text):
                w.delete("1.0", "end")
            elif isinstance(w, ttk.Combobox):
                w.set("")
            elif isinstance(w, tk.Entry):
                if k != "date":
                    w.delete(0, "end")

    # ═══════════════════════════════════════════════════════════════════════════
    #  PAGE : ALERTS
    # ═══════════════════════════════════════════════════════════════════════════
    def _page_alerts(self):
        canvas = tk.Canvas(self._content, bg=C["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(self._content, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)
        frame = tk.Frame(canvas, bg=C["bg"])
        win = canvas.create_window((0, 0), window=frame, anchor="nw")
        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        pad = tk.Frame(frame, bg=C["bg"])
        pad.pack(fill="both", expand=True, padx=18, pady=16)

        tk.Label(pad, text="Alertes actives — Maintenance prédictive",
                 font=FONT_H2, fg=C["text"], bg=C["bg"]).pack(anchor="w", pady=(0, 4))
        tk.Label(pad, text="Mise à jour : 20/03/2026", font=("Courier New", 8),
                 fg=C["text3"], bg=C["bg"]).pack(anchor="w", pady=(0, 12))

        sorted_rames = sorted(RAMES, key=lambda r: -get_p30(r))
        for r in sorted_rames:
            p = get_p30(r)
            self._alert_row(pad, r, p)

    # ══════════════════════════════════════════════════════════════════════════
    #  LOGOUT
    # ══════════════════════════════════════════════════════════════════════════
    def _logout(self):
        if messagebox.askyesno("Déconnexion", "Confirmer la déconnexion ?"):
            self._main.destroy()
            self.current_user = None
            plt.close("all")
            self._build_login()


# ═══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = App()
    app.mainloop()
