# -*- coding: utf-8 -*-

#creates gui using tkinter.
import tkinter as tk
from tkinter import ttk, messagebox
#ttk = themed tkinter widgets
#message box is popup dilaogs

from analysis.financials import (
    calc_eps, calc_pe, calc_roe, calc_de, calc_peg,
    calc_risk_reward, generate_report
)

# ── UI THEME ─────────────────────────────────────────
BG = "#0D1117"
BG2 = "#161B22"
BG3 = "#1C2333"
FG = "#C9D1D9"
FG_DIM = "#8B949E"
ACCENT = "#58A6FF"
GREEN = "#3FB950"
YELLOW = "#D29922"
RED = "#F85149"
BORDER = "#30363D"

FONT = ("Consolas", 10)
FONT_LG = ("Consolas", 13, "bold")


# ── HELPERS ─────────────────────────────────────────
#create style input box.
def _style_entry(parent):
    return tk.Entry(parent, bg=BG3, fg=FG, insertbackground=FG,
                    relief="flat", bd=0, font=FONT,
                    highlightthickness=1,
                    highlightbackground=BORDER,
                    highlightcolor=ACCENT)

#creates sections -
def _section_header(parent, text):
    tk.Frame(parent, bg=ACCENT, height=2).pack(fill="x", padx=10, pady=(18, 4))
    tk.Label(parent, text=text, bg=BG2, fg=ACCENT,
             font=FONT_LG, anchor="w").pack(fill="x", padx=8)


# ── MAIN WINDOW ─────────────────────────────────────
#open new window for analyis
def open_analysis_window(master, trend, rsi, confidence, signal):
    win = tk.Toplevel(master) #this cretes new window
    win.title("Fundamental & Risk Analysis")
    win.configure(bg=BG2)
    win.geometry("800x820")

    canvas = tk.Canvas(win, bg=BG2, highlightthickness=0)
    scrollbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    content = tk.Frame(canvas, bg=BG2)
    canvas.create_window((0, 0), window=content, anchor="nw")

    content.columnconfigure(0, weight=1)
    content.columnconfigure(1, weight=1)

    left_frame = tk.Frame(content, bg=BG2, padx=20, pady=20)
    right_frame = tk.Frame(content, bg=BG2, padx=20, pady=20)

    left_frame.grid(row=0, column=0, sticky="nsew")
    right_frame.grid(row=0, column=1, sticky="nsew")

    content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    # ════════════════════════════════════════════════
    # LEFT SIDE — INPUT + RISK
    # ════════════════════════════════════════════════
    _section_header(left_frame, "📊 Fundamental Inputs")
#stores input field thorugh dictonary. acess using keys
    entries = {}
    fields = [
        ("Net Profit", "net_profit"),
        ("Shares Outstanding", "shares"),
        ("Market Price", "price"),
        ("Equity", "equity"),
        ("Debt", "debt"),
        ("Growth Rate (%)", "growth_rate"),
    ]

    for label, key in fields:
        tk.Label(left_frame, text=label, bg=BG2, fg=FG_DIM).pack(anchor="w")
        e = _style_entry(left_frame)
        e.pack(fill="x", pady=4)
        entries[key] = e

    # ── RISK ──
    _section_header(left_frame, "🛡 Risk Management")
#stop loss risk rewars
    tk.Label(left_frame, text="Buy Price", bg=BG2, fg=FG_DIM).pack(anchor="w")
    entry_buy = _style_entry(left_frame)
    entry_buy.pack(fill="x", pady=4)

    tk.Label(left_frame, text="Target Price", bg=BG2, fg=FG_DIM).pack(anchor="w")
    entry_target = _style_entry(left_frame)
    entry_target.pack(fill="x", pady=4)

    risk_box = tk.Label(
        left_frame,
        text="Risk output will appear here",
        bg=BG3,
        fg=FG,
        justify="left",
        anchor="w",
        wraplength=350,
        padx=10,
        pady=10
    )
    risk_box.pack(fill="x", padx=10, pady=10)

    # ════════════════════════════════════════════════
    # RIGHT SIDE — RESULTS + DECISION
    # ════════════════════════════════════════════════
    _section_header(right_frame, "📈 Calculated Ratios")

    result_box = tk.Label(
        right_frame,
        text="Click 'Calculate Ratios'",
        bg=BG3,
        fg=FG,
        justify="left",
        anchor="w",
        wraplength=350,
        padx=10,
        pady=10
    )
    result_box.pack(fill="x", padx=10, pady=10)

    _section_header(right_frame, "🧠 Final Decision")

    decision_box = tk.Label(
        right_frame,
        text="Generate report to see results",
        bg=BG3,
        fg=FG,
        justify="left",
        anchor="w",
        wraplength=350,
        padx=10,
        pady=10
    )
    decision_box.pack(fill="x", padx=10, pady=10)

    # ════════════════════════════════════════════════
    # LOGIC FUNCTIONS
    # ════════════════════════════════════════════════
#calling functions
    def calculate_ratios():
        try:
            eps = calc_eps(entries["net_profit"].get(), entries["shares"].get())
            pe = calc_pe(entries["price"].get(), eps)
            roe = calc_roe(entries["net_profit"].get(), entries["equity"].get())
            de = calc_de(entries["debt"].get(), entries["equity"].get())
            peg = calc_peg(pe, entries["growth_rate"].get())

            result_box.config(text=f"""
EPS: {eps:.2f}
P/E: {pe:.2f}
ROE: {roe:.2f}%
D/E: {de:.2f}
PEG: {peg:.2f}
""")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def calculate_risk():
        try:
            r = calc_risk_reward(entry_buy.get(), entry_target.get())

            risk_box.config(text=f"""
Stop Loss: {r['stop_loss']:.2f}
Risk: {r['risk']:.2f}
Reward: {r['reward']:.2f}
Ratio: 1:{1/r['ratio']:.2f}
""")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def generate_final():
        try:
            eps = float(result_box.cget("text").split()[1])
            pe = float(result_box.cget("text").split()[3])
            roe = float(result_box.cget("text").split()[5].replace("%", ""))
            de = float(result_box.cget("text").split()[7])
            buy = float(entry_buy.get())
        except:
            messagebox.showerror("Error", "Calculate ratios first")
            return

        score = sum([eps > 10, pe < 25, roe > 15, de < 1])

        report = generate_report(
            buy, confidence, trend, rsi,
            score, eps, pe, roe, de
        )

        if report["recommendation"] == "BUY":
            color = GREEN
        elif report["recommendation"] == "HOLD":
            color = YELLOW
        else:
            color = RED

        decision_box.config(
            text=f"""
Market: {report['sentiment']}
Recommendation: {report['recommendation']}

Target Price: Rs {report['target_price']:.2f}

Reasons:
{report['reasons']}

Advice:
{report['advice']}
""",
            fg=color
        )

    # ════════════════════════════════════════════════
    # BUTTONS
    # ════════════════════════════════════════════════

    tk.Button(right_frame, text="Calculate Ratios",
              bg=ACCENT, fg=BG, command=calculate_ratios).pack(pady=5)

    tk.Button(left_frame, text="Calculate Risk",
              bg=RED, fg="white", command=calculate_risk).pack(pady=5)

    tk.Button(right_frame, text="Generate Final Report",
              bg=GREEN, fg=BG, command=generate_final).pack(pady=10)