
import tkinter as tk
from tkinter import ttk, messagebox

from data.fetcher      import fetch_historical_data, get_closing_prices, INDEX_SYMBOLS
from analysis.predictor import predict_trend
from gui.chart         import embed_chart
from gui.analysis_window import open_analysis_window

# ── Palette ──────────────────────────────────────────────────────────────────
BG       = "#0D1117"
BG2      = "#161B22"
BG3      = "#1C2333"
FG       = "#C9D1D9"
FG_DIM   = "#8B949E"
ACCENT   = "#58A6FF"
GREEN    = "#3FB950"
RED_C    = "#F85149"
YELLOW   = "#D29922"
BORDER   = "#30363D"
FONT     = ("Consolas", 10)
FONT_B   = ("Consolas", 10, "bold")
FONT_LG  = ("Consolas", 14, "bold")
FONT_XL  = ("Consolas", 22, "bold")

#central controoller of app
class Dashboard:
    """Root application controller and main window."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("NIFTY Trend Predictor  ·  Market Analysis System")
        self.root.geometry("1050x760")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)

        # State
        self._stock_df      = None
        self._closing_prices = []
        self._chart_canvas  = None

        self._build_ui()

    # ────────────────────────────────────────────────────────────────────────
    # UI construction
    # ────────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._build_control_bar()
        self._build_body()
        self._build_statusbar()

    def _build_header(self):
        hdr = tk.Frame(self.root, bg=BG2, pady=14,
                       highlightthickness=1, highlightbackground=BORDER)
        hdr.pack(fill="x")

        tk.Label(hdr, text="⬡  NIFTY TREND PREDICTOR",
                 bg=BG2, fg=ACCENT, font=FONT_XL).pack(side="left", padx=20)
        tk.Label(hdr, text="Market Analysis System  |  Tanay Sah 590023170",
                 bg=BG2, fg=FG_DIM, font=FONT).pack(side="left", padx=6)

        tk.Button(hdr, text="📊 Fundamental & Risk Analysis",
                  bg=BG3, fg=FG, font=FONT_B,
                  activebackground=ACCENT, activeforeground=BG,
                  relief="flat", cursor="hand2", padx=14, pady=6,
                  command=self._open_analysis).pack(side="right", padx=20)

    def _build_control_bar(self):
        bar = tk.Frame(self.root, bg=BG3, pady=10, padx=20,
                       highlightthickness=1, highlightbackground=BORDER)
        bar.pack(fill="x")

        tk.Label(bar, text="Select Index:", bg=BG3, fg=FG_DIM,
                 font=FONT).pack(side="left")

        self._index_var = tk.StringVar(value=list(INDEX_SYMBOLS.keys())[0])
        combo = ttk.Combobox(bar, textvariable=self._index_var,
                             values=list(INDEX_SYMBOLS.keys()),
                             state="readonly", width=14,
                             font=FONT)
        combo.pack(side="left", padx=(8, 24))

        # Style the combobox (best-effort on Tk)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
                        fieldbackground=BG3, background=BG3,
                        foreground=FG, selectbackground=ACCENT,
                        bordercolor=BORDER)

        self._btn_fetch = self._make_button(
            bar, "⬇  Fetch Data", ACCENT, self._fetch_data)
        self._btn_fetch.pack(side="left", padx=6)

        self._btn_predict = self._make_button(
            bar, "🔮  Predict Trend", GREEN, self._predict, state="disabled")
        self._btn_advanced = self._make_button(
            bar, "📊 Advanced Chart", "#F2A900", self._open_advanced_chart, state="disabled"
        )
        self._btn_advanced.pack(side="left", padx=6)
        self._btn_predict.pack(side="left", padx=6)

        self._loading_var = tk.StringVar(value="")
        tk.Label(bar, textvariable=self._loading_var,
                 bg=BG3, fg=YELLOW, font=FONT).pack(side="left", padx=14)

    def _build_body(self):
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=12)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        # Left: chart area
        left = tk.Frame(body, bg=BG2,
                        highlightthickness=1, highlightbackground=BORDER)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._chart_frame = left

        self._chart_placeholder = tk.Label(
            left,
            text="Chart will appear here\nafter fetching data",
            bg=BG2, fg=BORDER, font=("Consolas", 13),
            justify="center"
        )
        self._chart_placeholder.pack(expand=True)

        # Right: results panel
        right = tk.Frame(body, bg=BG2,
                         highlightthickness=1, highlightbackground=BORDER)
        right.grid(row=0, column=1, sticky="nsew")
        self._build_results_panel(right)

    def _build_results_panel(self, parent):
        pad = {"padx": 20, "pady": 6, "anchor": "w"}

        # ── Section: Market Snapshotx ─────────────────────────────────────────
        tk.Label(parent, text="MARKET SNAPSHOT",
                 bg=BG2, fg=ACCENT, font=FONT_LG, anchor="w").pack(
            fill="x", padx=20, pady=(20, 2))
        tk.Frame(parent, bg=ACCENT, height=1).pack(fill="x", padx=20, pady=(0, 10))

        metrics = [
            ("Index",         "_lbl_index"),
            ("Data Points",   "_lbl_points"),
            ("Latest Close",  "_lbl_price"),
            ("5-Day SMA",     "_lbl_sma"),
            ("Date Range",    "_lbl_range"),
        ]
        self._metric_vars = {}
        for label, attr in metrics:
            row = tk.Frame(parent, bg=BG3,
                           highlightthickness=1, highlightbackground=BORDER)
            row.pack(fill="x", padx=20, pady=2)
            tk.Label(row, text=label, bg=BG3, fg=FG_DIM,
                     font=FONT, width=16, anchor="w").pack(side="left", padx=10, pady=6)
            var = tk.StringVar(value="—")
            lbl = tk.Label(row, textvariable=var, bg=BG3, fg=FG,
                           font=FONT_B, anchor="w")
            lbl.pack(side="left")
            setattr(self, attr, lbl)
            self._metric_vars[attr] = var

        # ── Section: Prediction ──────────────────────────────────────────────
        tk.Label(parent, text="TREND PREDICTION",
                 bg=BG2, fg=GREEN, font=FONT_LG, anchor="w").pack(
            fill="x", padx=20, pady=(22, 2))
        tk.Frame(parent, bg=GREEN, height=1).pack(fill="x", padx=20, pady=(0, 10))

        # Big trend badge
        self._trend_var = tk.StringVar(value="—")
        self._trend_lbl = tk.Label(parent, textvariable=self._trend_var,
                                   bg=BG2, fg=FG_DIM, font=("Consolas", 42, "bold"),
                                   anchor="center")
        self._trend_lbl.pack(fill="x", padx=20, pady=4)

        # Confidence bar
        conf_row = tk.Frame(parent, bg=BG2)
        conf_row.pack(fill="x", padx=20, pady=4)
        tk.Label(conf_row, text="Confidence:", bg=BG2, fg=FG_DIM,
                 font=FONT).pack(side="left")
        self._conf_var = tk.StringVar(value="—")
        tk.Label(conf_row, textvariable=self._conf_var, bg=BG2,
                 fg=YELLOW, font=FONT_B).pack(side="left", padx=8)

        # Canvas progress bar for confidence
        self._conf_canvas = tk.Canvas(parent, bg=BG3, height=12,
                                      highlightthickness=0)
        self._conf_canvas.pack(fill="x", padx=20, pady=(2, 10))
        self._conf_bar_rect = None

        # Explanation text
        self._explain_var = tk.StringVar(value="Fetch data and click Predict.")
        tk.Label(parent, textvariable=self._explain_var,
                 bg=BG2, fg=FG_DIM, font=("Consolas", 9),
                 wraplength=320, justify="left").pack(
            fill="x", padx=20, pady=(4, 20))

    def _build_statusbar(self):
        self._status_var = tk.StringVar(
            value="Ready  ·  Select an index and click Fetch Data")
        bar = tk.Label(self.root, textvariable=self._status_var,
                       bg=BG3, fg=FG_DIM, font=("Consolas", 9),
                       anchor="w", padx=14, pady=4,
                       relief="flat",
                       highlightthickness=1, highlightbackground=BORDER)
        bar.pack(fill="x", side="bottom")

    # ────────────────────────────────────────────────────────────────────────
    # Helpers
    # ────────────────────────────────────────────────────────────────────────

    def _make_button(self, parent, text, color, cmd, state="normal"):
        return tk.Button(parent, text=text, bg=color, fg=BG,
                         font=FONT_B, relief="flat",
                         activebackground=FG, activeforeground=BG,
                         cursor="hand2", padx=14, pady=6,
                         command=cmd, state=state)

    def _set_status(self, msg):
        self._status_var.set(msg)
        self.root.update_idletasks()

    def _update_metric(self, attr, value, color=None):
        self._metric_vars[attr].set(value)
        lbl = getattr(self, attr)
        if color:
            lbl.configure(fg=color)

    def _draw_confidence_bar(self, pct: float, color: str):
        c = self._conf_canvas
        c.delete("all")
        w = c.winfo_width() or 300
        fill_w = max(4, int(w * pct / 100))
        c.create_rectangle(0, 0, w, 12, fill=BG3, outline="")
        c.create_rectangle(0, 0, fill_w, 12, fill=color, outline="")

    # ────────────────────────────────────────────────────────────────────────
    # Event handlers
    # ────────────────────────────────────────────────────────────────────────

    def _fetch_data(self):
        index_name = self._index_var.get()
        self._loading_var.set("⏳ Fetching…")
        self._set_status(f"Connecting to Yahoo Finance for {index_name}…")
        self._btn_fetch.config(state="disabled")
        self.root.update()

        try:
            df = fetch_historical_data(index_name)
            self._stock_df       = df
            self._closing_prices = get_closing_prices(df)

            # Update snapshot
            self._update_metric("_lbl_index",  index_name, ACCENT)
            self._update_metric("_lbl_points", str(len(df)))
            self._update_metric("_lbl_price",
                                f"₹{self._closing_prices[-1]:,.2f}", GREEN)
            date_range = (
                f"{df.index[0].strftime('%d %b')} → "
                f"{df.index[-1].strftime('%d %b %Y')}"
            )
            self._update_metric("_lbl_range", date_range)
            self._update_metric("_lbl_sma", "—")

            # Draw chart
            self._refresh_chart(df, index_name)

            self._btn_predict.config(state="normal")
            self._btn_advanced.config(state="normal")
            self._loading_var.set("✅ Data loaded")
            self._set_status(
                f"Loaded {len(df)} days of data for {index_name}  ·  "
                "Click 'Predict Trend' to run analysis."
            )
        except (ValueError, ConnectionError) as exc:
            messagebox.showerror("Data Error", str(exc))
            self._loading_var.set("❌ Failed")
            self._set_status("Data fetch failed — check connection or selection.")
        finally:
            self._btn_fetch.config(state="normal")

    def _predict(self):
        if not self._closing_prices:
            messagebox.showwarning("No Data", "Please fetch data first.")
            return

        try:
            result = predict_trend(self._closing_prices, window=5)
        except ValueError as exc:
            messagebox.showerror("Prediction Error", str(exc))
            return

        cp = result["current_price"]
        ma = result["moving_avg"]
        tr = result["trend"]
        conf = result["confidence_pct"]
        rsi = result["rsi"]
        if rsi < 30:
            rsi_text = "Oversold (Buy Signal)"
        elif rsi > 70:
            rsi_text = "Overbought (Sell Signal)"
        else:
            rsi_text = "Neutral"
        sig = result["signal"]
        acc = result["accuracy"]

        # Update SMA
        self._update_metric("_lbl_sma", f"₹{ma:,.2f}")

        # Trend display
        color = GREEN if tr == "UP" else RED_C
        self._trend_var.set(f"{sig}")
        self._trend_lbl.configure(fg=color)

        self._conf_var.set(
            f"{conf:.2f}% | RSI: {rsi:.2f} ({rsi_text}) | Accuracy: {acc:.2f}%"
        )

        self.root.update_idletasks()
        self._draw_confidence_bar(conf, color)

        self._explain_var.set(
            f"Price ₹{cp:,.2f} vs SMA ₹{ma:,.2f}. "
            f"RSI = {rsi:.2f}. "
            f"Combined signal → {sig}. "
            f"SMA shows trend, RSI shows momentum strength."
        )

        self._set_status(
            f"{sig} | Confidence: {conf:.2f}% | RSI: {rsi:.2f} | Accuracy: {acc:.2f}%"
)

    def _open_analysis(self):
        if not self._closing_prices:
            messagebox.showwarning("No Data", "Run prediction first.")
            return

        # Get latest prediction
        result = predict_trend(self._closing_prices, window=5)

        from gui.analysis_window import open_analysis_window
        open_analysis_window(
            self.root,
            result["trend"],
            result["rsi"],
            result["confidence_pct"],
            result["signal"]
        )
    def _refresh_chart(self, df, index_name):
        # Destroy old chart
        if self._chart_canvas is not None:
            self._chart_canvas.get_tk_widget().destroy()
            self._chart_canvas = None

        if self._chart_placeholder.winfo_exists():
            self._chart_placeholder.pack_forget()

        from gui.chart import embed_chart
        self._chart_canvas = embed_chart(self._chart_frame, df, index_name)

    def _open_advanced_chart(self):
        if self._stock_df is None:
            messagebox.showwarning("No Data", "Please fetch data first.")
            return

        from gui.chart import show_advanced_chart
        show_advanced_chart(self._stock_df, self._index_var.get())
    # ────────────────────────────────────────────────────────────────────────
    # Entry point
    # ────────────────────────────────────────────────────────────────────────

    def run(self):
        self.root.mainloop()
