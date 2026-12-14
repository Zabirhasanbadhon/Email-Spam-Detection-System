"""Email Spam Detection System - Tkinter desktop app.  Run:  python main.py"""
import csv
import json
import os
import random
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, scrolledtext, ttk

import joblib
from PIL import Image, ImageTk

import train_model
from config import (ASSETS_DIR, COLORS as C, HISTORY_PATH, METRICS_PATH,
                    MODEL_PATH, VECTORIZER_PATH, clean_text)
from make_assets import ensure_assets

F = "Segoe UI"
SAMPLES = [
    "CONGRATULATIONS! You have won a $1000 gift card. Click http://claim-prize.example now to claim your FREE reward. Reply STOP to opt out.",
    "Hi Sarah, are we still meeting tomorrow at 10am to go over the project report? Let me know if you need to reschedule.",
    "URGENT: Your account has been suspended. Verify your details immediately at www.secure-login.example or lose access. Win cash prizes!",
    "Hey, can you pick up some milk on your way home? Dinner will be ready at 7. Thanks!",
]


def darken(hex_color, k=0.85):
    h = hex_color.lstrip("#")
    return "#%02x%02x%02x" % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))


def button(parent, text, cmd, bg=C["primary"], fg="white"):
    b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, activebackground=darken(bg),
                  activeforeground=fg, relief="flat", bd=0, font=(F, 10, "bold"),
                  padx=18, pady=9, cursor="hand2")
    b.bind("<Enter>", lambda e: b.config(bg=darken(bg)))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b


def card(parent):
    return tk.Frame(parent, bg=C["card"], highlightbackground=C["border"], highlightthickness=1)


def pct(v):
    return "N/A" if v is None else f"{v * 100:.2f}%"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Email Spam Detection System")
        self.geometry("1200x760")
        self.minsize(1000, 660)
        self.configure(bg=C["bg"])
        ensure_assets()
        self.img = {}
        self.load_images()
        self.model = self.vectorizer = None
        self.metrics = {}
        self.sample_idx = 0
        self.load_artifacts()
        self.setup_style()
        self.build_layout()
        self.load_history()
        self.show_page("Dashboard")

    # ------------------------------------------------------------ setup
    def load_images(self):
        for f in os.listdir(ASSETS_DIR):
            if f.endswith(".png") and f != "background.png":
                self.img[f[:-4]] = ImageTk.PhotoImage(Image.open(os.path.join(ASSETS_DIR, f)))
        logo = Image.open(os.path.join(ASSETS_DIR, "logo.png"))
        self.img["logo_small"] = ImageTk.PhotoImage(logo.resize((44, 44), Image.LANCZOS))
        self.img["spam_big"] = ImageTk.PhotoImage(
            Image.open(os.path.join(ASSETS_DIR, "spam_icon.png")).resize((64, 64), Image.LANCZOS))
        self.img["ham_big"] = ImageTk.PhotoImage(
            Image.open(os.path.join(ASSETS_DIR, "ham_icon.png")).resize((64, 64), Image.LANCZOS))
        self.img["spam_small"] = ImageTk.PhotoImage(
            Image.open(os.path.join(ASSETS_DIR, "spam_icon.png")).resize((40, 40), Image.LANCZOS))
        self.img["ham_small"] = ImageTk.PhotoImage(
            Image.open(os.path.join(ASSETS_DIR, "ham_icon.png")).resize((40, 40), Image.LANCZOS))
        self.img["records_small"] = ImageTk.PhotoImage(
            Image.open(os.path.join(ASSETS_DIR, "records_icon.png")).resize((40, 40), Image.LANCZOS))
        self.img["accuracy_small"] = ImageTk.PhotoImage(
            Image.open(os.path.join(ASSETS_DIR, "accuracy_icon.png")).resize((40, 40), Image.LANCZOS))

    def load_artifacts(self):
        """Load saved model/vectorizer; offer to train if they don't exist."""
        if not (os.path.isfile(MODEL_PATH) and os.path.isfile(VECTORIZER_PATH)):
            if messagebox.askyesno("Model not found",
                                   "No trained model was found.\nTrain it now from the dataset?"):
                try:
                    self.config(cursor="watch")
                    self.update()
                    train_model.train(progress=lambda m: None)
                except Exception as exc:
                    messagebox.showerror("Training failed", str(exc))
                finally:
                    self.config(cursor="")
        try:
            self.model = joblib.load(MODEL_PATH)
            self.vectorizer = joblib.load(VECTORIZER_PATH)
            with open(METRICS_PATH, encoding="utf-8") as f:
                self.metrics = json.load(f)
        except Exception as exc:
            self.model = self.vectorizer = None
            messagebox.showerror("Model unavailable",
                                 f"Could not load the model:\n{exc}\n\nRun train_model.py first.")

    def setup_style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview", rowheight=28, font=(F, 10), background="white",
                    fieldbackground="white", foreground=C["text"], borderwidth=0)
        s.configure("Treeview.Heading", font=(F, 10, "bold"), background=C["border"],
                    foreground=C["text"], relief="flat")
        s.map("Treeview", background=[("selected", C["primary"])])

    # ----------------------------------------------------------- layout
    def build_layout(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        side = tk.Frame(self, bg=C["sidebar"], width=240)
        side.grid(row=0, column=0, sticky="ns")
        side.grid_propagate(False)
        head = tk.Frame(side, bg=C["sidebar"])
        head.pack(fill="x", padx=18, pady=(24, 28))
        tk.Label(head, image=self.img["logo_small"], bg=C["sidebar"]).pack(side="left")
        tk.Label(head, text=" ZaBir HaSan\nSpam Detector", bg=C["sidebar"], fg="white",
                 font=(F, 12, "bold"), justify="left").pack(side="left")

        self.nav = {}
        for name, icon in (("Dashboard", "dashboard"), ("Predict", "predict"),
                           ("Dataset Info", "dataset"), ("Model Performance", "performance"),
                           ("History", "history")):
            b = tk.Button(side, text="  " + name, image=self.img["nav_" + icon], compound="left",
                          anchor="w", bg=C["sidebar"], fg="#CBD5E1", relief="flat", bd=0,
                          font=(F, 11), padx=20, pady=12, cursor="hand2",
                          activebackground=C["primary"], activeforeground="white",
                          command=lambda n=name: self.show_page(n))
            b.pack(fill="x", padx=10, pady=2)
            self.nav[name] = b
        tk.Label(side, text="Predictions are ML estimates,\nnot guaranteed security checks.",
                 bg=C["sidebar"], fg="#64748B", font=(F, 8)).pack(side="bottom", pady=16)

        content = tk.Frame(self, bg=C["bg"])
        content.grid(row=0, column=1, sticky="nsew")
        content.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=1)
        self.pages = {}
        builders = {"Dashboard": self.build_dashboard, "Predict": self.build_predict,
                    "Dataset Info": self.build_dataset, "Model Performance": self.build_performance,
                    "History": self.build_history}
        for name, build in builders.items():
            page = tk.Frame(content, bg=C["bg"])
            page.grid(row=0, column=0, sticky="nsew")
            page.columnconfigure(0, weight=1)
            self.pages[name] = page
            build(page)

    def show_page(self, name):
        self.pages[name].tkraise()
        for n, b in self.nav.items():
            b.config(bg=C["primary"] if n == name else C["sidebar"],
                     fg="white" if n == name else "#CBD5E1")

    def header(self, parent, title, subtitle):
        h = tk.Frame(parent, bg=C["bg"])
        h.grid(row=0, column=0, sticky="ew", padx=28, pady=(24, 12))
        tk.Label(h, text=title, bg=C["bg"], fg=C["text"], font=(F, 22, "bold")).pack(anchor="w")
        tk.Label(h, text=subtitle, bg=C["bg"], fg=C["muted"], font=(F, 10)).pack(anchor="w")

    def stat_card(self, parent, col, title, value, icon, color):
        c = card(parent)
        c.grid(row=0, column=col, sticky="nsew", padx=6)
        parent.columnconfigure(col, weight=1, uniform="stat")
        tk.Label(c, image=self.img[icon], bg="white").pack(side="left", padx=16, pady=18)
        box = tk.Frame(c, bg="white")
        box.pack(side="left", pady=14)
        tk.Label(box, text=title, bg="white", fg=C["muted"], font=(F, 10)).pack(anchor="w")
        tk.Label(box, text=value, bg="white", fg=color, font=(F, 20, "bold")).pack(anchor="w")

    # -------------------------------------------------------- dashboard
    def build_dashboard(self, p):
        st = self.metrics.get("stats", {})
        self.header(p, "Dashboard", "Overview of the dataset and trained model")
        row = tk.Frame(p, bg=C["bg"])
        row.grid(row=1, column=0, sticky="ew", padx=22)
        fmt = lambda k: f"{st[k]:,}" if k in st else "N/A"
        self.stat_card(row, 0, "Total Records", fmt("total"), "records_small", C["primary"])
        self.stat_card(row, 1, "Spam Messages", fmt("spam"), "spam_small", C["danger"])
        self.stat_card(row, 2, "Legitimate Messages", fmt("ham"), "ham_small", C["success"])
        self.stat_card(row, 3, "Model Accuracy", pct(self.metrics.get("accuracy")),
                       "accuracy_small", "#7C3AED")
        info = card(p)
        info.grid(row=2, column=0, sticky="ew", padx=28, pady=22)
        tk.Label(info, text="About this system", bg="white", fg=C["text"],
                 font=(F, 14, "bold")).pack(anchor="w", padx=20, pady=(16, 4))
        tk.Label(info, justify="left", bg="white", fg=C["muted"], font=(F, 10), wraplength=800,
                 text=f"Active model: {self.metrics.get('model_name', 'not loaded')}  |  "
                      "Features: TF-IDF (1-2 grams)\n\nThe classifier learns word patterns from a labelled "
                      "dataset. Results are estimates based on that training data and are not a "
                      "guarantee of spam detection or email security verification.").pack(
            anchor="w", padx=20, pady=(0, 16))
        button(info, "Analyze a message  \u2192", lambda: self.show_page("Predict")).pack(
            anchor="w", padx=20, pady=(0, 18))

    # ---------------------------------------------------------- predict
    def build_predict(self, p):
        p.rowconfigure(1, weight=1)
        self.header(p, "Email Spam Prediction", "Paste an email or SMS message and click Predict")
        body = tk.Frame(p, bg=C["bg"])
        body.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 20))
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)
        box = card(body)
        box.grid(row=0, column=0, sticky="nsew")
        self.input = scrolledtext.ScrolledText(box, wrap="word", font=(F, 11), relief="flat",
                                               bd=0, padx=12, pady=12, fg=C["text"])
        self.input.pack(fill="both", expand=True, padx=2, pady=2)
        bar = tk.Frame(body, bg=C["bg"])
        bar.grid(row=1, column=0, sticky="ew", pady=12)
        button(bar, "Predict", self.predict).pack(side="left")
        button(bar, "Clear", self.clear_input, "#64748B").pack(side="left", padx=8)
        button(bar, "Sample Email", self.load_sample, "#0891B2").pack(side="left")

        self.result = card(body)
        self.result.grid(row=2, column=0, sticky="ew")
        self.result_icon = tk.Label(self.result, bg="white")
        self.result_icon.pack(side="left", padx=20, pady=16)
        rb = tk.Frame(self.result, bg="white")
        rb.pack(side="left", fill="x", expand=True, pady=12)
        self.result_title = tk.Label(rb, text="No prediction yet", bg="white", fg=C["muted"],
                                     font=(F, 18, "bold"))
        self.result_title.pack(anchor="w")
        self.result_sub = tk.Label(rb, text="Enter a message above and press Predict.",
                                   bg="white", fg=C["muted"], font=(F, 10))
        self.result_sub.pack(anchor="w")
        self.prob_bar = tk.Canvas(rb, height=14, bg="#E2E8F0", highlightthickness=0)
        self.prob_bar.pack(fill="x", padx=(0, 24), pady=(8, 0))
        self.prob_val = 0.0
        self.prob_color = C["muted"]
        self.prob_bar.bind("<Configure>", lambda e: self.draw_prob())

    def draw_prob(self):
        c = self.prob_bar
        c.delete("all")
        c.create_rectangle(0, 0, int(c.winfo_width() * self.prob_val), 14,
                           fill=self.prob_color, width=0)

    def clear_input(self):
        self.input.delete("1.0", "end")

    def load_sample(self):
        self.clear_input()
        self.input.insert("1.0", SAMPLES[self.sample_idx % len(SAMPLES)])
        self.sample_idx += 1

    def predict(self):
        text = self.input.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("Empty input", "Please enter or paste a message first.")
            return
        if self.model is None or self.vectorizer is None:
            messagebox.showerror("No model", "The model is not loaded. Run train_model.py first.")
            return
        try:
            cleaned = clean_text(text)
            if not cleaned:
                messagebox.showwarning("Not enough text",
                                       "The message has no meaningful words to analyse.")
                return
            X = self.vectorizer.transform([cleaned])        # saved TF-IDF vectorizer
            pred = int(self.model.predict(X)[0])            # trained model
            prob = None
            if hasattr(self.model, "predict_proba"):
                prob = float(self.model.predict_proba(X)[0][list(self.model.classes_).index(1)])
        except Exception as exc:
            messagebox.showerror("Prediction error", f"Something went wrong:\n{exc}")
            return

        is_spam = pred == 1
        color = C["danger"] if is_spam else C["success"]
        self.result_icon.config(image=self.img["spam_big" if is_spam else "ham_big"])
        self.result_title.config(text="SPAM DETECTED" if is_spam else "NOT SPAM", fg=color)
        sub = "Prediction: Spam" if is_spam else "Prediction: Not Spam (Ham)"
        if prob is not None:
            sub += f"   |   Estimated spam probability: {prob * 100:.1f}%"
        self.result_sub.config(text=sub, fg=C["text"])
        self.prob_val, self.prob_color = (prob or 0.0), color
        self.draw_prob()
        self.add_history(text, "Spam" if is_spam else "Not Spam", prob)

    # ---------------------------------------------------------- dataset
    def build_dataset(self, p):
        p.rowconfigure(2, weight=1)
        st = self.metrics.get("stats", {})
        self.header(p, "Dataset Information", "Details of the data used to train the model")
        top = tk.Frame(p, bg=C["bg"])
        top.grid(row=1, column=0, sticky="ew", padx=28)
        top.columnconfigure(0, weight=1)
        top.columnconfigure(1, weight=1)
        info = card(top)
        info.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        rows = [("Dataset name", st.get("dataset_name", "N/A")),
                ("Total messages", f"{st['total']:,}" if st else "N/A"),
                ("Spam messages", f"{st['spam']:,}" if st else "N/A"),
                ("Ham messages", f"{st['ham']:,}" if st else "N/A"),
                ("Duplicates/missing removed", f"{st['removed']:,}" if st else "N/A")]
        for i, (k, v) in enumerate(rows):
            tk.Label(info, text=k, bg="white", fg=C["muted"], font=(F, 10)).grid(
                row=i, column=0, sticky="w", padx=18, pady=5)
            tk.Label(info, text=v, bg="white", fg=C["text"], font=(F, 10, "bold")).grid(
                row=i, column=1, sticky="w", padx=10)
        chart = card(top)
        chart.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self.dist = tk.Canvas(chart, height=170, bg="white", highlightthickness=0)
        self.dist.pack(fill="both", expand=True)
        self.dist.bind("<Configure>", lambda e: self.draw_distribution())

        wrap = card(p)
        wrap.grid(row=2, column=0, sticky="nsew", padx=28, pady=16)
        wrap.rowconfigure(0, weight=1)
        wrap.columnconfigure(0, weight=1)
        tree = ttk.Treeview(wrap, columns=("label", "text"), show="headings")
        tree.heading("label", text="Label")
        tree.heading("text", text="Message (preview)")
        tree.column("label", width=80, stretch=False)
        tree.column("text", width=700)
        sb = ttk.Scrollbar(wrap, command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        for r in self.metrics.get("preview", []):
            tree.insert("", "end", values=(r["label"], r["text"].replace("\n", " ")))

    def draw_distribution(self):
        c = self.dist
        c.delete("all")
        st = self.metrics.get("stats")
        w, h = c.winfo_width(), c.winfo_height()
        c.create_text(14, 14, text="Class distribution", anchor="w", font=(F, 11, "bold"), fill=C["text"])
        if not st:
            return
        mx = max(st["ham"], st["spam"], 1)
        for i, (name, val, col) in enumerate((("Ham", st["ham"], C["success"]),
                                              ("Spam", st["spam"], C["danger"]))):
            y = 45 + i * 55
            bw = (w - 150) * val / mx
            c.create_text(14, y + 15, text=name, anchor="w", font=(F, 10), fill=C["text"])
            c.create_rectangle(70, y, 70 + bw, y + 30, fill=col, width=0)
            c.create_text(78 + bw, y + 15, text=f"{val:,}", anchor="w", font=(F, 10, "bold"), fill=C["text"])

    # ------------------------------------------------------ performance
    def build_performance(self, p):
        p.rowconfigure(2, weight=1)
        m = self.metrics
        self.header(p, "Model Performance",
                    f"Model: {m.get('model_name', 'N/A')}  (evaluated on a 20% held-out test set)")
        row = tk.Frame(p, bg=C["bg"])
        row.grid(row=1, column=0, sticky="ew", padx=22)
        for i, (t, k, col) in enumerate((("Accuracy", "accuracy", C["primary"]),
                                         ("Precision", "precision", C["success"]),
                                         ("Recall", "recall", "#F59E0B"),
                                         ("F1-score", "f1", "#7C3AED"))):
            c = card(row)
            c.grid(row=0, column=i, sticky="nsew", padx=6)
            row.columnconfigure(i, weight=1, uniform="m")
            tk.Label(c, text=t, bg="white", fg=C["muted"], font=(F, 10)).pack(pady=(12, 0))
            tk.Label(c, text=pct(m.get(k)), bg="white", fg=col, font=(F, 18, "bold")).pack(pady=(0, 12))

        low = tk.Frame(p, bg=C["bg"])
        low.grid(row=2, column=0, sticky="nsew", padx=28, pady=16)
        low.columnconfigure(0, weight=1, uniform="l")
        low.columnconfigure(1, weight=1, uniform="l")
        low.rowconfigure(0, weight=1)
        cmc = card(low)
        cmc.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.cm = tk.Canvas(cmc, bg="white", highlightthickness=0)
        self.cm.pack(fill="both", expand=True)
        self.cm.bind("<Configure>", lambda e: self.draw_cm())
        right = tk.Frame(low, bg=C["bg"])
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
        cols = ("model", "acc", "prec", "rec", "f1")
        tree = ttk.Treeview(right, columns=cols, show="headings", height=3)
        for c_, t_, w_ in zip(cols, ("Model", "Acc", "Prec", "Recall", "F1"), (190, 60, 60, 60, 60)):
            tree.heading(c_, text=t_)
            tree.column(c_, width=w_, anchor="w" if c_ == "model" else "center")
        for r in m.get("comparison", []):
            star = "\u2605 " if r["model"] == m.get("model_name") else ""
            tree.insert("", "end", values=(star + r["model"], *(f"{r[k]*100:.1f}%" for k in
                                                              ("accuracy", "precision", "recall", "f1"))))
        tree.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        rep = scrolledtext.ScrolledText(right, font=("Consolas", 10), relief="flat", height=8,
                                        bg="white", fg=C["text"], padx=10, pady=10)
        rep.insert("1.0", "Classification Report\n\n" + m.get("report", "Not available."))
        rep.config(state="disabled")
        rep.grid(row=1, column=0, sticky="nsew")

    def draw_cm(self):
        c = self.cm
        c.delete("all")
        cm = self.metrics.get("confusion_matrix")
        w, h = c.winfo_width(), c.winfo_height()
        c.create_text(w / 2, 16, text="Confusion Matrix", font=(F, 11, "bold"), fill=C["text"])
        if not cm:
            return
        size = max(min((w - 120) / 2, (h - 90) / 2), 40)
        x0, y0 = (w - 2 * size) / 2 + 30, 60
        mx = max(max(r) for r in cm) or 1
        names = ("Not Spam", "Spam")
        for i in range(2):
            c.create_text(x0 + i * size + size / 2, y0 - 12, text=names[i], font=(F, 9), fill=C["muted"])
            c.create_text(x0 - 8, y0 + i * size + size / 2, text=names[i], anchor="e",
                          font=(F, 9), fill=C["muted"])
            for j in range(2):
                v = cm[i][j]
                good = i == j
                base = (22, 163, 74) if good else (220, 38, 38)
                t = 0.25 + 0.75 * v / mx
                col = "#%02x%02x%02x" % tuple(int(255 - (255 - b) * t) for b in base)
                c.create_rectangle(x0 + j * size, y0 + i * size, x0 + (j + 1) * size,
                                   y0 + (i + 1) * size, fill=col, outline="white", width=3)
                c.create_text(x0 + j * size + size / 2, y0 + i * size + size / 2, text=str(v),
                              font=(F, 16, "bold"), fill=C["text"])
        c.create_text(x0 + size, y0 + 2 * size + 18, text="Predicted", font=(F, 9, "bold"), fill=C["text"])
        c.create_text(14, y0 + size, text="Actual", angle=90, font=(F, 9, "bold"), fill=C["text"])

    # ---------------------------------------------------------- history
    def build_history(self, p):
        p.rowconfigure(1, weight=1)
        self.header(p, "Prediction History", "Messages analysed in this and previous sessions")
        wrap = card(p)
        wrap.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 10))
        wrap.rowconfigure(0, weight=1)
        wrap.columnconfigure(0, weight=1)
        cols = ("time", "msg", "pred", "prob")
        self.hist = ttk.Treeview(wrap, columns=cols, show="headings")
        for c_, t_, w_ in zip(cols, ("Date & Time", "Message Preview", "Prediction", "Spam Probability"),
                              (160, 520, 110, 130)):
            self.hist.heading(c_, text=t_)
            self.hist.column(c_, width=w_, stretch=(c_ == "msg"))
        self.hist.tag_configure("spam", foreground=C["danger"])
        self.hist.tag_configure("ham", foreground=C["success"])
        sb = ttk.Scrollbar(wrap, command=self.hist.yview)
        self.hist.configure(yscrollcommand=sb.set)
        self.hist.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        bar = tk.Frame(p, bg=C["bg"])
        bar.grid(row=2, column=0, sticky="w", padx=28, pady=(0, 20))
        button(bar, "Clear History", self.clear_history, C["danger"]).pack()

    def _insert_history(self, ts, msg, pred, prob):
        self.hist.insert("", 0, values=(ts, msg, pred, prob),
                         tags=("spam" if pred == "Spam" else "ham",))

    def load_history(self):
        try:
            if os.path.isfile(HISTORY_PATH):
                with open(HISTORY_PATH, newline="", encoding="utf-8") as f:
                    for r in csv.DictReader(f):
                        self._insert_history(r["datetime"], r["message_preview"],
                                             r["prediction"], r["spam_probability"])
        except Exception as exc:
            messagebox.showwarning("History", f"Could not read history file:\n{exc}")

    def add_history(self, text, pred, prob):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        preview = " ".join(text.split())[:100]
        prob_s = f"{prob * 100:.1f}%" if prob is not None else "N/A"
        self._insert_history(ts, preview, pred, prob_s)
        try:
            new = not os.path.isfile(HISTORY_PATH) or os.path.getsize(HISTORY_PATH) == 0
            with open(HISTORY_PATH, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if new:
                    w.writerow(["datetime", "message_preview", "prediction", "spam_probability"])
                w.writerow([ts, preview, pred, prob_s])
        except Exception as exc:
            messagebox.showwarning("History", f"Could not save history:\n{exc}")

    def clear_history(self):
        if not messagebox.askyesno("Clear history", "Delete all prediction history?"):
            return
        self.hist.delete(*self.hist.get_children())
        try:
            with open(HISTORY_PATH, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(["datetime", "message_preview", "prediction", "spam_probability"])
        except Exception as exc:
            messagebox.showwarning("History", f"Could not clear history file:\n{exc}")


if __name__ == "__main__":
    App().mainloop()
