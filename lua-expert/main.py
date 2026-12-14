"""Giao diện desktop tiếng Việt: Hệ chuyên gia chẩn đoán bệnh lúa.

Tính năng:
- Hiển thị thân thiện với người dùng (ẩn các mã quy tắc kỹ thuật; có tùy chọn bật khi cần xem kỹ thuật).
- Bộ hỏi đáp linh hoạt, thanh trượt đánh giá mức độ trên ruộng (Logic mờ Mamdani),
  bước xác minh phân biệt và giải thích 3 chiều rõ ràng.
"""

import collections
import collections.abc

collections.Mapping = collections.abc.Mapping
collections.MutableMapping = collections.abc.MutableMapping
collections.Sequence = collections.abc.Sequence

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from PIL import Image, ImageOps, ImageTk

from engine import (
    SHOW_THRESHOLD,
    chan_doan,
    load_diseases,
    suggest_discriminating_questions,
)
from fuzzy import (
    FUZZY_SPECS,
    describe_fuzzy_value,
    evaluate_fuzzy,
    infer_default_fuzzy,
)
from questions import EARLY_STAGES, EXAMPLES, STEPS

ROOT = Path(__file__).resolve().parent

UI = {
    "window_title": "Hệ chuyên gia chẩn đoán bệnh lúa",
    "header_title": "Chẩn đoán bệnh cây lúa",
    "header_subtitle": "Hỗ trợ nhận diện 18 bệnh & rối loạn trên lúa · Suy luận luật kết hợp đánh giá mức độ trên ruộng",
    "intro_desc": (
        "Chọn các dấu hiệu quan sát được trên lá, thân, rễ, bông và ước lượng tình trạng ruộng. "
        "Hệ thống sẽ suy luận theo 4 bước, tính độ tin cậy (từ {threshold}% trở lên), đánh giá mức độ "
        "nghiêm trọng và giải thích rõ ràng lý do chẩn đoán."
    ),
    "intro_features_title": "Điểm nổi bật của hệ thống:",
    "intro_features": (
        "• Suy luận nhiều bước: Kiểm tra tính hợp lý theo giai đoạn → Khoanh vùng nhóm nguyên nhân → Chẩn đoán bệnh → Lưu ý an toàn.",
        "• Đánh giá mức độ trên ruộng: Ước lượng tỷ lệ hại, tốc độ lây lan, độ ẩm và rầy nâu để gợi ý mức độ cần xử lý.",
        "• Hỏi đáp linh hoạt: Tự bỏ qua phần bông hạt khi lúa còn nhỏ và hỏi xác minh thêm khi có hai bệnh gần giống nhau.",
        "• Giải thích dễ hiểu: Giải thích lý do đặt câu hỏi, trình bày từng dấu hiệu dẫn tới kết luận và lý do loại trừ bệnh dễ nhầm.",
    ),
    "intro_kb_prefix": "Cơ sở tri thức hiện có {count} kết luận: {names}.",
    "intro_examples_title": "Thử nhanh với ca minh họa",
    "btn_gallery": "Xem thư viện ảnh bệnh",
    "btn_start": "Bắt đầu chẩn đoán",
    "btn_back": "Quay lại",
    "btn_home": "Trang chính",
    "btn_next": "Tiếp tục",
    "btn_diagnose": "Xem chẩn đoán",
    "btn_skip_to_result": "Bỏ qua, xem kết quả ngay",
    "btn_confirm_diagnose": "Chốt chẩn đoán",
    "btn_edit_fuzzy": "Quay lại chỉnh tình trạng ruộng",
    "btn_new_case": "Chẩn đoán ca mới",
    "gallery_title": "Thư viện hình ảnh nhận dạng bệnh lúa",
    "gallery_meta": "Bộ phận: {parts}  ·  Giai đoạn: {stages}",
    "step_header": "Bước {cur}/{total}  ·  {title}",
    "btn_why": "? Vì sao hỏi bước này",
    "why_prefix": "Lý do hỏi: ",
    "how_single": "Bấm vào ảnh để chọn một ô.",
    "how_multi": "Bấm vào ảnh để chọn, bấm lần nữa để bỏ chọn. Có thể chọn nhiều ô.",
    "early_stage_note": " (Lúa giai đoạn sớm: hệ thống sẽ tự bỏ qua bước Bông và hạt.)",
    "status_warn_single": "Hãy chọn một ô trước khi tiếp tục.",
    "status_selected_single": "Đã chọn: {label}",
    "status_selected_multi": "Đã chọn {count}/{total} dấu hiệu",
    "status_skip_multi": "Chưa chọn ô nào, bạn có thể bỏ qua bước này",
    "fuzzy_step_title": "Đánh giá tình trạng thực tế trên ruộng",
    "fuzzy_step_desc": (
        "Kéo các thanh trượt theo ước lượng trên ruộng. Hệ thống dùng suy luận mờ để đánh giá "
        "mức độ nghiêm trọng, nguy cơ lây lan và hỗ trợ khuyến nghị xử lý phù hợp."
    ),
    "fuzzy_preview": "Ước lượng hiện tại:  Mức độ nghiêm trọng {sev:.1f}/100 ({sev_lbl})  ·  Nguy cơ bùng phát {out:.1f}/100 ({out_lbl})",
    "fuzzy_membership_prefix": "Đánh giá mức độ: ",
    "verify_header": "Xác minh thêm  ·  {title}",
    "verify_why_prefix": "Lý do cần kiểm tra: ",
    "safety_section_title": "Lưu ý an toàn quan trọng",
    "no_result_title": "Chưa đủ căn cứ để kết luận.",
    "no_result_desc": (
        "Chưa có bệnh nào thỏa điều kiện bắt buộc và đạt độ tin cậy từ {threshold}% trở lên. "
        "Bạn có thể xem mục 'Vì sao không phải bệnh khác?' bên dưới để biết dấu hiệu còn thiếu, "
        "hoặc mang mẫu lúa hỏi cán bộ bảo vệ thực vật."
    ),
    "result_title": "Kết quả chẩn đoán",
    "result_co_infection": "  ·  Có thể mắc đồng thời: {summary}",
    "confidence_label": "Độ tin cậy {pct}%",
    "group_agent": "Nhóm: {group}  ·  Nguyên nhân: {agent}",
    "parts_stages": "Bộ phận hại: {parts}  ·  Giai đoạn thường gặp: {stages}",
    "desc_label": "Nhận dạng: ",
    "harm_label": "Tác hại: ",
    "fuzzy_guide_prefix": "Hướng xử lý theo tình trạng ruộng: ",
    "do_now_title": "Việc nên làm",
    "avoid_prefix": "Không nên: ",
    "separate_prefix": "Cách phân biệt với {confuse}: ",
    "source_prefix": "Nguồn tham khảo: ",
    "fuzzy_card_title_custom": "Đánh giá mức độ trên ruộng (theo thanh trượt đã nhập)",
    "fuzzy_card_title_default": "Đánh giá mức độ trên ruộng (ước lượng mặc định từ bối cảnh)",
    "fuzzy_metric_severity": "Mức độ nghiêm trọng",
    "fuzzy_metric_outbreak": "Nguy cơ bùng phát dịch",
    "fuzzy_inputs_line": "Thông số ruộng: Tỷ lệ hại {ty_le_hai:.0f}%  ·  Tốc độ lan {toc_do_lan:.1f}/10  ·  Độ ẩm {am_do:.0f}%  ·  Rầy nâu {mat_do_ray:.0f} con/khóm",
    "explain_section_title": "Giải thích cách hệ thống chẩn đoán",
    "tab_how": "Cách suy luận (4 bước)",
    "tab_whynot": "Vì sao không phải bệnh khác?",
    "tab_fuzzy": "Chi tiết đánh giá mức độ ruộng",
    "toggle_tech_ids": "Hiện mã quy tắc kỹ thuật",
    "layer1_title": "Bước 1 — Kiểm tra mâu thuẫn & Bối cảnh ruộng",
    "layer1_empty": "• Không phát sinh mâu thuẫn hay yếu tố bối cảnh phụ đặc biệt.",
    "layer2_title": "Bước 2 — Khoanh vùng nhóm nguyên nhân",
    "layer2_empty": "• Chưa đủ dấu hiệu đặc trưng để khoanh vùng nhóm nguyên nhân.",
    "layer2_item": "• Nhóm {group} (mức phù hợp {pct}%): {reasons}",
    "layer3_title": "Bước 3 — Chi tiết các dấu hiệu dẫn tới kết luận",
    "layer3_empty": "• Chưa có bệnh nào đạt ngưỡng độ tin cậy từ {threshold}% trở lên.",
    "layer3_cand": "▸ {name} (Độ tin cậy cuối: {pct}%) — {reason}",
    "layer3_step": "   • {kind} ({sign}{delta_pct}%): {reason}  [Độ tin cậy: {before}% → {after}%]",
    "layer4_title": "Bước 4 — Các lưu ý an toàn đã áp dụng",
    "whynot_empty": "Không có bệnh dễ nhầm nào cần đối chiếu thêm ở ca này.",
    "whynot_q": "Vì sao không kết luận {name}?",
    "whynot_reason": "• Lý do: ",
    "whynot_sep": "• Cách phân biệt ngoài ruộng: ",
    "fuzzy_detail_1": "1. Đánh giá từng yếu tố trên ruộng",
    "fuzzy_detail_2": "2. Các nhận định về mức độ nghiêm trọng",
    "fuzzy_detail_3": "3. Các nhận định về nguy cơ bùng phát",
    "fuzzy_detail_4": "4. Tác động từ tình trạng ruộng vào kết quả chẩn đoán",
    "fuzzy_strength": "Mức ảnh hưởng {pct}%",
    "conflict_tag": "Đã tự động điều chỉnh",
}

EVIDENCE_KIND_LABELS = {
    "req": "Dấu hiệu bắt buộc",
    "req_any": "Dấu hiệu bắt buộc",
    "sup": "Dấu hiệu ủng hộ",
    "fuzzy": "Từ tình trạng ruộng",
    "exc": "Dấu hiệu loại trừ",
    "tach": "Phân biệt cặp dễ nhầm",
}

BG = "#f4f7f2"
INK = "#1c2b22"
MUTED = "#3d5146"
ACCENT = "#1f7a45"
ACCENT_DARK = "#176338"
CARD = "#ffffff"
SELECTED = "#e3f3e8"
EDGE = "#d5e0d8"
HOVER = "#8fbf9f"
INFO_BG = "#e8f3ec"
WARN_BG = "#fef6e4"
WARN_EDGE = "#e0b354"
WARN_INK = "#6e4b08"
DANGER_BG = "#fdecec"
DANGER_EDGE = "#d96b6b"
DANGER_INK = "#8a1c1c"
GAP = 10
TILE_PAD = 6
TILE_BORDER = 3


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.show_tech_ids = tk.BooleanVar(value=False)
        self.current_view = ("intro",)

        self.title(self.tr("window_title"))
        self.geometry("1040x760")
        self.minsize(840, 620)
        self.configure(bg=BG)
        self.diseases = load_diseases()

        self.step_index = 0
        self.answers = {step["id"]: [] for step in STEPS}
        self.fuzzy_values = None
        self.fuzzy_touched = set()
        self.extra_codes = set()
        self.from_form = False
        self.why_visible = False
        self.active_explain_tab = "how"

        self.photos = []
        self.option_cache = {}
        self.tile_photos = []
        self.tiles = {}
        self.selected = set()
        self.layout_key = None
        self.layout_job = None
        self.scroll_canvas = None
        self.tile_canvas = None
        self.grid_frame = None

        self.bind_all("<MouseWheel>", self._wheel)
        self.bind_all("<Button-4>", self._wheel)
        self.bind_all("<Button-5>", self._wheel)
        self._build()
        self.show_intro()

    def tr(self, key, **kwargs):
        text = UI[key]
        return text.format(**kwargs) if kwargs else text

    # ------------------------------------------------------------ tiện ích ảnh & bố cục
    def load_photo(self, relative, width=260, height=165):
        if not relative:
            return None
        path = ROOT / "data" / relative
        if not path.exists():
            return None
        with Image.open(path) as src:
            image = ImageOps.fit(src.convert("RGB"), (width, height), Image.LANCZOS)
        photo = ImageTk.PhotoImage(image)
        self.photos.append(photo)
        return photo

    def _build(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TButton", padding=8)
        style.configure("Accent.TButton", padding=8, background=ACCENT, foreground="white")
        style.map("Accent.TButton", background=[("active", ACCENT_DARK)])
        style.configure("Tab.TButton", padding=(12, 6))
        style.configure("TabActive.TButton", padding=(12, 6), background=ACCENT, foreground="white")
        style.map("TabActive.TButton", background=[("active", ACCENT_DARK)])

        self.header = tk.Frame(self, bg=ACCENT)
        self.header.pack(fill="x")

        hdr_row = tk.Frame(self.header, bg=ACCENT)
        hdr_row.pack(fill="x", padx=20, pady=(12, 12))

        left = tk.Frame(hdr_row, bg=ACCENT)
        left.pack(side="left", fill="x", expand=True)
        self.hdr_title = tk.Label(
            left,
            text=self.tr("header_title"),
            bg=ACCENT,
            fg="white",
            font=("Segoe UI", 18, "bold"),
        )
        self.hdr_title.pack(anchor="w")
        self.hdr_sub = tk.Label(
            left,
            text=self.tr("header_subtitle"),
            bg=ACCENT,
            fg="#e4f5ea",
            font=("Segoe UI", 10),
        )
        self.hdr_sub.pack(anchor="w", pady=(2, 0))

        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True, padx=16, pady=12)
        self.footer = tk.Frame(self, bg=BG)
        self.footer.pack(fill="x", padx=16, pady=(0, 14))

    def _clear(self, widget):
        for child in widget.winfo_children():
            child.destroy()

    def _scroll_area(self, parent, bg):
        canvas = tk.Canvas(parent, bg=bg, highlightthickness=0, yscrollincrement=24)
        scroll = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=bg)
        window = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.scroll_canvas = canvas
        return canvas, inner

    def _wheel(self, event):
        canvas = self.scroll_canvas
        if canvas is None or not canvas.winfo_exists() or canvas.yview() == (0.0, 1.0):
            return
        if event.num == 4:
            direction = -1
        elif event.num == 5:
            direction = 1
        else:
            direction = -1 if event.delta > 0 else 1
        canvas.yview_scroll(direction * 3, "units")

    # ------------------------------------------------------------ trang mở đầu & thư viện
    def show_intro(self):
        self.current_view = ("intro",)
        self._cancel_layout()
        self.photos = []
        self.from_form = False
        self._clear(self.body)
        self._clear(self.footer)

        _canvas, inner = self._scroll_area(self.body, BG)

        tk.Label(
            inner,
            text=self.tr("intro_desc", threshold=int(SHOW_THRESHOLD * 100)),
            bg=BG,
            fg=INK,
            font=("Segoe UI", 11),
            wraplength=920,
            justify="left",
        ).pack(anchor="w", pady=(4, 10))

        feat = tk.Frame(inner, bg=CARD, highlightbackground=EDGE, highlightthickness=1)
        feat.pack(fill="x", pady=(0, 12))
        tk.Label(
            feat,
            text=self.tr("intro_features_title"),
            bg=CARD,
            fg=ACCENT,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", padx=12, pady=(8, 2))
        for line in self.tr("intro_features"):
            tk.Label(
                feat,
                text=line,
                bg=CARD,
                fg=INK,
                font=("Segoe UI", 9),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=14, pady=1)
        tk.Frame(feat, bg=CARD, height=6).pack()

        names = ", ".join(item["name"] for item in self.diseases)
        tk.Label(
            inner,
            text=self.tr("intro_kb_prefix", count=len(self.diseases), names=names),
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 9),
            wraplength=920,
            justify="left",
        ).pack(anchor="w", pady=(0, 12))

        tk.Label(
            inner,
            text=self.tr("intro_examples_title"),
            bg=BG,
            fg=INK,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(4, 6))
        ex_wrap = tk.Frame(inner, bg=BG)
        ex_wrap.pack(fill="x")
        for idx, example in enumerate(EXAMPLES):
            btn = ttk.Button(
                ex_wrap,
                text=example["name"],
                command=lambda ex=example: self._run_example(ex),
            )
            btn.grid(row=idx // 3, column=idx % 3, sticky="ew", padx=4, pady=4)
        for col in range(3):
            ex_wrap.columnconfigure(col, weight=1)

        ttk.Button(self.footer, text=self.tr("btn_gallery"), command=self.show_gallery).pack(side="left")
        ttk.Button(self.footer, text=self.tr("btn_start"), style="Accent.TButton", command=self.start).pack(
            side="right"
        )

    def _run_example(self, example):
        self.from_form = False
        self.finish(example["codes"], fuzzy_inputs=example.get("fuzzy"))

    def show_gallery(self):
        self.current_view = ("gallery",)
        self._cancel_layout()
        self.photos = []
        self._clear(self.body)
        self._clear(self.footer)
        _canvas, inner = self._scroll_area(self.body, BG)

        tk.Label(inner, text=self.tr("gallery_title"), bg=BG, fg=INK, font=("Segoe UI", 14, "bold")).pack(
            anchor="w", pady=(0, 8)
        )
        for item in self.diseases:
            card = tk.Frame(inner, bg=CARD, highlightbackground=EDGE, highlightthickness=1)
            card.pack(fill="x", pady=5)
            photo = self.load_photo(item.get("image"), 260, 165)
            if photo is not None:
                tk.Label(
                    card,
                    image=photo,
                    bg=CARD,
                    bd=0,
                    highlightbackground=EDGE,
                    highlightthickness=1,
                ).pack(side="left", padx=10, pady=10)
            text = tk.Frame(card, bg=CARD)
            text.pack(side="left", fill="both", expand=True, padx=8, pady=8)
            tk.Label(
                text,
                text=f"{item['name']}  ·  {item['group']}",
                bg=CARD,
                fg=ACCENT,
                font=("Segoe UI", 12, "bold"),
            ).pack(anchor="w")
            credit_txt = item.get("credit", "")
            if isinstance(credit_txt, list):
                credit_txt = "".join(credit_txt)
            tk.Label(
                text,
                text=credit_txt,
                bg=CARD,
                fg=MUTED,
                font=("Segoe UI", 9),
                wraplength=560,
                justify="left",
            ).pack(anchor="w", pady=(4, 0))
            tk.Label(
                text,
                text=self.tr(
                    "gallery_meta",
                    parts=", ".join(item.get("parts", ())),
                    stages=", ".join(item.get("stages", ())),
                ),
                bg=CARD,
                fg="#5a6e62",
                font=("Segoe UI", 8),
                wraplength=560,
                justify="left",
            ).pack(anchor="w", pady=(4, 0))
        ttk.Button(self.footer, text=self.tr("btn_back"), command=self.show_intro).pack(side="left")

    # ------------------------------------------------------------ luồng hỏi đáp linh hoạt
    def _active_steps(self):
        chosen_stage = set(self.answers.get("stage", ()))
        is_early = bool(chosen_stage & EARLY_STAGES)
        active = []
        for step in STEPS:
            if is_early and step["id"] == "flower":
                continue
            active.append(step)
        return active

    def _collect_form_codes(self):
        active_ids = {s["id"] for s in self._active_steps()}
        codes = []
        for sid, values in self.answers.items():
            if sid in active_ids:
                codes.extend(values)
        for code in sorted(self.extra_codes):
            if code not in codes:
                codes.append(code)
        return codes

    def start(self):
        self.step_index = 0
        self.answers = {step["id"]: [] for step in STEPS}
        self.fuzzy_values = None
        self.fuzzy_touched = set()
        self.extra_codes = set()
        self.from_form = True
        self.why_visible = False
        self.show_step()

    # ------------------------------------------------------------ ảnh lựa chọn
    def option_source(self, code):
        if code not in self.option_cache:
            found = None
            for ext in (".jpg", ".jpeg", ".png"):
                path = ROOT / "data" / "options" / (code + ext)
                if path.exists():
                    found = Image.open(path).convert("RGB")
                    break
            self.option_cache[code] = found
        return self.option_cache[code]

    def option_photo(self, code, width, height):
        source = self.option_source(code)
        if source is None:
            image = Image.new("RGB", (width, height), "#e6ece8")
        else:
            image = ImageOps.fit(source, (width, height), Image.LANCZOS)
        photo = ImageTk.PhotoImage(image)
        self.tile_photos.append(photo)
        return photo

    # ------------------------------------------------------------ bước hỏi chọn ảnh
    def show_step(self):
        active = self._active_steps()
        if self.step_index >= len(active):
            self.show_fuzzy_step()
            return
        self.current_view = ("step",)
        step = active[self.step_index]
        total_steps = len(active) + 1
        self._cancel_layout()
        self._clear(self.body)
        self._clear(self.footer)
        self.why_visible = False

        top_bar = tk.Frame(self.body, bg=BG)
        top_bar.pack(fill="x", pady=(2, 2))
        tk.Label(
            top_bar,
            text=self.tr("step_header", cur=self.step_index + 1, total=total_steps, title=step["title"]),
            bg=BG,
            fg=INK,
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left")

        why_box = tk.Frame(self.body, bg=INFO_BG, highlightbackground=ACCENT, highlightthickness=1)
        tk.Label(
            why_box,
            text=self.tr("why_prefix") + step.get("why", ""),
            bg=INFO_BG,
            fg=INK,
            font=("Segoe UI", 9),
            wraplength=920,
            justify="left",
        ).pack(anchor="w", padx=10, pady=6)

        ttk.Button(
            top_bar,
            text=self.tr("btn_why"),
            command=lambda: self._toggle_why(why_box),
        ).pack(side="right")

        how = self.tr("how_single") if step["kind"] == "single" else self.tr("how_multi")
        extra_note = ""
        if step["id"] == "stage" and set(self.answers.get("stage", ())) & EARLY_STAGES:
            extra_note = self.tr("early_stage_note")
        tk.Label(
            self.body,
            text=(step["hint"] + " " if step.get("hint") else "") + how + extra_note,
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10),
            wraplength=920,
            justify="left",
        ).pack(anchor="w")

        holder = tk.Frame(self.body, bg=CARD, highlightbackground=EDGE, highlightthickness=1)
        holder.pack(fill="both", expand=True, pady=10)
        self.tile_canvas, inner = self._scroll_area(holder, CARD)
        self.grid_frame = tk.Frame(inner, bg=CARD)
        self.grid_frame.pack(fill="x", padx=GAP // 2, pady=GAP // 2)
        self.selected = set(self.answers[step["id"]])
        self.tiles = {}
        self.tile_photos = []
        self.layout_key = None
        self.tile_canvas.bind("<Configure>", lambda _e: self._schedule_layout(), add="+")
        self._schedule_layout(30)

        if self.step_index > 0:
            ttk.Button(self.footer, text=self.tr("btn_back"), command=self.back).pack(side="left")
        else:
            ttk.Button(self.footer, text=self.tr("btn_home"), command=self.show_intro).pack(side="left")

        ttk.Button(self.footer, text=self.tr("btn_next"), style="Accent.TButton", command=self.next_step).pack(
            side="right"
        )
        self.status = tk.Label(self.footer, text="", bg=BG, fg=MUTED, font=("Segoe UI", 10))
        self.status.pack(side="left", expand=True)
        self._update_status()

    def _toggle_why(self, box):
        self.why_visible = not self.why_visible
        if self.why_visible:
            box.pack(fill="x", pady=(4, 4), after=box.master.winfo_children()[0])
        else:
            box.pack_forget()

    def _cancel_layout(self):
        if self.layout_job is not None:
            self.after_cancel(self.layout_job)
            self.layout_job = None

    def _schedule_layout(self, delay=80):
        self._cancel_layout()
        self.layout_job = self.after(delay, self._layout_tiles)

    @staticmethod
    def choose_columns(count, grid_w, view_h):
        target = 230 if count <= 6 else 200 if count <= 9 else 175 if count <= 13 else 155
        chrome = 2 * (TILE_PAD + TILE_BORDER)
        best = None
        for cols in range(1, min(count, 8) + 1):
            img_w = grid_w // cols - GAP - chrome
            if img_w < target * 0.7:
                continue
            img_w = min(img_w, int(target * 1.15), 320)
            rows = -(-count // cols)
            empty = rows * cols - count
            overflow = max(0, rows * (img_w * 3 // 4 + 90) - view_h)
            score = empty * 6 + abs(img_w - target) / 10 + overflow / 40
            if best is None or score < best[0] - 1e-9 or (abs(score - best[0]) < 1e-9 and cols > best[1]):
                best = (score, cols, img_w)
        if best is None:
            cols = max(1, grid_w // (int(target * 0.7) + GAP + chrome))
            return cols, max(80, grid_w // cols - GAP - chrome)
        return best[1], best[2]

    def _layout_tiles(self):
        self.layout_job = None
        if self.grid_frame is None or not self.grid_frame.winfo_exists():
            return
        grid_w = self.tile_canvas.winfo_width() - GAP
        if grid_w < 200:
            return
        active = self._active_steps()
        if self.step_index >= len(active):
            return
        step = active[self.step_index]
        options = step["options"]
        cols, img_w = self.choose_columns(len(options), grid_w, self.tile_canvas.winfo_height())
        if (cols, img_w) == self.layout_key:
            return
        first = self.layout_key is None
        self.layout_key = (cols, img_w)
        img_h = img_w * 3 // 4
        for child in self.grid_frame.winfo_children():
            child.destroy()
        self.tiles = {}
        self.tile_photos = []
        caption_font = ("Segoe UI", 10 if img_w >= 140 else 9)
        for start in range(0, len(options), cols):
            row = tk.Frame(self.grid_frame, bg=CARD)
            row.pack(anchor="center")
            for code, label in options[start : start + cols]:
                self._make_tile(row, code, label, img_w, img_h, caption_font)
        if first:
            self.tile_canvas.yview_moveto(0)

    def _make_tile(self, row, code, label, img_w, img_h, caption_font):
        tile = tk.Frame(row, bg=CARD, highlightthickness=TILE_BORDER, highlightbackground=EDGE, cursor="hand2")
        tile.pack(side="left", fill="y", padx=GAP // 2, pady=GAP // 2)
        image = tk.Label(tile, image=self.option_photo(code, img_w, img_h), bg=CARD, bd=0)
        image.pack(padx=TILE_PAD, pady=(TILE_PAD, 4))
        caption = tk.Label(
            tile, text=label, bg=CARD, fg=INK, font=caption_font, wraplength=img_w, justify="center", anchor="n"
        )
        caption.pack(padx=TILE_PAD, pady=(0, TILE_PAD), fill="both", expand=True)
        badge = tk.Label(tile, text="✓", bg=ACCENT, fg="white", font=("Segoe UI", 11, "bold"), width=2)
        self.tiles[code] = {"tile": tile, "image": image, "caption": caption, "badge": badge, "hover": False}
        for widget in (tile, image, caption, badge):
            widget.bind("<Button-1>", lambda _e, c=code: self.toggle(c))
            widget.bind("<Enter>", lambda _e, c=code: self._hover(c, True))
            widget.bind("<Leave>", lambda e, c=code: self._leave(e, c))
        self._paint(code)

    def _hover(self, code, on):
        info = self.tiles.get(code)
        if info is not None and info["hover"] != on:
            info["hover"] = on
            self._paint(code)

    def _leave(self, event, code):
        info = self.tiles.get(code)
        if info is None:
            return
        under = self.winfo_containing(event.x_root, event.y_root)
        while under is not None and under is not info["tile"]:
            under = under.master
        if under is None:
            self._hover(code, False)

    def _paint(self, code):
        info = self.tiles[code]
        chosen = code in self.selected
        bg = SELECTED if chosen else CARD
        edge = ACCENT if chosen else HOVER if info["hover"] else EDGE
        info["tile"].configure(bg=bg, highlightbackground=edge)
        info["image"].configure(bg=bg)
        info["caption"].configure(bg=bg, fg="#14532d" if chosen else INK)
        if chosen:
            info["badge"].place(in_=info["image"], relx=1.0, x=-6, y=6, anchor="ne")
        else:
            info["badge"].place_forget()

    def toggle(self, code):
        step = self._active_steps()[self.step_index]
        if step["kind"] == "single":
            self.selected = {code}
        elif code in self.selected:
            self.selected.discard(code)
        else:
            exclusive = set(step.get("exclusive", ()))
            if code in exclusive:
                self.selected = {code}
            else:
                self.selected -= exclusive
                self.selected.add(code)
        for other in self.tiles:
            self._paint(other)
        self._store()
        self._update_status()

    def _update_status(self, warn=False):
        step = self._active_steps()[self.step_index]
        count = len(self.selected)
        if warn:
            self.status.configure(text=self.tr("status_warn_single"), fg="#b3261e")
        elif step["kind"] == "single":
            names = dict(step["options"])
            text = (
                self.tr("status_selected_single", label=names[next(iter(self.selected))])
                if self.selected
                else ""
            )
            self.status.configure(text=text, fg=MUTED)
        else:
            text = (
                self.tr("status_selected_multi", count=count, total=len(step["options"]))
                if count
                else self.tr("status_skip_multi")
            )
            self.status.configure(text=text, fg=MUTED)

    def _store(self):
        active = self._active_steps()
        if self.step_index >= len(active):
            return
        step = active[self.step_index]
        self.answers[step["id"]] = [code for code, _ in step["options"] if code in self.selected]
        if step["id"] == "stage" and set(self.answers["stage"]) & EARLY_STAGES:
            self.answers["flower"] = []

    def next_step(self):
        active = self._active_steps()
        if active[self.step_index]["kind"] == "single" and not self.selected:
            self._update_status(warn=True)
            return
        self._store()
        self.step_index += 1
        if self.step_index < len(self._active_steps()):
            self.show_step()
        else:
            self.show_fuzzy_step()

    def back(self):
        self._store()
        self.step_index = max(0, self.step_index - 1)
        self.show_step()

    # ------------------------------------------------------------ bước đánh giá tình trạng ruộng (Logic mờ)
    def show_fuzzy_step(self):
        self.current_view = ("fuzzy",)
        self._cancel_layout()
        self._clear(self.body)
        self._clear(self.footer)
        active = self._active_steps()
        total_steps = len(active) + 1

        suggested = infer_default_fuzzy(self._collect_form_codes())
        if self.fuzzy_values is None:
            self.fuzzy_values = dict(suggested)
        else:
            for k, v in suggested.items():
                if k not in self.fuzzy_touched:
                    self.fuzzy_values[k] = v

        _canvas, inner = self._scroll_area(self.body, BG)

        tk.Label(
            inner,
            text=self.tr("step_header", cur=total_steps, total=total_steps, title=self.tr("fuzzy_step_title")),
            bg=BG,
            fg=INK,
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w", pady=(2, 2))
        tk.Label(
            inner,
            text=self.tr("fuzzy_step_desc"),
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10),
            wraplength=920,
            justify="left",
        ).pack(anchor="w", pady=(0, 8))

        preview_card = tk.Frame(inner, bg=INFO_BG, highlightbackground=ACCENT, highlightthickness=1)
        preview_card.pack(fill="x", pady=(0, 10))
        preview_lbl = tk.Label(
            preview_card,
            text="",
            bg=INFO_BG,
            fg=INK,
            font=("Segoe UI", 10, "bold"),
            justify="left",
        )
        preview_lbl.pack(anchor="w", padx=12, pady=8)

        def refresh_preview():
            rep = evaluate_fuzzy(self.fuzzy_values)
            preview_lbl.configure(
                text=self.tr(
                    "fuzzy_preview",
                    sev=rep["severity_score"],
                    sev_lbl=rep["severity_label"],
                    out=rep["outbreak_score"],
                    out_lbl=rep["outbreak_label"],
                )
            )

        for spec in FUZZY_SPECS:
            key = spec["key"]
            card = tk.Frame(inner, bg=CARD, highlightbackground=EDGE, highlightthickness=1)
            card.pack(fill="x", pady=5)

            head = tk.Frame(card, bg=CARD)
            head.pack(fill="x", padx=12, pady=(8, 0))
            tk.Label(head, text=spec["title"], bg=CARD, fg=INK, font=("Segoe UI", 11, "bold")).pack(side="left")

            val_lbl = tk.Label(head, text="", bg=CARD, fg=ACCENT, font=("Segoe UI", 11, "bold"))
            val_lbl.pack(side="right")

            tk.Label(
                card,
                text=spec["why"],
                bg=CARD,
                fg=MUTED,
                font=("Segoe UI", 9),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=12, pady=(2, 4))

            mu_lbl = tk.Label(card, text="", bg=CARD, fg="#1b5e36", font=("Segoe UI", 9, "bold"))
            mu_lbl.pack(anchor="w", padx=12)

            var = tk.DoubleVar(value=self.fuzzy_values[key])

            def on_slide(val_str, k=key, sp=spec, vl=val_lbl, ml=mu_lbl):
                v = float(val_str)
                self.fuzzy_values[k] = v
                self.fuzzy_touched.add(k)
                fmt = f"{v:.1f}" if sp["step"] < 1 else f"{int(round(v))}"
                unit = sp["unit"]
                sep = "" if unit in ("%", "/10") else " "
                vl.configure(text=f"{fmt}{sep}{unit}")
                ml.configure(text=self.tr("fuzzy_membership_prefix") + describe_fuzzy_value(k, v))
                refresh_preview()

            scale = tk.Scale(
                card,
                from_=spec["min"],
                to=spec["max"],
                resolution=spec["step"],
                orient="horizontal",
                variable=var,
                command=on_slide,
                bg=CARD,
                fg=INK,
                troughcolor="#dce7df",
                activebackground=ACCENT,
                highlightthickness=0,
                showvalue=False,
                length=780,
            )
            scale.pack(fill="x", padx=12, pady=(2, 10))

            init_v = self.fuzzy_values[key]
            fmt = f"{init_v:.1f}" if spec["step"] < 1 else f"{int(round(init_v))}"
            unit = spec["unit"]
            sep = "" if unit in ("%", "/10") else " "
            val_lbl.configure(text=f"{fmt}{sep}{unit}")
            mu_lbl.configure(text=self.tr("fuzzy_membership_prefix") + describe_fuzzy_value(key, init_v))

        refresh_preview()

        ttk.Button(self.footer, text=self.tr("btn_back"), command=self._back_from_fuzzy).pack(side="left")
        ttk.Button(
            self.footer,
            text=self.tr("btn_diagnose"),
            style="Accent.TButton",
            command=self._check_discriminating_then_finish,
        ).pack(side="right")

    def _back_from_fuzzy(self):
        self.step_index = len(self._active_steps()) - 1
        self.show_step()

    # ------------------------------------------------------------ bước xác minh nhanh
    def _check_discriminating_then_finish(self):
        codes = self._collect_form_codes()
        dq = suggest_discriminating_questions(
            codes, diseases=self.diseases, fuzzy_inputs=self.fuzzy_values
        )
        if dq["needed"]:
            self.show_discriminating_step(dq)
        else:
            self.finish(codes, fuzzy_inputs=self.fuzzy_values)

    def show_discriminating_step(self, dq):
        self.current_view = ("discriminating",)
        self._cancel_layout()
        self._clear(self.body)
        self._clear(self.footer)
        _canvas, inner = self._scroll_area(self.body, BG)

        tk.Label(
            inner,
            text=self.tr("verify_header", title=dq["title"]),
            bg=BG,
            fg=ACCENT,
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w", pady=(2, 4))
        tk.Label(
            inner,
            text=dq["reason"],
            bg=BG,
            fg=INK,
            font=("Segoe UI", 10),
            wraplength=920,
            justify="left",
        ).pack(anchor="w", pady=(0, 10))

        self.tile_photos = []
        picked = set(self.extra_codes)
        vars_map = {}

        for q in dq["questions"]:
            code = q["code"]
            var = tk.BooleanVar(value=code in picked)
            vars_map[code] = var

            card = tk.Frame(inner, bg=CARD, highlightbackground=EDGE, highlightthickness=1)
            card.pack(fill="x", pady=6)

            photo = self.option_photo(code, 160, 120)
            tk.Label(card, image=photo, bg=CARD).pack(side="left", padx=10, pady=8)

            info_box = tk.Frame(card, bg=CARD)
            info_box.pack(side="left", fill="both", expand=True, padx=8, pady=8)

            tk.Checkbutton(
                info_box,
                text=q["label"],
                variable=var,
                bg=CARD,
                fg=INK,
                activebackground=CARD,
                selectcolor=SELECTED,
                font=("Segoe UI", 11, "bold"),
                anchor="w",
                cursor="hand2",
            ).pack(anchor="w")
            tk.Label(
                info_box,
                text=self.tr("verify_why_prefix") + q["why"],
                bg=INFO_BG,
                fg=MUTED,
                font=("Segoe UI", 9),
                wraplength=680,
                justify="left",
                padx=8,
                pady=4,
            ).pack(anchor="w", fill="x", pady=(6, 0))

        def confirm():
            for c, v in vars_map.items():
                if v.get():
                    self.extra_codes.add(c)
                else:
                    self.extra_codes.discard(c)
            self.finish(self._collect_form_codes(), fuzzy_inputs=self.fuzzy_values)

        ttk.Button(self.footer, text=self.tr("btn_back"), command=self.show_fuzzy_step).pack(side="left")
        ttk.Button(
            self.footer,
            text=self.tr("btn_skip_to_result"),
            command=lambda: self.finish(self._collect_form_codes(), fuzzy_inputs=self.fuzzy_values),
        ).pack(side="right", padx=(0, 8))
        ttk.Button(
            self.footer,
            text=self.tr("btn_confirm_diagnose"),
            style="Accent.TButton",
            command=confirm,
        ).pack(side="right")

    # ------------------------------------------------------------ màn kết quả & giải thích thân thiện
    def finish(self, codes, fuzzy_inputs=None):
        self.current_view = ("finish", list(codes), dict(fuzzy_inputs) if fuzzy_inputs is not None else None)
        self._cancel_layout()
        self.photos = []
        report = chan_doan(codes, self.diseases, fuzzy_inputs=fuzzy_inputs)
        self._clear(self.body)
        self._clear(self.footer)

        _canvas, inner = self._scroll_area(self.body, BG)

        # 1. LƯU Ý AN TOÀN QUAN TRỌNG (thân thiện, không in mã viết hoa có gạch dưới)
        alerts = []
        for conf in report.get("conflicts", ()):
            alerts.append(("warning", conf["title"], conf["rule"], conf["message"]))
        for rec in report.get("hard_recommendations", ()):
            alerts.append((rec["level"], rec["title"], rec["rule"], rec["message"]))

        if alerts:
            alert_frame = tk.Frame(inner, bg=BG)
            alert_frame.pack(fill="x", pady=(0, 8))
            tk.Label(
                alert_frame,
                text=self.tr("safety_section_title"),
                bg=BG,
                fg=INK,
                font=("Segoe UI", 12, "bold"),
            ).pack(anchor="w", pady=(0, 4))
            show_id = self.show_tech_ids.get()
            for lvl, title, rule_id, msg in alerts:
                if lvl == "danger":
                    bg_c, ed_c, fg_c = DANGER_BG, DANGER_EDGE, DANGER_INK
                elif lvl == "warning":
                    bg_c, ed_c, fg_c = WARN_BG, WARN_EDGE, WARN_INK
                else:
                    bg_c, ed_c, fg_c = INFO_BG, ACCENT, INK
                box = tk.Frame(alert_frame, bg=bg_c, highlightbackground=ed_c, highlightthickness=1)
                box.pack(fill="x", pady=2)
                id_suffix = f" ({rule_id})" if show_id else ""
                tk.Label(
                    box,
                    text=f"{title}{id_suffix}",
                    bg=bg_c,
                    fg=fg_c,
                    font=("Segoe UI", 9, "bold"),
                    wraplength=920,
                    justify="left",
                ).pack(anchor="w", padx=10, pady=(5, 0))
                tk.Label(
                    box,
                    text=msg,
                    bg=bg_c,
                    fg=fg_c,
                    font=("Segoe UI", 9),
                    wraplength=920,
                    justify="left",
                ).pack(anchor="w", padx=10, pady=(1, 5))

        # 2. KẾT QUẢ CHẨN ĐOÁN
        if not report["enough"]:
            tk.Label(
                inner,
                text=self.tr("no_result_title"),
                bg=BG,
                fg=INK,
                font=("Segoe UI", 14, "bold"),
            ).pack(anchor="w", pady=(4, 4))
            tk.Label(
                inner,
                text=self.tr("no_result_desc", threshold=int(SHOW_THRESHOLD * 100)),
                bg=BG,
                fg=MUTED,
                font=("Segoe UI", 10),
                wraplength=920,
                justify="left",
            ).pack(anchor="w", pady=(0, 8))
        else:
            title_text = self.tr("result_title")
            if report.get("co_infection"):
                title_text += self.tr("result_co_infection", summary=report["co_infection"])
            tk.Label(inner, text=title_text, bg=BG, fg=INK, font=("Segoe UI", 14, "bold")).pack(
                anchor="w", pady=(2, 4)
            )
            for index, item in enumerate(report["results"], start=1):
                self._render_result_card(inner, index, item)

        # 3. ĐÁNH GIÁ MỨC ĐỘ TRÊN RUỘNG
        self._render_fuzzy_summary(inner, report["fuzzy"])

        # 4. GIẢI THÍCH CÁCH CHẨN ĐOÁN (3 tab thân thiện + tùy chọn hiện mã kỹ thuật)
        self._render_explanation_panel(inner, report)

        if self.from_form:
            ttk.Button(
                self.footer,
                text=self.tr("btn_edit_fuzzy"),
                command=self.show_fuzzy_step,
            ).pack(side="left")
        ttk.Button(
            self.footer,
            text=self.tr("btn_new_case"),
            style="Accent.TButton",
            command=self.show_intro,
        ).pack(side="right")

    def _render_result_card(self, parent, index, item):
        card = tk.Frame(parent, bg=CARD, highlightbackground=EDGE, highlightthickness=1)
        card.pack(fill="x", pady=6)

        top = tk.Frame(card, bg=CARD)
        top.pack(fill="x", padx=12, pady=(10, 4))

        photo = self.load_photo(item.get("image"), 260, 165)
        if photo is not None:
            left = tk.Frame(top, bg=CARD)
            left.pack(side="left", anchor="n", padx=(0, 14))
            tk.Label(
                left,
                image=photo,
                bg=CARD,
                bd=0,
                highlightbackground=EDGE,
                highlightthickness=1,
            ).pack(anchor="w")

        right = tk.Frame(top, bg=CARD)
        right.pack(side="left", fill="both", expand=True)

        cf_pct = int(round(item["cf"] * 100))
        tk.Label(
            right,
            text=f"{index}. {item['name']}   ·   {self.tr('confidence_label', pct=cf_pct)}",
            bg=CARD,
            fg=ACCENT,
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w")

        bar_bg = tk.Canvas(right, height=10, width=260, bg="#e4ece6", highlightthickness=0)
        bar_bg.pack(anchor="w", pady=(3, 5))
        bar_bg.create_rectangle(0, 0, int(260 * max(0.0, min(1.0, item["cf"]))), 10, fill=ACCENT, width=0)

        tk.Label(
            right,
            text=self.tr("group_agent", group=item["group"], agent=item["agent"]),
            bg=CARD,
            fg=MUTED,
            font=("Segoe UI", 10),
            wraplength=620,
            justify="left",
        ).pack(anchor="w")
        tk.Label(
            right,
            text=self.tr("parts_stages", parts=", ".join(item["parts"]), stages=", ".join(item["stages"])),
            bg=CARD,
            fg="#56695e",
            font=("Segoe UI", 9),
            wraplength=620,
            justify="left",
        ).pack(anchor="w", pady=(1, 4))
        credit_txt = item.get("credit", "")
        if isinstance(credit_txt, list):
            credit_txt = "".join(credit_txt)
        if credit_txt:
            tk.Label(
                right,
                text=self.tr("desc_label") + credit_txt,
                bg=CARD,
                fg="#4c5f54",
                font=("Segoe UI", 9, "italic"),
                wraplength=620,
                justify="left",
            ).pack(anchor="w", pady=(0, 4))
        tk.Label(
            right,
            text=self.tr("harm_label") + item["harm"],
            bg=CARD,
            fg=INK,
            font=("Segoe UI", 10),
            wraplength=620,
            justify="left",
        ).pack(anchor="w")

        fg = item.get("fuzzy_guidance")
        if fg:
            fbox = tk.Frame(card, bg=INFO_BG, highlightbackground="#b7d7c2", highlightthickness=1)
            fbox.pack(fill="x", padx=12, pady=(4, 6))
            tk.Label(
                fbox,
                text=self.tr("fuzzy_guide_prefix") + fg["urgency"],
                bg=INFO_BG,
                fg=ACCENT_DARK,
                font=("Segoe UI", 10, "bold"),
            ).pack(anchor="w", padx=10, pady=(5, 1))
            tk.Label(
                fbox,
                text=fg["summary"],
                bg=INFO_BG,
                fg=INK,
                font=("Segoe UI", 9),
                wraplength=890,
                justify="left",
            ).pack(anchor="w", padx=10, pady=(0, 5))

        tk.Label(card, text=self.tr("do_now_title"), bg=CARD, fg=INK, font=("Segoe UI", 10, "bold")).pack(
            anchor="w", padx=12
        )
        for line in item["do_now"]:
            tk.Label(
                card,
                text="• " + line,
                bg=CARD,
                fg=INK,
                font=("Segoe UI", 10),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=18)

        tk.Label(
            card,
            text=self.tr("avoid_prefix") + " ".join(item["avoid"]),
            bg=CARD,
            fg="#8a2c1c",
            font=("Segoe UI", 10, "bold"),
            wraplength=900,
            justify="left",
        ).pack(anchor="w", padx=12, pady=(4, 4))

        if item.get("how_to_separate"):
            conf_str = ", ".join(item.get("confuse_with", ()))
            tk.Label(
                card,
                text=self.tr("separate_prefix", confuse=conf_str) + item["how_to_separate"],
                bg=CARD,
                fg=MUTED,
                font=("Segoe UI", 9),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=12, pady=(2, 2))

        if item.get("source"):
            tk.Label(
                card,
                text=self.tr("source_prefix") + item["source"],
                bg=CARD,
                fg="#6b7e72",
                font=("Segoe UI", 8),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=12, pady=(0, 8))

    def _render_fuzzy_summary(self, parent, fuzzy_rep):
        card = tk.Frame(parent, bg=CARD, highlightbackground=EDGE, highlightthickness=1)
        card.pack(fill="x", pady=(8, 6))
        title_key = "fuzzy_card_title_custom" if fuzzy_rep["is_custom"] else "fuzzy_card_title_default"
        tk.Label(
            card,
            text=self.tr(title_key),
            bg=CARD,
            fg=INK,
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", padx=12, pady=(8, 4))

        row = tk.Frame(card, bg=CARD)
        row.pack(fill="x", padx=12, pady=(0, 8))

        def metric_box(title, score, label, color):
            box = tk.Frame(row, bg=BG, highlightbackground=EDGE, highlightthickness=1)
            box.pack(side="left", fill="x", expand=True, padx=4)
            tk.Label(box, text=title, bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=10, pady=(6, 0))
            tk.Label(
                box,
                text=f"{score:.1f} / 100  —  {label}",
                bg=BG,
                fg=color,
                font=("Segoe UI", 12, "bold"),
            ).pack(anchor="w", padx=10, pady=(1, 4))
            c = tk.Canvas(box, height=8, bg="#dfe6e1", highlightthickness=0)
            c.pack(fill="x", padx=10, pady=(0, 8))
            rect = c.create_rectangle(0, 0, 0, 8, fill=color, width=0)
            c.bind(
                "<Configure>",
                lambda e, cv=c, r=rect, sc=score: cv.coords(r, 0, 0, int(e.width * (sc / 100.0)), 8),
            )

        sev_color = {
            "nhe": "#2b8a3e",
            "trung_binh": "#c07d11",
            "nang": "#d9480f",
            "rat_nang": "#b51717",
        }.get(fuzzy_rep["severity_term"], ACCENT)
        out_color = {
            "thap": "#2b8a3e",
            "trung_binh": "#c07d11",
            "cao": "#c92a2a",
        }.get(fuzzy_rep["outbreak_term"], ACCENT)

        metric_box(
            self.tr("fuzzy_metric_severity"),
            fuzzy_rep["severity_score"],
            fuzzy_rep["severity_label"],
            sev_color,
        )
        metric_box(
            self.tr("fuzzy_metric_outbreak"),
            fuzzy_rep["outbreak_score"],
            fuzzy_rep["outbreak_label"],
            out_color,
        )

        inp = fuzzy_rep["inputs"]
        tk.Label(
            card,
            text=self.tr("fuzzy_inputs_line", **inp),
            bg=CARD,
            fg=MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", padx=12, pady=(0, 8))

    def _render_explanation_panel(self, parent, report):
        wrapper = tk.Frame(parent, bg=CARD, highlightbackground=EDGE, highlightthickness=1)
        wrapper.pack(fill="x", pady=(6, 12))

        head = tk.Frame(wrapper, bg=CARD)
        head.pack(fill="x", padx=12, pady=(10, 6))
        tk.Label(
            head,
            text=self.tr("explain_section_title"),
            bg=CARD,
            fg=INK,
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")

        # Tùy chọn gọn ở góc phải cho trường hợp báo cáo/bảo vệ đồ án muốn xem mã luật nội bộ
        tk.Checkbutton(
            head,
            text=self.tr("toggle_tech_ids"),
            variable=self.show_tech_ids,
            bg=CARD,
            fg=MUTED,
            activebackground=CARD,
            selectcolor=SELECTED,
            font=("Segoe UI", 8),
            cursor="hand2",
            command=self._rerender_finish,
        ).pack(side="right")

        tab_bar = tk.Frame(wrapper, bg=CARD)
        tab_bar.pack(fill="x", padx=12, pady=(0, 6))
        content = tk.Frame(wrapper, bg=CARD)
        content.pack(fill="x", padx=12, pady=(0, 10))

        tab_buttons = {}

        def switch(tab_key):
            self.active_explain_tab = tab_key
            for k, btn in tab_buttons.items():
                btn.configure(style="TabActive.TButton" if k == tab_key else "Tab.TButton")
            self._clear(content)
            if tab_key == "how":
                self._fill_tab_how(content, report)
            elif tab_key == "whynot":
                self._fill_tab_whynot(content, report)
            else:
                self._fill_tab_fuzzy(content, report["fuzzy"])

        for key, text_key in (
            ("how", "tab_how"),
            ("whynot", "tab_whynot"),
            ("fuzzy", "tab_fuzzy"),
        ):
            btn = ttk.Button(tab_bar, text=self.tr(text_key), command=lambda k=key: switch(k))
            btn.pack(side="left", padx=(0, 6))
            tab_buttons[key] = btn

        switch(self.active_explain_tab)

    def _rerender_finish(self):
        if self.current_view and self.current_view[0] == "finish":
            self.finish(self.current_view[1], fuzzy_inputs=self.current_view[2])

    def _fill_tab_how(self, parent, report):
        show_id = self.show_tech_ids.get()

        # Bước 1
        tk.Label(parent, text=self.tr("layer1_title"), bg=CARD, fg=ACCENT, font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(2, 2)
        )
        if not report["contexts"] and not report["conflicts"]:
            tk.Label(parent, text=self.tr("layer1_empty"), bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(
                anchor="w", padx=8
            )
        for c in report["conflicts"]:
            tag = f" ({c['rule']})" if show_id else ""
            tk.Label(
                parent,
                text=f"• {self.tr('conflict_tag')} — {c['title']}{tag}: {c['message']}",
                bg=CARD,
                fg=DANGER_INK,
                font=("Segoe UI", 9),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=8)
        for c in report["contexts"]:
            tag = f" ({c['rule']})" if show_id else ""
            tk.Label(
                parent,
                text=f"• {c['title']}{tag}: {c['reason']}",
                bg=CARD,
                fg=INK,
                font=("Segoe UI", 9),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=8)

        # Bước 2
        tk.Label(parent, text=self.tr("layer2_title"), bg=CARD, fg=ACCENT, font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(8, 2)
        )
        if not report["group_hypotheses"]:
            tk.Label(parent, text=self.tr("layer2_empty"), bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(
                anchor="w", padx=8
            )
        for g in report["group_hypotheses"]:
            reasons_txt = "; ".join(g["reasons"])
            if show_id:
                reasons_txt += f"  [{', '.join(g['rules'])}]"
            tk.Label(
                parent,
                text=self.tr("layer2_item", group=g["group"], pct=int(round(g["cf"] * 100)), reasons=reasons_txt),
                bg=CARD,
                fg=INK,
                font=("Segoe UI", 9),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=8, pady=1)

        # Bước 3
        tk.Label(parent, text=self.tr("layer3_title"), bg=CARD, fg=ACCENT, font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(8, 2)
        )
        if not report["results"]:
            tk.Label(
                parent,
                text=self.tr("layer3_empty", threshold=int(SHOW_THRESHOLD * 100)),
                bg=CARD,
                fg=MUTED,
                font=("Segoe UI", 9),
            ).pack(anchor="w", padx=8)
        for item in report["results"]:
            cand_id = f" [{item['candidate_rule']['rule']}]" if show_id else ""
            tk.Label(
                parent,
                text=self.tr(
                    "layer3_cand",
                    name=item["name"],
                    pct=int(round(item["cf"] * 100)),
                    reason=item["candidate_rule"]["reason"] + cand_id,
                ),
                bg=INFO_BG,
                fg=INK,
                font=("Segoe UI", 9, "bold"),
                wraplength=900,
                justify="left",
                padx=6,
                pady=3,
            ).pack(anchor="w", fill="x", pady=(4, 2))
            for st in item["cf_steps"]:
                sign = "+" if st["delta"] > 0 else ""
                color = "#165c32" if st["delta"] > 0 else "#8a2c1c"
                kind_lbl = EVIDENCE_KIND_LABELS.get(st["kind"], st["kind"])
                rule_suffix = f" ({st['rule']})" if show_id else ""
                line = self.tr(
                    "layer3_step",
                    kind=kind_lbl,
                    sign=sign,
                    delta_pct=int(round(st["delta"] * 100)),
                    reason=st["reason"] + rule_suffix,
                    before=int(round(max(0.0, st["cf_before"]) * 100)),
                    after=int(round(max(0.0, st["cf_after"]) * 100)),
                )
                tk.Label(
                    parent,
                    text=line,
                    bg=CARD,
                    fg=color,
                    font=("Segoe UI", 9),
                    wraplength=890,
                    justify="left",
                ).pack(anchor="w", padx=8)

        # Bước 4
        if report["hard_recommendations"]:
            tk.Label(parent, text=self.tr("layer4_title"), bg=CARD, fg=ACCENT, font=("Segoe UI", 10, "bold")).pack(
                anchor="w", pady=(8, 2)
            )
            for rec in report["hard_recommendations"]:
                tag = f" ({rec['rule']})" if show_id else ""
                tk.Label(
                    parent,
                    text=f"• {rec['title']}{tag}: {rec['message']}",
                    bg=CARD,
                    fg=INK,
                    font=("Segoe UI", 9),
                    wraplength=900,
                    justify="left",
                ).pack(anchor="w", padx=8, pady=1)

    def _fill_tab_whynot(self, parent, report):
        items = report.get("why_not", ())
        if not items:
            tk.Label(parent, text=self.tr("whynot_empty"), bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
            return
        for wn in items:
            box = tk.Frame(parent, bg=BG, highlightbackground=EDGE, highlightthickness=1)
            box.pack(fill="x", pady=4)
            tk.Label(
                box,
                text=self.tr("whynot_q", name=wn["name"]),
                bg=BG,
                fg=ACCENT_DARK,
                font=("Segoe UI", 10, "bold"),
            ).pack(anchor="w", padx=10, pady=(6, 2))
            tk.Label(
                box,
                text=self.tr("whynot_reason") + wn["reason"],
                bg=BG,
                fg=INK,
                font=("Segoe UI", 9),
                wraplength=890,
                justify="left",
            ).pack(anchor="w", padx=12)
            if wn.get("how_to_separate"):
                tk.Label(
                    box,
                    text=self.tr("whynot_sep") + wn["how_to_separate"],
                    bg=BG,
                    fg=MUTED,
                    font=("Segoe UI", 9),
                    wraplength=890,
                    justify="left",
                ).pack(anchor="w", padx=12, pady=(1, 6))

    def _fill_tab_fuzzy(self, parent, fuzzy_rep):
        show_id = self.show_tech_ids.get()
        tk.Label(parent, text=self.tr("fuzzy_detail_1"), bg=CARD, fg=ACCENT, font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(2, 2)
        )
        for spec in FUZZY_SPECS:
            key = spec["key"]
            val = fuzzy_rep["inputs"][key]
            mu_map = fuzzy_rep["memberships"][key]
            active_terms = [
                f"{spec['terms'][term][0]} ({int(round(mu * 100))}%)"
                for term, mu in mu_map.items()
                if mu > 0.01
            ]
            unit = spec["unit"]
            sep = "" if unit in ("%", "/10") else " "
            fmt = f"{val:.1f}" if spec["step"] < 1 else f"{int(round(val))}"
            tk.Label(
                parent,
                text=f"• {spec['title']} ({fmt}{sep}{unit}):  " + " · ".join(active_terms),
                bg=CARD,
                fg=INK,
                font=("Segoe UI", 9),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=8)

        tk.Label(parent, text=self.tr("fuzzy_detail_2"), bg=CARD, fg=ACCENT, font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(8, 2)
        )
        for r in fuzzy_rep["severity_rules"]:
            strength = self.tr("fuzzy_strength", pct=int(round(r["alpha"] * 100)))
            tag = f" [{r['rule']}]" if show_id else ""
            tk.Label(
                parent,
                text=f"• {strength}{tag} — {r['description']}",
                bg=CARD,
                fg=INK,
                font=("Segoe UI", 9),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=8)

        tk.Label(parent, text=self.tr("fuzzy_detail_3"), bg=CARD, fg=ACCENT, font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(8, 2)
        )
        for r in fuzzy_rep["outbreak_rules"]:
            strength = self.tr("fuzzy_strength", pct=int(round(r["alpha"] * 100)))
            tag = f" [{r['rule']}]" if show_id else ""
            tk.Label(
                parent,
                text=f"• {strength}{tag} — {r['description']}",
                bg=CARD,
                fg=INK,
                font=("Segoe UI", 9),
                wraplength=900,
                justify="left",
            ).pack(anchor="w", padx=8)

        if fuzzy_rep["context_facts"]:
            tk.Label(parent, text=self.tr("fuzzy_detail_4"), bg=CARD, fg=ACCENT, font=("Segoe UI", 10, "bold")).pack(
                anchor="w", pady=(8, 2)
            )
            for cf_f in fuzzy_rep["context_facts"]:
                tk.Label(
                    parent,
                    text=f"• {cf_f['label']}",
                    bg=CARD,
                    fg="#165c32",
                    font=("Segoe UI", 9),
                ).pack(anchor="w", padx=8)


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
