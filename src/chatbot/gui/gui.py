"""
KnowledgeBase GUI  –  macOS-style Tkinter
Eine einzelne Datei. Starten mit: python gui.py

Schnittstellen für externe Klassen:
  app.set_query_handler(fn)      fn(text:str) -> None
  app.set_result(result:dict)    Ergebnistabelle befüllen
  app.add_bot_message(text:str)  KI-Antwort anzeigen
  app.set_sidebar_stats(d:dict)  Sidebar-Werte aktualisieren
  app.set_categories(lst:list)   Kategorie-Buttons erzeugen
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
from datetime import datetime

# ─────────────────────────────────────────────────────────────────
#  DESIGN TOKENS
# ─────────────────────────────────────────────────────────────────
BG_SIDEBAR     = "#1C1C2E"
BG_SIDEBAR_HOV = "#2A2A40"
BG_SIDEBAR_ACT = "#32325A"
BG_MAIN        = "#F2F2F7"
BG_CHAT        = "#FFFFFF"
BG_CARD        = "#FFFFFF"
BG_INPUT       = "#FFFFFF"
BG_TABLE_ALT   = "#F9F9FB"
BG_TABLE_HEAD  = "#EBEBF0"

TX_PRIMARY   = "#1D1D1F"
TX_SECONDARY = "#6E6E73"
TX_SIDEBAR   = "#E5E5EA"
TX_SIDEBAR2  = "#8E8EA0"
TX_WHITE     = "#FFFFFF"
TX_ACCENT    = "#0A84FF"

AC_BLUE   = "#0A84FF"
AC_GREEN  = "#32D74B"
AC_RED    = "#FF453A"
AC_ORANGE = "#FF9F0A"
AC_PURPLE = "#BF5AF2"

BUB_USER   = "#0A84FF"
BUB_BOT    = "#F2F2F7"
BUB_USER_T = "#FFFFFF"
BUB_BOT_T  = "#1D1D1F"

BORDER     = "#D1D1D6"
TITLEBAR   = "#ECECEC"

# Font helper – prefers SF Pro on macOS, falls back gracefully
import tkinter.font as tkfont

def _available_families():
    try:
        root_tmp = tk.Tk()
        root_tmp.withdraw()
        fams = set(tkfont.families(root=root_tmp))
        root_tmp.destroy()
        return fams
    except Exception:
        return set()

_FAM_CACHE = None
def _fam():
    global _FAM_CACHE
    if _FAM_CACHE is None:
        avail = _available_families()
        for candidate in ("SF Pro Display", "Helvetica Neue", "Helvetica",
                          "Segoe UI", "Ubuntu", "DejaVu Sans"):
            if candidate in avail:
                _FAM_CACHE = candidate
                break
        else:
            _FAM_CACHE = "TkDefaultFont"
    return _FAM_CACHE

def _mono():
    avail = _available_families()
    for c in ("SF Mono", "Menlo", "Consolas", "Courier New", "Courier"):
        if c in avail:
            return c
    return "TkFixedFont"

def f(size, bold=False):
    return (_fam(), size, "bold" if bold else "normal")

def fm(size, bold=False):
    return (_mono(), size, "bold" if bold else "normal")


# ─────────────────────────────────────────────────────────────────
#  DEMO DATA  (entfernen / ersetzen wenn echte Services angebunden)
# ─────────────────────────────────────────────────────────────────
DEMO_ROWS = [
    {"Name": "Blauer Pfeilgiftfrosch", "Kategorie": "Amphibien",
     "Habitat": "Tropischer Regenwald", "Gewicht": "3 g",
     "Lebensdauer": "10 J", "Gefährdet": "⚠ Ja"},
    {"Name": "Schneeleopard", "Kategorie": "Säugetiere",
     "Habitat": "Hochgebirge", "Gewicht": "55 kg",
     "Lebensdauer": "18 J", "Gefährdet": "⚠ Ja"},
    {"Name": "Weißer Hai", "Kategorie": "Fische",
     "Habitat": "Weltmeere", "Gewicht": "2 268 kg",
     "Lebensdauer": "70 J", "Gefährdet": "⚠ Ja"},
    {"Name": "Kaiserpinguin", "Kategorie": "Vögel",
     "Habitat": "Antarktis", "Gewicht": "40 kg",
     "Lebensdauer": "25 J", "Gefährdet": "✓ Nein"},
    {"Name": "Komodo-Waran", "Kategorie": "Reptilien",
     "Habitat": "Indonesien", "Gewicht": "70 kg",
     "Lebensdauer": "30 J", "Gefährdet": "⚠ Ja"},
]

DEMO_COLS = ["Name", "Kategorie", "Habitat", "Gewicht", "Lebensdauer", "Gefährdet"]

DEMO_RESPONSES = {
    "frosch":    "Ich habe 1 Amphibie gefunden. Der Blaue Pfeilgiftfrosch ist trotz seiner 3 g Gewicht eines der giftigsten Tiere weltweit. Er lebt im tropischen Regenwald und ist vom Aussterben bedroht.",
    "amphibien": "In der Kategorie Amphibien befindet sich der Blaue Pfeilgiftfrosch – ein faszinierendes, aber hochgiftiges Tier.",
    "hai":       "Der Weiße Hai ist der größte Raubfisch der Erde. Mit bis zu 70 Jahren Lebensdauer und über 2 Tonnen Gewicht ist er beeindruckend – und leider gefährdet.",
    "pinguin":   "Der Kaiserpinguin ist die größte Pinguinart. Er brütet in der Antarktis und ist derzeit nicht vom Aussterben bedroht.",
    "waran":     "Der Komodo-Waran ist die größte lebende Eidechse und lebt auf indonesischen Inseln. Er steht auf der Roten Liste.",
    "leopard":   "Der Schneeleopard bewohnt die Hochgebirge Zentralasiens und gilt als meisterhafter Kletterer. Er ist gefährdet.",
    "gefährdet": "Ich habe 4 gefährdete Arten gefunden: Blauer Pfeilgiftfrosch, Schneeleopard, Weißer Hai und Komodo-Waran.",
    "alle":      "Hier sind alle 5 Einträge in der Datenbank. Nutzen Sie die Sidebar-Kategorien für eine gefilterte Ansicht.",
}

def _demo_respond(text: str):
    """Simuliert LLM-Verarbeitung. Wird durch echten Service ersetzt."""
    time.sleep(0.9)
    low = text.lower()
    for key, reply in DEMO_RESPONSES.items():
        if key in low:
            return reply
    return f"Ich habe Ihre Anfrage verarbeitet. Die Ergebnisse werden in der Tabelle angezeigt."


# ─────────────────────────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────────────────────────
class Sidebar(tk.Frame):
    def __init__(self, parent, on_quick_query, **kw):
        super().__init__(parent, bg=BG_SIDEBAR, width=230, **kw)
        self.pack_propagate(False)
        self._on_query = on_quick_query
        self._stat_labels = {}
        self._cat_frame = None
        self._build()

    def _build(self):
        # ── Logo ──────────────────────────────────────────────────
        top = tk.Frame(self, bg=BG_SIDEBAR)
        top.pack(fill="x", padx=18, pady=(22, 14))

        badge = tk.Canvas(top, width=36, height=36,
                          bg=BG_SIDEBAR, highlightthickness=0)
        badge.pack(side="left", padx=(0, 10))
        badge.create_oval(0, 0, 36, 36, fill=AC_BLUE, outline="")
        badge.create_text(18, 18, text="KB", fill="white",
                          font=f(11, bold=True))

        txt = tk.Frame(top, bg=BG_SIDEBAR)
        txt.pack(side="left")
        tk.Label(txt, text="KnowledgeBase",
                 bg=BG_SIDEBAR, fg=TX_SIDEBAR,
                 font=f(13, bold=True)).pack(anchor="w")
        tk.Label(txt, text="AI-Wissensdatenbank",
                 bg=BG_SIDEBAR, fg=TX_SIDEBAR2,
                 font=f(9)).pack(anchor="w")

        self._divider()

        # ── Stats ─────────────────────────────────────────────────
        stats_frame = tk.Frame(self, bg=BG_SIDEBAR)
        stats_frame.pack(fill="x", padx=14, pady=(0, 10))

        self._make_stat(stats_frame, "Einträge",    "—", AC_BLUE,   "entries")
        self._make_stat(stats_frame, "Kategorien",  "—", AC_PURPLE, "categories")
        self._make_stat(stats_frame, "Gefährdet",   "—", AC_ORANGE, "endangered")

        self._divider()

        # ── Kategorien (dynamisch) ────────────────────────────────
        tk.Label(self, text="KATEGORIEN",
                 bg=BG_SIDEBAR, fg=TX_SIDEBAR2,
                 font=f(8, bold=True)).pack(anchor="w", padx=18, pady=(8, 4))

        self._cat_frame = tk.Frame(self, bg=BG_SIDEBAR)
        self._cat_frame.pack(fill="x")

        # Default-Kategorien (werden ggf. überschrieben)
        default_cats = [
            ("🐸", "Amphibien"),
            ("🦁", "Säugetiere"),
            ("🐟", "Fische"),
            ("🦅", "Vögel"),
            ("🦎", "Reptilien"),
        ]
        self.set_categories(default_cats)

        self._divider()

        # ── Schnellsuche ──────────────────────────────────────────
        tk.Label(self, text="SCHNELLSUCHE",
                 bg=BG_SIDEBAR, fg=TX_SIDEBAR2,
                 font=f(8, bold=True)).pack(anchor="w", padx=18, pady=(8, 4))

        quick = [
            ("Alle anzeigen",          "Zeige alle Einträge"),
            ("Gefährdete Arten",       "Welche Tiere sind gefährdet?"),
            ("Schwerste Tiere",        "Sortiere nach Gewicht absteigend"),
            ("Längste Lebensdauer",    "Welches Tier lebt am längsten?"),
        ]
        for label, query in quick:
            self._quick_btn(label, query)

        # ── Footer ────────────────────────────────────────────────
        footer = tk.Frame(self, bg=BG_SIDEBAR)
        footer.pack(side="bottom", fill="x", padx=18, pady=14)
        tk.Frame(footer, bg="#2E2E4A", height=1).pack(fill="x", pady=(0, 8))
        tk.Label(footer, text="Demo v0.1  ·  Keine echte DB",
                 bg=BG_SIDEBAR, fg=TX_SIDEBAR2,
                 font=f(8)).pack(anchor="w")

    # ── public API ────────────────────────────────────────────────

    def set_categories(self, cats):
        """cats: list of (icon:str, name:str)"""
        for w in self._cat_frame.winfo_children():
            w.destroy()
        for icon, name in cats:
            self._cat_btn(icon, name)

    def set_stats(self, entries=None, categories=None, endangered=None):
        if entries    is not None: self._stat_labels["entries"].config(text=str(entries))
        if categories is not None: self._stat_labels["categories"].config(text=str(categories))
        if endangered is not None: self._stat_labels["endangered"].config(text=str(endangered))

    # ── private helpers ───────────────────────────────────────────

    def _divider(self):
        tk.Frame(self, bg="#2A2A42", height=1).pack(
            fill="x", padx=14, pady=10)

    def _make_stat(self, parent, label, value, color, key):
        card = tk.Frame(parent, bg="#232340", pady=6)
        card.pack(fill="x", pady=3)
        val_lbl = tk.Label(card, text=value,
                           bg="#232340", fg=color,
                           font=f(20, bold=True))
        val_lbl.pack(side="left", padx=12)
        tk.Label(card, text=label,
                 bg="#232340", fg=TX_SIDEBAR2,
                 font=f(10)).pack(side="left")
        self._stat_labels[key] = val_lbl

    def _cat_btn(self, icon, name):
        row = tk.Frame(self._cat_frame, bg=BG_SIDEBAR, cursor="hand2")
        row.pack(fill="x", padx=10, pady=2)
        inner = tk.Frame(row, bg=BG_SIDEBAR)
        inner.pack(fill="x", padx=4, pady=4)
        tk.Label(inner, text=icon, bg=BG_SIDEBAR,
                 font=f(14), width=2).pack(side="left")
        lbl = tk.Label(inner, text=name,
                       bg=BG_SIDEBAR, fg=TX_SIDEBAR,
                       font=f(11), anchor="w")
        lbl.pack(side="left", padx=6)

        widgets = [row, inner, lbl]
        for w in widgets:
            w.bind("<Button-1>",
                   lambda e, n=name: self._on_query(f"Zeige alle {n}"))
            w.bind("<Enter>",
                   lambda e, ws=widgets: [x.config(bg=BG_SIDEBAR_HOV) for x in ws])
            w.bind("<Leave>",
                   lambda e, ws=widgets: [x.config(bg=BG_SIDEBAR) for x in ws])

    def _quick_btn(self, label, query):
        btn = tk.Label(self, text=f"  › {label}",
                       bg=BG_SIDEBAR, fg=TX_SIDEBAR,
                       font=f(10), anchor="w", cursor="hand2")
        btn.pack(fill="x", padx=12, pady=2)
        btn.bind("<Button-1>", lambda e: self._on_query(query))
        btn.bind("<Enter>",    lambda e: btn.config(bg=BG_SIDEBAR_HOV))
        btn.bind("<Leave>",    lambda e: btn.config(bg=BG_SIDEBAR))


# ─────────────────────────────────────────────────────────────────
#  CHAT PANEL
# ─────────────────────────────────────────────────────────────────
class ChatPanel(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=BG_CHAT, **kw)
        self._build()

    def _build(self):
        vsb = ttk.Scrollbar(self, orient="vertical")
        vsb.pack(side="right", fill="y")

        self._cv = tk.Canvas(self, bg=BG_CHAT, highlightthickness=0,
                             yscrollcommand=vsb.set)
        self._cv.pack(fill="both", expand=True)
        vsb.config(command=self._cv.yview)

        self._inner = tk.Frame(self._cv, bg=BG_CHAT)
        self._win   = self._cv.create_window((0, 0), window=self._inner,
                                              anchor="nw")

        self._inner.bind("<Configure>",
            lambda e: self._cv.configure(
                scrollregion=self._cv.bbox("all")))
        self._cv.bind("<Configure>",
            lambda e: self._cv.itemconfig(self._win, width=e.width))
        self._cv.bind_all("<MouseWheel>",
            lambda e: self._cv.yview_scroll(int(-1*(e.delta/120)), "units"))

    # ── public API ────────────────────────────────────────────────

    def add_message(self, role: str, text: str, ts: str = ""):
        """role: 'user' | 'bot'"""
        is_user = role == "user"
        outer = tk.Frame(self._inner, bg=BG_CHAT)
        outer.pack(fill="x", padx=16, pady=(4, 6))

        if is_user:
            wrapper = tk.Frame(outer, bg=BG_CHAT)
            wrapper.pack(anchor="e")
            bg, fg, wrap_side = BUB_USER, BUB_USER_T, "e"
        else:
            row = tk.Frame(outer, bg=BG_CHAT)
            row.pack(anchor="w", fill="x")

            av = tk.Canvas(row, width=28, height=28,
                           bg=BG_CHAT, highlightthickness=0)
            av.pack(side="left", anchor="n", padx=(0, 8), pady=2)
            av.create_oval(1, 1, 27, 27, fill=AC_BLUE, outline="")
            av.create_text(14, 14, text="AI", fill="white",
                           font=f(8, bold=True))

            wrapper = tk.Frame(row, bg=BG_CHAT)
            wrapper.pack(side="left", anchor="w")
            bg, fg, wrap_side = BUB_BOT, BUB_BOT_T, "w"

        tk.Label(wrapper, text=text,
                 bg=bg, fg=fg, font=f(12),
                 wraplength=380, justify="left",
                 padx=14, pady=10).pack()

        if ts:
            tk.Label(outer, text=ts,
                     bg=BG_CHAT, fg=TX_SECONDARY,
                     font=f(9)).pack(anchor=wrap_side, padx=6)

        self._scroll_bottom()

    def add_typing(self):
        f_outer = tk.Frame(self._inner, bg=BG_CHAT)
        f_outer.pack(fill="x", padx=16, pady=4, anchor="w")
        lbl = tk.Label(f_outer, text="● ● ●",
                       bg=BUB_BOT, fg=TX_SECONDARY,
                       font=f(11), padx=14, pady=8)
        lbl.pack(anchor="w")
        self._scroll_bottom()
        return f_outer

    def remove(self, widget):
        widget.destroy()

    def clear(self):
        for w in self._inner.winfo_children():
            w.destroy()

    def _scroll_bottom(self):
        self._cv.update_idletasks()
        self._cv.yview_moveto(1.0)


# ─────────────────────────────────────────────────────────────────
#  RESULTS TABLE
# ─────────────────────────────────────────────────────────────────
class ResultsTable(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=BG_MAIN, **kw)
        self._build_style()
        self._tv       = None
        self._sql_lbl  = None
        self._count_lbl = None
        self._container = None
        self._build()

    def _build_style(self):
        s = ttk.Style()
        s.configure("KB.Treeview",
                    background=BG_CARD,
                    foreground=TX_PRIMARY,
                    rowheight=34,
                    font=f(11),
                    borderwidth=0,
                    relief="flat")
        s.configure("KB.Treeview.Heading",
                    background=BG_TABLE_HEAD,
                    foreground=TX_SECONDARY,
                    font=f(10, bold=True),
                    relief="flat",
                    padding=(8, 6))
        s.map("KB.Treeview",
              background=[("selected", "#D4EAFF")],
              foreground=[("selected", TX_PRIMARY)])
        s.layout("KB.Treeview",
                 [("KB.Treeview.treearea", {"sticky": "nswe"})])

    def _build(self):
        # info bar
        bar = tk.Frame(self, bg=BG_MAIN)
        bar.pack(fill="x", pady=(0, 6))

        self._count_lbl = tk.Label(bar, text="",
                                   bg=BG_MAIN, fg=TX_SECONDARY,
                                   font=f(11))
        self._count_lbl.pack(side="left")

        # SQL pill
        self._sql_pill = tk.Frame(self, bg="#EBEBF5", pady=0)
        self._sql_var  = tk.StringVar()
        self._sql_inner_lbl = None  # built on demand

        # table container
        self._container = tk.Frame(self, bg=BG_MAIN)
        self._container.pack(fill="both", expand=True)

        self._show_placeholder()

    def _show_placeholder(self):
        for w in self._container.winfo_children():
            w.destroy()
        tk.Label(self._container,
                 text="Stellen Sie eine Frage, um Ergebnisse zu sehen.",
                 bg=BG_MAIN, fg=TX_SECONDARY,
                 font=f(13)).pack(expand=True)
        self._count_lbl.config(text="")
        self._sql_pill.pack_forget()

    # ── public API ────────────────────────────────────────────────

    def display(self, rows: list[dict], cols: list[str] | None = None,
                sql: str | None = None):
        """
        rows : list of dicts
        cols : column keys/headers (if None, inferred from rows[0])
        sql  : optional SQL string to display
        """
        for w in self._container.winfo_children():
            w.destroy()

        if not rows:
            tk.Label(self._container, text="Keine Ergebnisse.",
                     bg=BG_MAIN, fg=TX_SECONDARY,
                     font=f(13)).pack(expand=True)
            self._count_lbl.config(text="")
            self._sql_pill.pack_forget()
            return

        cols = cols or list(rows[0].keys())
        self._count_lbl.config(
            text=f"{len(rows)} Ergebnis{'se' if len(rows) != 1 else ''}")

        # SQL pill
        self._sql_pill.pack_forget()
        if sql:
            for w in self._sql_pill.winfo_children():
                w.destroy()
            tk.Label(self._sql_pill, text=" SQL ",
                     bg="#EBEBF5", fg=TX_SECONDARY,
                     font=fm(9, bold=True)).pack(side="left", pady=5)
            tk.Label(self._sql_pill, text=sql,
                     bg="#EBEBF5", fg="#5E5CE6",
                     font=fm(9)).pack(side="left", padx=(0, 10), pady=5)
            self._sql_pill.pack(fill="x", pady=(0, 8))

        # treeview
        vsb = ttk.Scrollbar(self._container, orient="vertical")
        vsb.pack(side="right", fill="y")
        hsb = ttk.Scrollbar(self._container, orient="horizontal")
        hsb.pack(side="bottom", fill="x")

        tv = ttk.Treeview(self._container, columns=cols,
                          show="headings", style="KB.Treeview",
                          yscrollcommand=vsb.set,
                          xscrollcommand=hsb.set)
        vsb.config(command=tv.yview)
        hsb.config(command=tv.xview)
        tv.pack(fill="both", expand=True)

        tv.tag_configure("even", background=BG_CARD)
        tv.tag_configure("odd",  background=BG_TABLE_ALT)
        tv.tag_configure("warn", foreground=AC_RED)

        col_w = max(120, 680 // max(len(cols), 1))
        for c in cols:
            tv.heading(c, text=c)
            tv.column(c, width=col_w, anchor="w")

        for i, row in enumerate(rows):
            vals  = [row.get(c, "") for c in cols]
            tags  = ["even" if i % 2 == 0 else "odd"]
            if any("⚠" in str(v) for v in vals):
                tags.append("warn")
            tv.insert("", "end", values=vals, tags=tags)

        self._tv = tv


# ─────────────────────────────────────────────────────────────────
#  INPUT BAR
# ─────────────────────────────────────────────────────────────────
_PLACEHOLDER = "Stellen Sie eine Frage über die Wissensdatenbank …"

class InputBar(tk.Frame):
    def __init__(self, parent, on_send, **kw):
        super().__init__(parent, bg=BG_MAIN, **kw)
        self._on_send = on_send
        self._ph_active = True
        self._build()

    def _build(self):
        border = tk.Frame(self, bg=BORDER, bd=1)
        border.pack(fill="x", padx=18, pady=(8, 4))

        inner = tk.Frame(border, bg=BG_INPUT)
        inner.pack(fill="x")

        self._txt = tk.Text(inner, height=2,
                            bg=BG_INPUT, fg="#AEAEB2",
                            font=f(12), relief="flat",
                            bd=0, padx=12, pady=10,
                            wrap="word",
                            insertbackground=AC_BLUE)
        self._txt.pack(side="left", fill="both", expand=True)
        self._txt.insert("1.0", _PLACEHOLDER)
        self._txt.bind("<FocusIn>",   self._on_focus_in)
        self._txt.bind("<FocusOut>",  self._on_focus_out)
        self._txt.bind("<Return>",    self._on_return)

        # send button (circle with arrow)
        btn_canvas = tk.Canvas(inner, width=36, height=36,
                               bg=BG_INPUT, highlightthickness=0,
                               cursor="hand2")
        btn_canvas.pack(side="right", padx=8, pady=6)
        self._btn_cv = btn_canvas
        self._draw_send_btn(AC_BLUE)
        btn_canvas.bind("<Button-1>", lambda e: self._fire())
        btn_canvas.bind("<Enter>",
            lambda e: self._draw_send_btn("#0077ED"))
        btn_canvas.bind("<Leave>",
            lambda e: self._draw_send_btn(AC_BLUE))

        tk.Label(self, text="Return senden  ·  Shift+Return neue Zeile",
                 bg=BG_MAIN, fg=TX_SECONDARY,
                 font=f(9)).pack(pady=(0, 6))

    def _draw_send_btn(self, color):
        c = self._btn_cv
        c.delete("all")
        c.create_oval(0, 0, 36, 36, fill=color, outline="")
        c.create_text(18, 18, text="↑", fill="white",
                      font=f(16, bold=True))

    def _on_focus_in(self, _):
        if self._ph_active:
            self._txt.delete("1.0", "end")
            self._txt.config(fg=TX_PRIMARY)
            self._ph_active = False

    def _on_focus_out(self, _):
        if not self._txt.get("1.0", "end-1c").strip():
            self._txt.insert("1.0", _PLACEHOLDER)
            self._txt.config(fg="#AEAEB2")
            self._ph_active = True

    def _on_return(self, e):
        if not (e.state & 0x1):
            self._fire()
            return "break"

    def _fire(self):
        t = self._txt.get("1.0", "end-1c").strip()
        if t and not self._ph_active:
            self._txt.delete("1.0", "end")
            self._on_focus_out(None)
            self._on_send(t)

    def set_enabled(self, enabled: bool):
        self._txt.config(state="normal" if enabled else "disabled")
        self._draw_send_btn(AC_BLUE if enabled else BORDER)
        self._btn_cv.config(cursor="hand2" if enabled else "arrow")
        if enabled:
            self._btn_cv.bind("<Button-1>", lambda e: self._fire())
        else:
            self._btn_cv.unbind("<Button-1>")


# ─────────────────────────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────────────────────────
class KnowledgeBaseApp(tk.Tk):
    """
    ═══════════════════════════════════════════════
    PUBLIC SCHNITTSTELLEN für externe Klassen:

      app.set_query_handler(fn)
          fn(text:str) -> None
          Überschreibt den Demo-Handler.
          fn wird in einem Thread aufgerufen und soll
          am Ende app.push_result(...) aufrufen.

      app.push_result(rows, cols=None, sql=None, summary=None)
          rows    : list[dict]
          cols    : list[str] | None
          sql     : str | None
          summary : str | None  (bot-Antwort)

      app.add_bot_message(text: str)
          Fügt eine Bot-Nachricht zum Chat hinzu.

      app.set_sidebar_stats(entries, categories, endangered)
          Aktualisiert die Sidebar-Statistiken.

      app.set_categories(cats: list[tuple[str,str]])
          cats: [(icon, name), ...]
    ═══════════════════════════════════════════════
    """

    def __init__(self):
        super().__init__()
        self._query_handler = None   # externe Logik; None → Demo
        self._build_window()
        self._build_titlebar()
        self._build_body()
        self._welcome()

        # Demo: Sidebar-Stats setzen
        self.set_sidebar_stats(
            entries=len(DEMO_ROWS),
            categories=5,
            endangered=4,
        )

    # ── window setup ─────────────────────────────────────────────

    def _build_window(self):
        self.title("KnowledgeBase AI")
        self.geometry("1240x800")
        self.minsize(900, 580)
        self.configure(bg=BG_MAIN)

    def _build_titlebar(self):
        tb = tk.Frame(self, bg=TITLEBAR, height=40)
        tb.pack(fill="x")
        tb.pack_propagate(False)

        # traffic lights
        lights = tk.Frame(tb, bg=TITLEBAR)
        lights.pack(side="left", padx=14, pady=10)
        for clr, action in [
            ("#FF5F57", self.destroy),
            ("#FFBD2E", self.iconify),
            ("#28C840", lambda: None),
        ]:
            cv = tk.Canvas(lights, width=14, height=14,
                           bg=TITLEBAR, highlightthickness=0,
                           cursor="hand2")
            cv.pack(side="left", padx=3)
            cv.create_oval(1, 1, 13, 13, fill=clr, outline="")
            cv.bind("<Button-1>", lambda e, a=action: a())

        tk.Label(tb, text="KnowledgeBase AI",
                 bg=TITLEBAR, fg="#3C3C3C",
                 font=f(12, bold=True)).pack(expand=True)

        new_btn = tk.Label(tb, text="＋ Neues Gespräch",
                           bg=TITLEBAR, fg=AC_BLUE,
                           font=f(11), cursor="hand2", padx=14)
        new_btn.pack(side="right", pady=8)
        new_btn.bind("<Button-1>", lambda e: self._new_chat())

    def _build_body(self):
        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True)

        # sidebar
        self._sidebar = Sidebar(body,
                                on_quick_query=self._handle_query)
        self._sidebar.pack(side="left", fill="y")
        tk.Frame(body, bg=BORDER, width=1).pack(side="left", fill="y")

        # right side
        right = tk.Frame(body, bg=BG_MAIN)
        right.pack(side="left", fill="both", expand=True)

        # ── chat pane (fixed width) ───────────────────────────────
        chat_pane = tk.Frame(right, bg=BG_CHAT, width=420)
        chat_pane.pack(side="left", fill="both")
        chat_pane.pack_propagate(False)

        pane_hdr = tk.Frame(chat_pane, bg=BG_CHAT)
        pane_hdr.pack(fill="x", padx=16, pady=(12, 6))
        tk.Label(pane_hdr, text="Konversation",
                 bg=BG_CHAT, fg=TX_PRIMARY,
                 font=f(13, bold=True)).pack(side="left")
        self._status_cv = tk.Canvas(pane_hdr, width=10, height=10,
                                    bg=BG_CHAT, highlightthickness=0)
        self._status_cv.pack(side="left", padx=8)
        self._set_status("idle")

        tk.Frame(chat_pane, bg=BORDER, height=1).pack(fill="x")

        self._chat = ChatPanel(chat_pane)
        self._chat.pack(fill="both", expand=True)

        tk.Frame(chat_pane, bg=BORDER, height=1).pack(fill="x")
        self._input = InputBar(chat_pane, on_send=self._handle_query)
        self._input.pack(fill="x")

        # ── results pane ─────────────────────────────────────────
        tk.Frame(right, bg=BORDER, width=1).pack(side="left", fill="y")

        res_pane = tk.Frame(right, bg=BG_MAIN)
        res_pane.pack(side="left", fill="both", expand=True)

        res_hdr = tk.Frame(res_pane, bg=BG_MAIN)
        res_hdr.pack(fill="x", padx=20, pady=(12, 6))
        tk.Label(res_hdr, text="Ergebnisse",
                 bg=BG_MAIN, fg=TX_PRIMARY,
                 font=f(13, bold=True)).pack(side="left")
        tk.Frame(res_pane, bg=BORDER, height=1).pack(fill="x", padx=20)

        self._table = ResultsTable(res_pane)
        self._table.pack(fill="both", expand=True, padx=20, pady=12)

    # ── welcome ───────────────────────────────────────────────────

    def _welcome(self):
        self._chat.add_message("bot",
            "Willkommen! 👋  Ich übersetze Ihre Fragen in SQL-Abfragen "
            "und zeige Ihnen die Ergebnisse direkt an.\n\n"
            "Probieren Sie z. B.:\n"
            "• \"Zeige mir alle gefährdeten Tiere\"\n"
            "• \"Was ist ein Weißer Hai?\"\n"
            "• \"Sortiere nach Gewicht\"",
            ts=datetime.now().strftime("%H:%M"))

    # ── core flow ─────────────────────────────────────────────────

    def _handle_query(self, text: str):
        ts = datetime.now().strftime("%H:%M")
        self._chat.add_message("user", text, ts)
        self._input.set_enabled(False)
        self._set_status("thinking")

        typing = self._chat.add_typing()

        def worker():
            try:
                if self._query_handler:
                    # external handler – must call self.push_result(...)
                    self._query_handler(text)
                else:
                    # built-in demo
                    reply   = _demo_respond(text)
                    low     = text.lower()
                    keyword = next(
                        (k for k in DEMO_RESPONSES if k in low), "alle")
                    if keyword == "gefährdet":
                        rows = [r for r in DEMO_ROWS
                                if "⚠" in r.get("Gefährdet", "")]
                    else:
                        rows = DEMO_ROWS

                    sql = (f"SELECT * FROM animals "
                           f"WHERE LOWER(name) LIKE '%{keyword}%' "
                           if keyword not in ("alle", "gefährdet")
                           else "SELECT * FROM animals")
                    self.after(0, lambda r=reply, rw=rows, s=sql, t=typing:
                               self._show_result(r, rw, DEMO_COLS, s, t))
            except Exception as ex:
                self.after(0, lambda e=ex, t=typing: self._show_error(e, t))

        threading.Thread(target=worker, daemon=True).start()

    def _show_result(self, summary, rows, cols, sql, typing_widget):
        self._chat.remove(typing_widget)
        ts = datetime.now().strftime("%H:%M")
        self._chat.add_message("bot", summary, ts)
        self._table.display(rows, cols, sql)
        self._input.set_enabled(True)
        self._set_status("done")

    def _show_error(self, error, typing_widget):
        self._chat.remove(typing_widget)
        self._chat.add_message("bot",
            f"Fehler: {error}", datetime.now().strftime("%H:%M"))
        self._input.set_enabled(True)
        self._set_status("error")

    def _new_chat(self):
        self._chat.clear()
        self._table._show_placeholder()
        self._set_status("idle")
        self._welcome()

    def _set_status(self, state: str):
        colors = {
            "idle":    TX_SECONDARY,
            "thinking": AC_ORANGE,
            "done":    AC_GREEN,
            "error":   AC_RED,
        }
        self._status_cv.delete("all")
        self._status_cv.create_oval(
            0, 0, 10, 10, fill=colors.get(state, TX_SECONDARY), outline="")

    # ══════════════════════════════════════════════════════════════
    #  PUBLIC API  (für externe Service-Klassen)
    # ══════════════════════════════════════════════════════════════

    def set_query_handler(self, fn):
        """
        Registriert einen externen Query-Handler.
        fn(text: str) -> None
        fn läuft in einem Hintergrundthread und soll
        am Ende self.push_result(...) aufrufen.
        """
        self._query_handler = fn

    def push_result(self, rows: list,
                    cols: list | None = None,
                    sql:  str  | None = None,
                    summary: str | None = None):
        """
        Wird vom externen Query-Handler aufgerufen.
        Thread-sicher über after().
        """
        def _do():
            if summary:
                self._chat.add_message(
                    "bot", summary, datetime.now().strftime("%H:%M"))
            self._table.display(rows, cols, sql)
            self._input.set_enabled(True)
            self._set_status("done")

        self.after(0, _do)

    def add_bot_message(self, text: str):
        """Fügt eine Bot-Nachricht direkt in den Chat ein."""
        self.after(0, lambda: self._chat.add_message(
            "bot", text, datetime.now().strftime("%H:%M")))

    def set_sidebar_stats(self, entries: int = 0,
                          categories: int = 0,
                          endangered: int = 0):
        """Aktualisiert die drei Statistik-Kacheln in der Sidebar."""
        self.after(0, lambda: self._sidebar.set_stats(
            entries, categories, endangered))

    def set_categories(self, cats: list):
        """cats: [(icon, name), ...]"""
        self.after(0, lambda: self._sidebar.set_categories(cats))


# ─────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = KnowledgeBaseApp()
    app.mainloop()