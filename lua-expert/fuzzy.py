"""Hệ suy diễn Logic mờ Mamdani đánh giá mức độ nghiêm trọng và nguy cơ bùng phát dịch lúa.

Triển khai đầy đủ 4 bước chuẩn của hệ suy diễn mờ Mamdani:
1. Mờ hóa (hàm thuộc hình thang & tam giác).
2. Đánh giá luật mờ (MIN-MAX).
3. Tổng hợp tập mờ đầu ra.
4. Giải mờ theo phương pháp Trọng tâm (Centroid).
Hỗ trợ đầy đủ 2 ngôn ngữ: tiếng Việt ('vi') và tiếng Anh ('en').
"""

from __future__ import annotations

from i18n import FUZZY_OUT_LABELS_EN, FUZZY_RULES_EN, FUZZY_SPECS_EN, group_label

DEFAULT_FUZZY_INPUTS = {
    "ty_le_hai": 20.0,
    "toc_do_lan": 4.5,
    "am_do": 75.0,
    "mat_do_ray": 1.0,
}

FUZZY_SPECS = [
    {
        "key": "ty_le_hai",
        "title": "Tỷ lệ cây / lá bị hại trên ruộng",
        "unit": "%",
        "min": 0.0,
        "max": 100.0,
        "step": 1.0,
        "default": 20.0,
        "why": "Ước lượng diện tích hoặc số khóm bị hại giúp xác định mức vượt ngưỡng phòng trừ hay chỉ cần theo dõi.",
        "terms": {
            "thap": ("Thấp", ("trap", 0.0, 0.0, 6.0, 18.0)),
            "trung_binh": ("Trung bình", ("tri", 10.0, 28.0, 48.0)),
            "cao": ("Cao", ("trap", 38.0, 58.0, 100.0, 100.0)),
        },
    },
    {
        "key": "toc_do_lan",
        "title": "Tốc độ lây lan trong 3–5 ngày qua",
        "unit": "/10",
        "min": 0.0,
        "max": 10.0,
        "step": 0.5,
        "default": 4.5,
        "why": "Tốc độ lan nhanh kết hợp với thời tiết ẩm cao sẽ làm tăng mạnh nguy cơ bùng phát dịch.",
        "terms": {
            "cham": ("Chậm", ("trap", 0.0, 0.0, 2.0, 4.5)),
            "vua": ("Vừa", ("tri", 3.0, 5.0, 7.5)),
            "nhanh": ("Nhanh", ("trap", 6.0, 8.0, 10.0, 10.0)),
        },
    },
    {
        "key": "am_do",
        "title": "Độ ẩm không khí / ẩm độ tán lúa",
        "unit": "%",
        "min": 40.0,
        "max": 100.0,
        "step": 1.0,
        "default": 75.0,
        "why": "Độ ẩm cao (85–100%) là điều kiện rất thuận lợi để bào tử nấm đạo ôn, khô vằn và vi khuẩn bạc lá phát tán.",
        "terms": {
            "kho": ("Khô thoáng", ("trap", 40.0, 40.0, 58.0, 72.0)),
            "vua": ("Trung bình", ("tri", 65.0, 77.0, 86.0)),
            "am_cao": ("Ẩm cao", ("trap", 80.0, 90.0, 100.0, 100.0)),
        },
    },
    {
        "key": "mat_do_ray",
        "title": "Mật độ rầy nâu quan sát được",
        "unit": "con/khóm",
        "min": 0.0,
        "max": 30.0,
        "step": 1.0,
        "default": 1.0,
        "why": "Mật độ rầy nâu dày làm tăng nguy cơ lây truyền bệnh virus và cần ưu tiên trừ rầy kịp thời.",
        "terms": {
            "it": ("Ít", ("trap", 0.0, 0.0, 2.0, 5.0)),
            "trung_binh": ("Trung bình", ("tri", 3.0, 7.0, 13.0)),
            "day": ("Dày (vượt ngưỡng)", ("trap", 10.0, 16.0, 30.0, 30.0)),
        },
    },
]

SPEC_BY_KEY = {spec["key"]: spec for spec in FUZZY_SPECS}

SEVERITY_TERMS = {
    "nhe": ("Nhẹ", ("trap", 0.0, 0.0, 18.0, 34.0)),
    "trung_binh": ("Trung bình", ("tri", 24.0, 46.0, 66.0)),
    "nang": ("Nặng", ("tri", 56.0, 74.0, 88.0)),
    "rat_nang": ("Rất nặng", ("trap", 80.0, 90.0, 100.0, 100.0)),
}

OUTBREAK_TERMS = {
    "thap": ("Thấp", ("trap", 0.0, 0.0, 20.0, 38.0)),
    "trung_binh": ("Trung bình", ("tri", 28.0, 50.0, 72.0)),
    "cao": ("Cao", ("trap", 62.0, 80.0, 100.0, 100.0)),
}


def get_fuzzy_specs(lang: str = "vi") -> list[dict]:
    """Trả về danh sách thông số biến mờ đã địa phương hóa theo ngôn ngữ."""
    if lang != "en":
        return FUZZY_SPECS
    localized = []
    for spec in FUZZY_SPECS:
        tr = FUZZY_SPECS_EN[spec["key"]]
        localized.append(
            {
                **spec,
                "title": tr["title"],
                "unit": tr["unit"],
                "why": tr["why"],
                "terms": {
                    t_key: (tr["terms"][t_key], shape)
                    for t_key, (_lbl, shape) in spec["terms"].items()
                },
            }
        )
    return localized


def trapmf(x: float, a: float, b: float, c: float, d: float) -> float:
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if a <= x < b:
        return 1.0 if b == a else (x - a) / (b - a)
    if c < x <= d:
        return 1.0 if d == c else (d - x) / (d - c)
    return 0.0


def trimf(x: float, a: float, b: float, c: float) -> float:
    if x <= a or x >= c:
        return 1.0 if (x == b and (a == b or b == c)) else 0.0
    if x == b:
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def eval_mf(x: float, shape: tuple) -> float:
    kind = shape[0]
    if kind == "trap":
        return trapmf(x, shape[1], shape[2], shape[3], shape[4])
    if kind == "tri":
        return trimf(x, shape[1], shape[2], shape[3])
    raise ValueError(f"Unknown membership function: {kind}")


def fuzzify_var(key: str, value: float) -> dict[str, float]:
    spec = SPEC_BY_KEY[key]
    clamped = max(spec["min"], min(spec["max"], float(value)))
    return {
        term: round(eval_mf(clamped, shape), 4)
        for term, (_label, shape) in spec["terms"].items()
    }


def describe_fuzzy_value(key: str, value: float, lang: str = "vi") -> str:
    """Mô tả thân thiện độ phù hợp của giá trị mờ (theo %) ngay cạnh thanh trượt."""
    spec = next(s for s in get_fuzzy_specs(lang) if s["key"] == key)
    mu_map = fuzzify_var(key, value)
    active = [
        (spec["terms"][term][0], mu)
        for term, mu in mu_map.items()
        if mu > 0.05
    ]
    active.sort(key=lambda item: item[1], reverse=True)
    if not active:
        return ""
    return " · ".join(f"{label} ({int(round(mu * 100))}%)" for label, mu in active[:2])


SEVERITY_RULES = [
    ("FM_S1", [("ty_le_hai", "thap"), ("toc_do_lan", "cham")], "nhe",
     "Tỷ lệ hại Thấp và tốc độ lan Chậm → Mức độ Nhẹ"),
    ("FM_S2", [("ty_le_hai", "thap"), ("toc_do_lan", "vua")], "nhe",
     "Tỷ lệ hại Thấp và tốc độ lan Vừa → Mức độ Nhẹ"),
    ("FM_S3", [("ty_le_hai", "thap"), ("toc_do_lan", "nhanh")], "trung_binh",
     "Tỷ lệ hại Thấp nhưng tốc độ lan Nhanh → Mức độ Trung bình"),
    ("FM_S4", [("ty_le_hai", "trung_binh"), ("toc_do_lan", "cham")], "trung_binh",
     "Tỷ lệ hại Trung bình và tốc độ lan Chậm → Mức độ Trung bình"),
    ("FM_S5", [("ty_le_hai", "trung_binh"), ("toc_do_lan", "vua")], "trung_binh",
     "Tỷ lệ hại Trung bình và tốc độ lan Vừa → Mức độ Trung bình"),
    ("FM_S6", [("ty_le_hai", "trung_binh"), ("toc_do_lan", "nhanh")], "nang",
     "Tỷ lệ hại Trung bình và tốc độ lan Nhanh → Mức độ Nặng"),
    ("FM_S7", [("ty_le_hai", "trung_binh"), ("am_do", "am_cao")], "nang",
     "Tỷ lệ hại Trung bình kèm độ ẩm Cao → Nâng lên mức Nặng"),
    ("FM_S8", [("ty_le_hai", "cao"), ("toc_do_lan", "cham")], "nang",
     "Tỷ lệ hại Cao và tốc độ lan Chậm → Mức độ Nặng"),
    ("FM_S9", [("ty_le_hai", "cao"), ("toc_do_lan", "vua")], "nang",
     "Tỷ lệ hại Cao và tốc độ lan Vừa → Mức độ Nặng"),
    ("FM_S10", [("ty_le_hai", "cao"), ("toc_do_lan", "nhanh")], "rat_nang",
     "Tỷ lệ hại Cao và tốc độ lan Nhanh → Mức độ Rất nặng"),
    ("FM_S11", [("ty_le_hai", "cao"), ("am_do", "am_cao")], "rat_nang",
     "Tỷ lệ hại Cao kèm độ ẩm Cao → Báo động mức Rất nặng"),
    ("FM_S12", [("mat_do_ray", "day"), ("toc_do_lan", "nhanh")], "rat_nang",
     "Mật độ rầy Dày và tốc độ lan Nhanh → Báo động mức Rất nặng"),
    ("FM_S13", [("mat_do_ray", "day"), ("ty_le_hai", "trung_binh")], "nang",
     "Mật độ rầy Dày kèm tỷ lệ hại Trung bình → Mức độ Nặng"),
]

OUTBREAK_RULES = [
    ("FM_O1", [("am_do", "kho"), ("toc_do_lan", "cham")], "thap",
     "Độ ẩm Khô thoáng và lan Chậm → Nguy cơ bùng phát Thấp"),
    ("FM_O2", [("am_do", "vua"), ("toc_do_lan", "cham")], "thap",
     "Độ ẩm Trung bình và lan Chậm → Nguy cơ bùng phát Thấp"),
    ("FM_O3", [("am_do", "vua"), ("toc_do_lan", "vua")], "trung_binh",
     "Độ ẩm Trung bình và lan Vừa → Nguy cơ bùng phát Trung bình"),
    ("FM_O4", [("am_do", "am_cao"), ("toc_do_lan", "cham")], "trung_binh",
     "Độ ẩm Cao dù lan Chậm → Nguy cơ bùng phát Trung bình"),
    ("FM_O5", [("am_do", "am_cao"), ("toc_do_lan", "vua")], "cao",
     "Độ ẩm Cao và lan Vừa → Nguy cơ bùng phát Cao"),
    ("FM_O6", [("am_do", "am_cao"), ("toc_do_lan", "nhanh")], "cao",
     "Độ ẩm Cao và lan Nhanh → Nguy cơ bùng phát Cao"),
    ("FM_O7", [("toc_do_lan", "nhanh"), ("ty_le_hai", "cao")], "cao",
     "Lan Nhanh và tỷ lệ hại Cao → Nguy cơ bùng phát Cao"),
    ("FM_O8", [("mat_do_ray", "trung_binh"), ("toc_do_lan", "vua")], "trung_binh",
     "Mật độ rầy Trung bình và lan Vừa → Nguy cơ bùng phát Trung bình"),
    ("FM_O9", [("mat_do_ray", "day")], "cao",
     "Mật độ rầy nâu Dày (vượt ngưỡng) → Nguy cơ bùng phát Cao"),
]


def _defuzzify_centroid(
    rules: list,
    memberships: dict[str, dict[str, float]],
    out_terms: dict[str, tuple[str, tuple]],
    out_kind: str,
    lang: str = "vi",
    grid_steps: int = 200,
) -> tuple[float, list[dict]]:
    fired_rules = []
    term_strength: dict[str, float] = {t: 0.0 for t in out_terms}

    for rule_id, conds, out_term, desc_vi in rules:
        alpha = min(memberships[var][term] for var, term in conds)
        if alpha > 1e-4:
            out_lbl = (
                FUZZY_OUT_LABELS_EN[out_kind][out_term]
                if lang == "en"
                else out_terms[out_term][0]
            )
            desc = FUZZY_RULES_EN.get(rule_id, desc_vi) if lang == "en" else desc_vi
            fired_rules.append(
                {
                    "rule": rule_id,
                    "alpha": round(alpha, 3),
                    "output_term": out_term,
                    "output_label": out_lbl,
                    "description": desc,
                }
            )
            if alpha > term_strength[out_term]:
                term_strength[out_term] = alpha

    fired_rules.sort(key=lambda item: item["alpha"], reverse=True)

    if not fired_rules:
        return 35.0, []

    numerator = 0.0
    denominator = 0.0
    step = 100.0 / grid_steps
    for i in range(grid_steps + 1):
        y = i * step
        agg = 0.0
        for term, strength in term_strength.items():
            if strength <= 0.0:
                continue
            clipped = min(strength, eval_mf(y, out_terms[term][1]))
            if clipped > agg:
                agg = clipped
        numerator += y * agg
        denominator += agg

    if denominator <= 1e-9:
        return 35.0, fired_rules
    return round(numerator / denominator, 1), fired_rules


def _dominant_term(
    score: float,
    out_terms: dict[str, tuple[str, tuple]],
    out_kind: str,
    lang: str = "vi",
) -> tuple[str, str]:
    best_term = None
    best_mu = -1.0
    for term, (label_vi, shape) in out_terms.items():
        mu = eval_mf(score, shape)
        if mu > best_mu:
            best_mu = mu
            lbl = FUZZY_OUT_LABELS_EN[out_kind][term] if lang == "en" else label_vi
            best_term = (term, lbl)
    return best_term


def infer_default_fuzzy(codes) -> dict[str, float]:
    code_set = set(codes or ())
    values = dict(DEFAULT_FUZZY_INPUTS)
    if "am_suong" in code_set or "mua_bao" in code_set or "ung" in code_set:
        values["am_do"] = 88.0
    if "ray_nau" in code_set:
        values["mat_do_ray"] = 12.0
    if "sa_day" in code_set and "thua_dam" in code_set:
        values["toc_do_lan"] = 6.0
    return values


def evaluate_fuzzy(
    fuzzy_inputs: dict[str, float] | None = None,
    codes=None,
    lang: str = "vi",
) -> dict:
    is_custom = fuzzy_inputs is not None
    base = infer_default_fuzzy(codes)
    raw = {}
    for spec in FUZZY_SPECS:
        key = spec["key"]
        val = base[key] if not is_custom else fuzzy_inputs.get(key, base[key])
        raw[key] = round(max(spec["min"], min(spec["max"], float(val))), 1)

    memberships = {key: fuzzify_var(key, val) for key, val in raw.items()}

    severity_score, severity_fired = _defuzzify_centroid(
        SEVERITY_RULES, memberships, SEVERITY_TERMS, "severity", lang=lang
    )
    outbreak_score, outbreak_fired = _defuzzify_centroid(
        OUTBREAK_RULES, memberships, OUTBREAK_TERMS, "outbreak", lang=lang
    )

    sev_term, sev_label = _dominant_term(severity_score, SEVERITY_TERMS, "severity", lang=lang)
    out_term, out_label = _dominant_term(outbreak_score, OUTBREAK_TERMS, "outbreak", lang=lang)

    context_facts = []
    if memberships["am_do"]["am_cao"] >= 0.45:
        pct = int(round(memberships["am_do"]["am_cao"] * 100))
        lbl = (
            f"High canopy humidity ({raw['am_do']:.0f}%, match {pct}%)"
            if lang == "en"
            else f"Độ ẩm tán lúa ở mức cao ({raw['am_do']:.0f}%, mức phù hợp {pct}%)"
        )
        context_facts.append(
            {"var": "am_do", "level": "am_cao", "mu": memberships["am_do"]["am_cao"], "label": lbl}
        )
    if memberships["mat_do_ray"]["day"] >= 0.45:
        pct = int(round(memberships["mat_do_ray"]["day"] * 100))
        lbl = (
            f"Dense brown planthopper population ({raw['mat_do_ray']:.0f}/hill, match {pct}%)"
            if lang == "en"
            else f"Mật độ rầy nâu dày vượt ngưỡng ({raw['mat_do_ray']:.0f} con/khóm, mức phù hợp {pct}%)"
        )
        context_facts.append(
            {"var": "mat_do_ray", "level": "day", "mu": memberships["mat_do_ray"]["day"], "label": lbl}
        )
    elif memberships["mat_do_ray"]["trung_binh"] >= 0.5:
        pct = int(round(memberships["mat_do_ray"]["trung_binh"] * 100))
        lbl = (
            f"Moderate brown planthopper presence ({raw['mat_do_ray']:.0f}/hill, match {pct}%)"
            if lang == "en"
            else f"Mật độ rầy nâu ở mức trung bình ({raw['mat_do_ray']:.0f} con/khóm, mức phù hợp {pct}%)"
        )
        context_facts.append(
            {"var": "mat_do_ray", "level": "trung_binh", "mu": memberships["mat_do_ray"]["trung_binh"], "label": lbl}
        )
    if memberships["toc_do_lan"]["nhanh"] >= 0.5:
        pct = int(round(memberships["toc_do_lan"]["nhanh"] * 100))
        lbl = (
            f"Rapid field spread ({raw['toc_do_lan']:.1f}/10, match {pct}%)"
            if lang == "en"
            else f"Tốc độ lây lan trên ruộng nhanh ({raw['toc_do_lan']:.1f}/10, mức phù hợp {pct}%)"
        )
        context_facts.append(
            {"var": "toc_do_lan", "level": "nhanh", "mu": memberships["toc_do_lan"]["nhanh"], "label": lbl}
        )

    return {
        "is_custom": is_custom,
        "inputs": raw,
        "memberships": memberships,
        "severity_score": severity_score,
        "severity_term": sev_term,
        "severity_label": sev_label,
        "outbreak_score": outbreak_score,
        "outbreak_term": out_term,
        "outbreak_label": out_label,
        "severity_rules": severity_fired,
        "outbreak_rules": outbreak_fired,
        "context_facts": context_facts,
    }


def fuzzy_action_guidance(
    group: str,
    severity_term: str,
    outbreak_term: str,
    lang: str = "vi",
) -> dict:
    """Khuyến nghị hành động dựa trên Nhóm nguyên nhân + Mức độ nghiêm trọng + Nguy cơ bùng phát."""
    grp_lbl = group_label(group, lang)
    if lang == "en":
        if group == "Phi sinh học":
            if severity_term in ("nang", "rat_nang"):
                return {
                    "urgency": "Urgent soil/water correction (do NOT spray disease pesticides)",
                    "summary": (
                        "Severe abiotic stress. Correct water, soil acidity/salinity, or nutrition immediately "
                        "(drain to aerate roots, flush salts/acid, or apply lime/nutrients); never spray fungicides or bactericides."
                    ),
                }
            return {
                "urgency": "Adjust water and nutrient management",
                "summary": (
                    "Mild to moderate abiotic disorder. Regulate water, balance soil lime or fertilizer, "
                    "and check new root and leaf recovery after 5–7 days."
                ),
            }
        if group == "Virus":
            if severity_term in ("nang", "rat_nang") or outbreak_term == "cao":
                return {
                    "urgency": "Viral outbreak alert — Area-wide planthopper control",
                    "summary": (
                        "Viral infections have no chemical cure. Prioritize immediate brown planthopper control to protect nearby fields "
                        "and uproot/bury infected clumps (consult plant protection officers if severe damage warrants replanting)."
                    ),
                }
            return {
                "urgency": "Remove early infection sources and monitor vectors",
                "summary": (
                    "Damage is still localized. Uproot and bury infected hills immediately, avoid adding nitrogen, "
                    "and monitor brown planthopper counts every 2–3 days."
                ),
            }
        if severity_term == "rat_nang":
            return {
                "urgency": "Immediate intervention required (well above threshold)",
                "summary": (
                    f"Critical severity with rapid spread risk. Stop nitrogen right away and apply targeted {grp_lbl.lower()} "
                    "treatment following label directions, then re-inspect after 5–7 days."
                ),
            }
        if severity_term == "nang" or (severity_term == "trung_binh" and outbreak_term == "cao"):
            return {
                "urgency": "Early targeted treatment recommended",
                "summary": (
                    f"This {grp_lbl.lower()} disease has reached action threshold or faces high outbreak risk. "
                    "Combine stopping nitrogen, regulating field water, and applying recommended targeted control."
                ),
            }
        if severity_term == "trung_binh":
            return {
                "urgency": "Cultural management and close 2–3 day monitoring",
                "summary": (
                    "Prioritize stopping nitrogen, improving field aeration, and checking lesions again in 2–3 days; "
                    "spray only if spots keep expanding or humid overcast weather persists."
                ),
            }
        return {
            "urgency": "Monitor closely and manage culturally",
            "summary": (
                "Severity is still mild, so broad chemical spraying is not yet necessary. "
                "Avoid excess nitrogen, remove isolated heavily damaged leaves, and scout the field regularly."
            ),
        }

    # Tiếng Việt thuần
    if group == "Phi sinh học":
        if severity_term in ("nang", "rat_nang"):
            return {
                "urgency": "Cần cải tạo đất / nước ngay (không phun thuốc trừ bệnh)",
                "summary": (
                    "Tổn thương nặng do đất, nước hoặc dinh dưỡng. Cần xử lý ngay (rút nước nứt chân chim, "
                    "rửa phèn/mặn hoặc bón đúng chất thiếu), tuyệt đối không phun thuốc trừ nấm hay vi khuẩn."
                ),
            }
        return {
            "urgency": "Điều chỉnh nước tưới và phân bón",
            "summary": (
                "Rối loạn đất, nước hoặc dinh dưỡng ở mức nhẹ đến trung bình. Điều tiết nước, bón vôi hoặc "
                "phân cân đối rồi theo dõi phục hồi rễ và lá non sau 5–7 ngày."
            ),
        }

    if group == "Virus":
        if severity_term in ("nang", "rat_nang") or outbreak_term == "cao":
            return {
                "urgency": "Cảnh báo lây lan mạnh — Tập trung trừ rầy diện rộng",
                "summary": (
                    "Bệnh virus không có thuốc đặc trị. Cần ưu tiên dập mật độ rầy nâu ngay để bảo vệ ruộng kế cận, "
                    "nhổ vùi bụi bệnh (nếu thiệt hại quá nặng nên hỏi cán bộ bảo vệ thực vật phương án làm lại)."
                ),
            }
        return {
            "urgency": "Cắt nguồn lây sớm (nhổ vùi bụi bệnh và theo dõi rầy)",
            "summary": (
                "Tỷ lệ bệnh còn ít. Nhổ vùi ngay từng khóm bệnh, không bón thêm đạm kích lá và kiểm tra "
                "mật độ rầy nâu định kỳ 2–3 ngày/lần."
            ),
        }

    if severity_term == "rat_nang":
        return {
            "urgency": "Cần xử lý ngay (vượt xa ngưỡng phòng trừ)",
            "summary": (
                f"Mức độ rất nặng và có nguy cơ lan rộng nhanh. Ngưng bón đạm ngay, phun hoạt chất đặc trị "
                f"đúng nhóm {group.lower()} theo khuyến cáo và kiểm tra lại ruộng sau 5–7 ngày."
            ),
        }
    if severity_term == "nang" or (severity_term == "trung_binh" and outbreak_term == "cao"):
        return {
            "urgency": "Nên can thiệp phòng trừ sớm",
            "summary": (
                f"Bệnh nhóm {group.lower()} đã tới ngưỡng cần xử lý hoặc có nguy cơ bùng phát cao. "
                "Kết hợp ngưng đạm, điều tiết nước hợp lý và phun hoạt chất đặc trị theo hướng dẫn địa phương."
            ),
        }
    if severity_term == "trung_binh":
        return {
            "urgency": "Ưu tiên biện pháp canh tác và theo dõi sát 2–3 ngày",
            "summary": (
                "Ngưng bón đạm, giữ ruộng thoáng, điều tiết nước và kiểm tra lại ổ bệnh sau 2–3 ngày; "
                "chỉ phun thuốc đặc trị nếu vết bệnh tiếp tục lan rộng hoặc trời vẫn ẩm, âm u."
            ),
        }
    return {
        "urgency": "Theo dõi thường xuyên và điều chỉnh canh tác",
        "summary": (
            "Mức độ còn nhẹ, chưa cần phun thuốc hóa học đại trà. Tập trung ngưng bón thừa đạm, "
            "tỉa bỏ ổ bệnh cục bộ và thăm đồng thường xuyên."
        ),
    }
