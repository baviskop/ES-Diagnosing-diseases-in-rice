"""Hệ chuyên gia lai chẩn đoán bệnh lúa (hỗ trợ song ngữ Việt – Anh).

Kiến trúc suy diễn tiến 4 tầng bằng Experta kết hợp:
- Tầng 1 (salience 100..90): Quy tắc cứng kiểm tra mâu thuẫn sinh học & suy diễn bối cảnh.
- Tầng 2 (salience 82..80): Suy diễn giả thuyết nhóm tác nhân (Nấm / Vi khuẩn / Virus / Phi sinh học).
- Tầng 3 (salience 70..50): Kích hoạt ứng viên bệnh bằng quy tắc bắt buộc (required / required_any),
  thu thập bằng chứng MYCIN CF, cầu nối từ Logic mờ Mamdani, 15 luật tách cặp dễ nhầm và phát hiện đồng nhiễm.
- Tầng 4 (salience 30..18): Tổng hợp CF chuẩn MYCIN, sinh khuyến nghị an toàn và mức độ hành động mờ.
"""

import collections
import collections.abc

collections.Mapping = collections.abc.Mapping
collections.MutableMapping = collections.abc.MutableMapping
collections.Sequence = collections.abc.Sequence

import json
from functools import reduce
from pathlib import Path

from experta import AND, AS, Fact, KnowledgeEngine, L, MATCH, NOT, OR, Rule

from fuzzy import evaluate_fuzzy, fuzzy_action_guidance
from i18n import (
    code_label,
    group_label,
    localize_disease,
    localize_evidence_reason,
    rule_friendly_title,
)
from questions import (
    CODE_LABELS,
    EARLY_STAGES,
    LESION_CODES,
    PANICLE_CODES,
)

DATA_PATH = Path(__file__).resolve().parent / "data" / "diseases.json"
SHOW_THRESHOLD = 0.50
CAP = 0.95

_ENGINE_CACHE: dict[str, type] = {}

HUMIDITY_FAVORED_DISEASES = {
    "DAO_ON_LA",
    "DAO_ON_CO_BONG",
    "KHO_VAN",
    "THOI_BE",
    "HOA_CUC",
    "LEM_LEP",
    "BAC_LA",
    "DOM_SOC_VK",
}

VIRUS_DISEASES = {"VANG_LUN", "LUN_XOAN", "LUA_CO"}
NITROGEN_SENSITIVE_DISEASES = {
    "DAO_ON_LA",
    "DAO_ON_CO_BONG",
    "KHO_VAN",
    "HOA_CUC",
    "BAC_LA",
}


# ===================================================================== CÁC LOẠI FACT
class Co(Fact):
    """Một mã triệu chứng hoặc điều kiện ruộng đã chọn (hoặc suy diễn)."""


class FuzzyFact(Fact):
    """Fact ngữ cảnh trích xuất từ hệ suy diễn Logic mờ Mamdani."""


class FuzzySeverity(Fact):
    """Kết quả giải mờ Mức độ nghiêm trọng và Nguy cơ bùng phát."""


class CanhBaoMauThuan(Fact):
    """Cảnh báo từ quy tắc cứng phát hiện mâu thuẫn sinh học đầu vào."""


class BoiCanh(Fact):
    """Fact trung gian Tầng 1 về bối cảnh dịch tễ / môi trường."""


class NghiNhom(Fact):
    """Fact trung gian Tầng 2 về giả thuyết nhóm tác nhân gây hại."""


class UngVien(Fact):
    """Fact Tầng 3a: bệnh đã thỏa mãn toàn bộ điều kiện bắt buộc."""


class BangChung(Fact):
    """Fact Tầng 3b/3c: một bằng chứng Certainty Factor (+ hoặc -) cho ứng viên."""


class DaTongHop(Fact):
    """Cờ đánh dấu đã hoàn tất tổng hợp CF ở Tầng 4."""


class KetLuan(Fact):
    """Fact Tầng 4: kết luận bệnh đạt ngưỡng hiển thị."""


class DongNhiem(Fact):
    """Fact Tầng 4: phát hiện khả năng đồng nhiễm >= 2 bệnh khác nhóm tác nhân."""


class KhuyenNghiCung(Fact):
    """Fact Tầng 4: khuyến nghị / cảnh báo từ quy tắc cứng an toàn."""


# ===================================================================== TOÁN HỌC MYCIN CF
def combine_cf(cf1: float, cf2: float) -> float:
    """Công thức kết hợp Certainty Factor kinh điển của MYCIN."""
    a = max(-0.95, min(0.95, float(cf1)))
    b = max(-0.95, min(0.95, float(cf2)))
    if a == 0.0:
        return b
    if b == 0.0:
        return a
    if a > 0.0 and b > 0.0:
        return a + b * (1.0 - a)
    if a < 0.0 and b < 0.0:
        return a + b * (1.0 + a)
    denom = 1.0 - min(abs(a), abs(b))
    if denom <= 1e-6:
        return 0.0
    return (a + b) / denom


def _or_literals(codes):
    return reduce(lambda a, b: a | b, (L(c) for c in sorted(codes)))


def load_diseases(path=DATA_PATH):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _bind(engine_cls, name, rule):
    rule._name = name
    setattr(engine_cls, name, rule)


def _all_required_entries(disease: dict) -> list[dict]:
    entries = list(disease.get("required", ()))
    for group in disease.get("required_any", ()):
        entries.extend(group)
    return entries


def _disease_key(diseases: list[dict]) -> str:
    return json.dumps(diseases, sort_keys=True, ensure_ascii=False)


# ===================================================================== ĐỊA PHƯƠNG HÓA THÔNG ĐIỆP ENGINE
_CONTEXT_TEXT = {
    "T1_SUY_KHONG_CO_VET": (
        "Không ghi nhận vết bệnh giới hạn rõ trên lá/bẹ nên hệ thống xác nhận mặt lá không có vết bệnh riêng lẻ.",
        "No distinct leaf or sheath lesions were selected, so the system confirmed the absence of discrete spots.",
    ),
    "T1_BOI_CANH_NAM": (
        "Điều kiện ẩm cao, sạ dày hoặc bón thừa đạm thuận lợi cho nấm bệnh phát sinh.",
        "High humidity, dense planting, or excess nitrogen creates favorable conditions for fungal diseases.",
    ),
    "T1_BOI_CANH_VI_KHUAN": (
        "Mưa bão làm xây xát lá, có giọt dịch đục vàng hoặc độ ẩm cao thuận lợi cho bệnh vi khuẩn.",
        "Storms causing leaf wounds, bacterial ooze, or high humidity favor bacterial diseases.",
    ),
    "T1_BOI_CANH_VIRUS": (
        "Ghi nhận sự hiện diện của rầy nâu — môi giới truyền các bệnh virus trên lúa.",
        "Brown planthoppers detected — the insect vector that transmits rice viral diseases.",
    ),
    "T1_BOI_CANH_DAT_RE": (
        "Có dấu hiệu bất lợi từ đất, nước hoặc bộ rễ nên hệ thống xét thêm nhóm rối loạn phi sinh học.",
        "Soil, water, or root stress factors detected — evaluating abiotic disorders alongside diseases.",
    ),
}

_GROUP_REASON_TEXT = {
    "T2_NHOM_NAM_TRIEU_CHUNG": (
        "Xuất hiện tổn thương đặc trưng của nấm (vết thoi, đốm tròn, vằn bẹ, thắt cổ bông, cục hoa cúc hoặc mục ruột thân)",
        "Typical fungal symptoms observed (spindle/round lesions, sheath blotches, neck constriction, smut balls, or inner stem rot)",
    ),
    "T2_NHOM_NAM_BOI_CANH": (
        "Bối cảnh ẩm sương, sạ dày hoặc thừa đạm củng cố nhóm nấm",
        "Humid weather, dense canopy, or excess nitrogen reinforces fungal suspicion",
    ),
    "T2_NHOM_VK_TRIEU_CHUNG": (
        "Có dấu hiệu đặc trưng vi khuẩn (vết gợn sóng mép lá, sọc trong giữa gân, giọt dịch đục hoặc mạ héo xanh)",
        "Typical bacterial signs observed (wavy leaf margins, translucent interveinal streaks, bacterial ooze, or seedling wilt)",
    ),
    "T2_NHOM_VK_BOI_CANH": (
        "Mưa bão, giọt dịch vi khuẩn hoặc ẩm cao củng cố nhóm vi khuẩn",
        "Recent storms, bacterial ooze, or high humidity reinforces bacterial suspicion",
    ),
    "T2_NHOM_VIRUS_TRIEU_CHUNG": (
        "Cây lùn rõ kèm biến dạng lá xoắn, vàng cam từ chóp hoặc đẻ rất nhiều chồi nhỏ như bụi cỏ",
        "Distinct stunting combined with twisted leaves, tip-down yellowing, or dense grass-like tillers",
    ),
    "T2_NHOM_VIRUS_RAY": (
        "Có rầy nâu môi giới đi kèm triệu chứng lùn, biến dạng",
        "Brown planthopper vector accompanies stunting and leaf deformity",
    ),
    "T2_NHOM_PHI_SINH_HOC": (
        "Tổn thương gắn với đất, nước, rễ hoặc đổi màu đều không có vết bệnh giới hạn rõ",
        "Damage linked to soil/water/root stress or uniform discoloration without distinct lesions",
    ),
}


def _format_conflict(rule: str, code: str, lang: str) -> str:
    lbl = code_label(code, CODE_LABELS.get(code, code), lang)
    if rule == "T1_HARD_CONFLICT_STAGE_PANICLE":
        if lang == "en":
            return (
                f"Seedling or tillering rice has not headed yet — the system automatically excluded "
                f"the panicle/grain symptom '{lbl}' to avoid an impossible diagnosis."
            )
        return (
            f"Lúa ở giai đoạn mạ hoặc đẻ nhánh chưa trỗ bông — hệ thống đã tự động loại bỏ "
            f"dấu hiệu trên bông/hạt '{lbl}' để tránh chẩn đoán sai lệch."
        )
    if lang == "en":
        return (
            "You selected both 'Panicles and grains appear normal' and a specific panicle/grain symptom — "
            "the system prioritized the specific symptom observed."
        )
    return (
        "Bạn vừa chọn 'Bông và hạt chưa thấy khác thường' vừa chọn dấu hiệu cụ thể trên bông/hạt — "
        "hệ thống ưu tiên dấu hiệu cụ thể đã quan sát được."
    )


def _format_hard_rec(rule: str, payload: dict, lang: str) -> str:
    if rule == "T4_HARD_VIRUS_NO_CHEMICAL":
        if lang == "en":
            return (
                "Do NOT spray fungicides or bactericides and avoid extra nitrogen — viral diseases have no chemical cure; "
                "focus on uprooting infected clumps and controlling brown planthoppers."
            )
        return (
            "Tuyệt đối không phun thuốc trừ nấm hay vi khuẩn và không bón đạm kích xanh — "
            "bệnh virus không chữa được bằng thuốc, chỉ nhổ vùi bụi bệnh và quản lý rầy nâu."
        )
    if rule == "T4_HARD_ABIOTIC_NO_PESTICIDE":
        if lang == "en":
            return (
                "Do NOT spray disease pesticides when the root cause is soil, water, or nutrition — "
                "correct water drainage, lime, or fertilizer balance instead."
            )
        return (
            "Không phun thuốc trừ bệnh khi nguyên nhân do đất, nước hoặc thiếu dinh dưỡng — "
            "cần tập trung rút nước, rửa phèn/mặn, bón vôi hoặc bổ sung đúng chất thiếu."
        )
    if rule == "T4_HARD_BACTERIA_NO_FUNGICIDE":
        if lang == "en":
            return (
                "Avoid fungal-only sprays (such as tricyclazole) — use an approved bactericide if needed "
                "and avoid walking through wet foliage."
            )
        return (
            "Không dùng thuốc đặc trị nấm đơn thuần (như tricyclazole) — cần dùng hoạt chất chuyên trừ "
            "vi khuẩn được phép và tránh đi lại lay lá khi ruộng đang ướt."
        )
    if rule == "T4_HARD_BLAST_TO_NECK_ALERT":
        if lang == "en":
            return (
                "Leaf blast during booting or heading carries a high risk of spreading into Neck blast, "
                "which causes white empty panicles — plan preventive sprays before and right after heading."
            )
        return (
            "Đạo ôn lá xuất hiện lúc làm đòng hoặc trỗ rất dễ chuyển thành đạo ôn cổ bông gây trắng bông — "
            "cần chủ động phun phòng đón đòng và ngay sau trỗ."
        )
    if rule == "T4_HARD_STOP_NITROGEN":
        if lang == "en":
            return (
                "Excess nitrogen accelerates this disease — stop applying urea and nitrogen-rich foliar sprays immediately."
            )
        return (
            "Ruộng đang bón thừa đạm — cần ngưng ngay phân đạm (ure) và phân bón lá giàu đạm để chặn vết bệnh lan nhanh."
        )
    if rule == "T4_HARD_BPH_VECTOR_URGENT":
        if lang == "en":
            return (
                "Brown planthoppers are present alongside a viral disease — control planthoppers promptly "
                "at local thresholds together with uprooting infected hills to stop field-wide spread."
            )
        return (
            "Phát hiện rầy nâu đi kèm bệnh virus — cần dập rầy theo ngưỡng khuyến cáo địa phương "
            "kết hợp nhổ vùi cây bệnh để chặn dịch lan sang ruộng lân cận."
        )
    if rule == "T4_HARD_CO_INFECTION":
        summary = payload.get("summary", "")
        if lang == "en":
            return (
                f"Symptoms match multiple distinct cause groups at once ({summary}). "
                "Prioritize the more urgent threat first or ask a plant protection officer before mixing treatments."
            )
        return (
            f"Ruộng có đủ dấu hiệu đặc trưng của nhiều nhóm nguyên nhân cùng lúc ({summary}). "
            "Nên ưu tiên xử lý tác nhân nguy hiểm hơn trước hoặc hỏi cán bộ bảo vệ thực vật trước khi phối trộn thuốc."
        )
    if rule == "T4_HARD_FUZZY_ACTION":
        guide = fuzzy_action_guidance(
            payload["group"], payload["sev"], payload["out"], lang=lang
        )
        sev_lbl = payload["sev_lbl"]
        if lang == "en":
            return f"Field severity ({sev_lbl}): {guide['urgency']} — {guide['summary']}"
        return f"Mức độ trên ruộng ({sev_lbl}): {guide['urgency']} — {guide['summary']}"
    return ""


# ===================================================================== XÂY DỰNG BỘ SUY DIỄN 4 TẦNG
def build_engine_class(diseases: list[dict]):
    by_id = {item["id"]: item for item in diseases}
    early_lit = _or_literals(EARLY_STAGES)
    panicle_lit = _or_literals(PANICLE_CODES)
    lesion_lit = _or_literals(LESION_CODES)
    panicle_symptom_only = _or_literals(
        {"co_bong_thot", "bong_bac", "bong_nghen", "hat_lem", "hat_hoa_cuc"}
    )

    class LuaEngine(KnowledgeEngine):
        # ----------------------------------------------------- TẦNG 1
        @Rule(
            Co(code=early_lit),
            AS.bad << Co(code=panicle_lit),
            salience=100,
        )
        def T1_HARD_CONFLICT_STAGE_PANICLE(self, bad):
            code = bad["code"]
            self.retract(bad)
            self.declare(
                CanhBaoMauThuan(
                    rule="T1_HARD_CONFLICT_STAGE_PANICLE",
                    code=code,
                )
            )

        @Rule(
            AS.no_pan << Co(code="khong_hai_bong"),
            Co(code=panicle_symptom_only),
            salience=99,
        )
        def T1_HARD_CONFLICT_NO_PANICLE(self, no_pan):
            self.retract(no_pan)
            self.declare(
                CanhBaoMauThuan(
                    rule="T1_HARD_CONFLICT_NO_PANICLE",
                    code="khong_hai_bong",
                )
            )

        @Rule(
            NOT(Co(code="khong_co_vet")),
            NOT(Co(code=lesion_lit)),
            salience=95,
        )
        def T1_SUY_KHONG_CO_VET(self):
            self.declare(Co(code="khong_co_vet"))
            self.declare(BoiCanh(tag="khong_co_vet_tu_dong", rule="T1_SUY_KHONG_CO_VET"))

        @Rule(
            OR(
                Co(code="am_suong"),
                Co(code="sa_day"),
                Co(code="thua_dam"),
                FuzzyFact(var="am_do", level="am_cao"),
            ),
            NOT(BoiCanh(tag="moi_truong_nam")),
            salience=90,
        )
        def T1_BOI_CANH_NAM(self):
            self.declare(BoiCanh(tag="moi_truong_nam", rule="T1_BOI_CANH_NAM"))

        @Rule(
            OR(
                Co(code="mua_bao"),
                Co(code="gion_dich"),
                AND(Co(code="thua_dam"), FuzzyFact(var="am_do", level="am_cao")),
            ),
            NOT(BoiCanh(tag="moi_truong_vi_khuan")),
            salience=90,
        )
        def T1_BOI_CANH_VI_KHUAN(self):
            self.declare(BoiCanh(tag="moi_truong_vi_khuan", rule="T1_BOI_CANH_VI_KHUAN"))

        @Rule(
            OR(
                Co(code="ray_nau"),
                FuzzyFact(var="mat_do_ray", level="day"),
                FuzzyFact(var="mat_do_ray", level="trung_binh"),
            ),
            NOT(BoiCanh(tag="moi_gioi_virus")),
            salience=90,
        )
        def T1_BOI_CANH_VIRUS(self):
            self.declare(BoiCanh(tag="moi_gioi_virus", rule="T1_BOI_CANH_VIRUS"))

        @Rule(
            OR(
                Co(code="rom_chua_phan"),
                Co(code="dat_phen"),
                Co(code="dat_man"),
                Co(code="ung"),
                Co(code="re_den"),
                Co(code="re_thoi_hoi"),
                Co(code="re_vang_phinh"),
                Co(code="bo_phan_re"),
            ),
            NOT(BoiCanh(tag="ap_luc_dat_re")),
            salience=90,
        )
        def T1_BOI_CANH_DAT_RE(self):
            self.declare(BoiCanh(tag="ap_luc_dat_re", rule="T1_BOI_CANH_DAT_RE"))

        # ----------------------------------------------------- TẦNG 2
        @Rule(
            Co(
                code=_or_literals(
                    {
                        "vet_thoi",
                        "vet_tron",
                        "van_bau_duc",
                        "vet_be_dong",
                        "co_bong_thot",
                        "hat_hoa_cuc",
                        "hat_lem",
                        "long_trong_thoi",
                    }
                )
            ),
            NOT(NghiNhom(group="Nấm", rule="T2_NHOM_NAM_TRIEU_CHUNG")),
            salience=82,
        )
        def T2_NHOM_NAM_TRIEU_CHUNG(self):
            self.declare(NghiNhom(group="Nấm", cf=0.55, rule="T2_NHOM_NAM_TRIEU_CHUNG"))

        @Rule(
            NghiNhom(group="Nấm", rule="T2_NHOM_NAM_TRIEU_CHUNG"),
            BoiCanh(tag="moi_truong_nam"),
            NOT(NghiNhom(group="Nấm", rule="T2_NHOM_NAM_BOI_CANH")),
            salience=80,
        )
        def T2_NHOM_NAM_BOI_CANH(self):
            self.declare(NghiNhom(group="Nấm", cf=0.25, rule="T2_NHOM_NAM_BOI_CANH"))

        @Rule(
            Co(code=_or_literals({"gion_dich", "soc_gon_song", "soc_giua_gan", "ma_heo"})),
            NOT(NghiNhom(group="Vi khuẩn", rule="T2_NHOM_VK_TRIEU_CHUNG")),
            salience=82,
        )
        def T2_NHOM_VK_TRIEU_CHUNG(self):
            self.declare(NghiNhom(group="Vi khuẩn", cf=0.55, rule="T2_NHOM_VK_TRIEU_CHUNG"))

        @Rule(
            NghiNhom(group="Vi khuẩn", rule="T2_NHOM_VK_TRIEU_CHUNG"),
            BoiCanh(tag="moi_truong_vi_khuan"),
            NOT(NghiNhom(group="Vi khuẩn", rule="T2_NHOM_VK_BOI_CANH")),
            salience=80,
        )
        def T2_NHOM_VK_BOI_CANH(self):
            self.declare(NghiNhom(group="Vi khuẩn", cf=0.28, rule="T2_NHOM_VK_BOI_CANH"))

        @Rule(
            Co(code="lun"),
            Co(code=_or_literals({"la_xoan", "la_vang_tu_chop", "nhieu_choi"})),
            NOT(NghiNhom(group="Virus", rule="T2_NHOM_VIRUS_TRIEU_CHUNG")),
            salience=82,
        )
        def T2_NHOM_VIRUS_TRIEU_CHUNG(self):
            self.declare(NghiNhom(group="Virus", cf=0.60, rule="T2_NHOM_VIRUS_TRIEU_CHUNG"))

        @Rule(
            NghiNhom(group="Virus", rule="T2_NHOM_VIRUS_TRIEU_CHUNG"),
            BoiCanh(tag="moi_gioi_virus"),
            NOT(NghiNhom(group="Virus", rule="T2_NHOM_VIRUS_RAY")),
            salience=80,
        )
        def T2_NHOM_VIRUS_RAY(self):
            self.declare(NghiNhom(group="Virus", cf=0.32, rule="T2_NHOM_VIRUS_RAY"))

        @Rule(
            OR(
                BoiCanh(tag="ap_luc_dat_re"),
                AND(
                    Co(code="khong_co_vet"),
                    Co(code=_or_literals({"vang_deu", "chay_chop", "la_do_tim", "la_non_soc_trang"})),
                ),
            ),
            NOT(NghiNhom(group="Phi sinh học", rule="T2_NHOM_PHI_SINH_HOC")),
            salience=82,
        )
        def T2_NHOM_PHI_SINH_HOC(self):
            self.declare(NghiNhom(group="Phi sinh học", cf=0.55, rule="T2_NHOM_PHI_SINH_HOC"))

        # ----------------------------------------------------- TẦNG 4a: TỔNG HỢP CF & ĐỒNG NHIỄM
        @Rule(NOT(DaTongHop()), salience=30)
        def T4_TONG_HOP_CF(self):
            self.declare(DaTongHop())
            candidates = {}
            for fact in self.facts.values():
                if isinstance(fact, UngVien):
                    candidates[fact["disease"]] = {
                        "group": fact["group"],
                        "rule": fact["rule"],
                    }

            evidences_by_disease = {did: [] for did in candidates}
            for fact in self.facts.values():
                if isinstance(fact, BangChung) and fact["disease"] in evidences_by_disease:
                    evidences_by_disease[fact["disease"]].append(
                        {
                            "rule": fact["rule"],
                            "disease": fact["disease"],
                            "delta": float(fact["cf"]),
                            "kind": fact["kind"],
                            "code": fact.get("code", ""),
                            "reason_vi": fact["reason"],
                        }
                    )

            candidate_groups = {info["group"] for info in candidates.values()}
            cross_group_codes = {}
            if len(candidate_groups) >= 2:
                for did, cinfo in candidates.items():
                    d_info = by_id[did]
                    pos_codes = {e["code"] for e in _all_required_entries(d_info)}
                    pos_codes |= {
                        e["code"]
                        for e in d_info.get("support", ())
                        if e["weight"] >= 0.12 and not e["code"].startswith("stage_")
                    }
                    cross_group_codes[did] = (cinfo["group"], pos_codes)

            self._cf_details = {}
            ranked_internal = []
            for did, ev_list in evidences_by_disease.items():
                order = {"req": 0, "req_any": 1, "sup": 2, "fuzzy": 3, "exc": 4, "tach": 5}
                ev_list.sort(key=lambda x: (order.get(x["kind"], 9), -abs(x["delta"])))

                my_group = candidates[did]["group"]
                other_group_req_codes = set()
                for odid, (ogroup, oreq) in cross_group_codes.items():
                    if odid != did and ogroup != my_group:
                        other_group_req_codes |= oreq

                cf = 0.0
                steps = []
                for ev in ev_list:
                    eff_delta = ev["delta"]
                    softened = False
                    if (
                        ev["kind"] == "exc"
                        and eff_delta < 0
                        and ev["code"] in other_group_req_codes
                    ):
                        eff_delta = round(eff_delta * 0.25, 3)
                        softened = True
                    before = cf
                    cf = combine_cf(cf, eff_delta)
                    steps.append(
                        {
                            "rule": ev["rule"],
                            "disease": did,
                            "kind": ev["kind"],
                            "code": ev["code"],
                            "delta": round(eff_delta, 3),
                            "cf_before": round(before, 3),
                            "cf_after": round(cf, 3),
                            "reason_vi": ev["reason_vi"],
                            "softened": softened,
                        }
                    )

                final_cf = max(-1.0, min(CAP, cf))
                self._cf_details[did] = {
                    "cf": round(final_cf, 3),
                    "steps": steps,
                    "candidate_rule": candidates[did],
                }
                if final_cf >= SHOW_THRESHOLD:
                    ranked_internal.append((did, my_group, round(final_cf, 3)))

            ranked_internal.sort(key=lambda x: x[2], reverse=True)
            top3 = ranked_internal[:3]
            for rank, (did, grp, score) in enumerate(top3, start=1):
                self.declare(KetLuan(disease=did, group=grp, cf=score, rank=rank))

            top_groups = {grp for _, grp, _ in top3}
            if len(top3) >= 2 and len(top_groups) >= 2:
                self.declare(
                    DongNhiem(
                        diseases=",".join(d for d, _, _ in top3[:2]),
                    )
                )

        # ----------------------------------------------------- TẦNG 4b: QUY TẮC CỨNG AN TOÀN
        @Rule(KetLuan(disease=MATCH.did, group="Virus"), salience=20)
        def T4_HARD_VIRUS_NO_CHEMICAL(self, did):
            self.declare(KhuyenNghiCung(rule="T4_HARD_VIRUS_NO_CHEMICAL", level="danger", disease=did))

        @Rule(KetLuan(disease=MATCH.did, group="Phi sinh học"), salience=20)
        def T4_HARD_ABIOTIC_NO_PESTICIDE(self, did):
            self.declare(KhuyenNghiCung(rule="T4_HARD_ABIOTIC_NO_PESTICIDE", level="danger", disease=did))

        @Rule(KetLuan(disease=MATCH.did, group="Vi khuẩn"), salience=20)
        def T4_HARD_BACTERIA_NO_FUNGICIDE(self, did):
            self.declare(KhuyenNghiCung(rule="T4_HARD_BACTERIA_NO_FUNGICIDE", level="warning", disease=did))

        @Rule(
            KetLuan(disease="DAO_ON_LA"),
            Co(code=_or_literals({"stage_lam_dong", "stage_tro"})),
            salience=20,
        )
        def T4_HARD_BLAST_TO_NECK_ALERT(self):
            self.declare(KhuyenNghiCung(rule="T4_HARD_BLAST_TO_NECK_ALERT", level="danger", disease="DAO_ON_LA"))

        @Rule(KetLuan(disease=MATCH.did), Co(code="thua_dam"), salience=20)
        def T4_HARD_STOP_NITROGEN(self, did):
            if did in NITROGEN_SENSITIVE_DISEASES:
                self.declare(KhuyenNghiCung(rule="T4_HARD_STOP_NITROGEN", level="warning", disease=did))

        @Rule(
            KetLuan(disease=MATCH.did, group="Virus"),
            OR(Co(code="ray_nau"), FuzzyFact(var="mat_do_ray", level="day")),
            salience=20,
        )
        def T4_HARD_BPH_VECTOR_URGENT(self, did):
            self.declare(KhuyenNghiCung(rule="T4_HARD_BPH_VECTOR_URGENT", level="danger", disease=did))

        @Rule(DongNhiem(diseases=MATCH.dids), salience=20)
        def T4_HARD_CO_INFECTION(self, dids):
            self.declare(KhuyenNghiCung(rule="T4_HARD_CO_INFECTION", level="warning", disease="ALL", extra=dids))

        @Rule(
            KetLuan(disease=MATCH.did, group=MATCH.grp, rank=1),
            FuzzySeverity(severity_term=MATCH.sev, outbreak_term=MATCH.out, severity_label=MATCH.sev_lbl),
            salience=18,
        )
        def T4_HARD_FUZZY_ACTION(self, did, grp, sev, out, sev_lbl):
            lvl = "danger" if sev in ("nang", "rat_nang") else "info"
            self.declare(
                KhuyenNghiCung(
                    rule="T4_HARD_FUZZY_ACTION",
                    level=lvl,
                    disease=did,
                    group=grp,
                    sev=sev,
                    out=out,
                    sev_lbl=sev_lbl,
                )
            )

        # ----------------------------------------------------- XUẤT BÁO CÁO SONG NGỮ
        def xuat_bao_cao(self, fuzzy_report: dict, lang: str = "vi"):
            lang = "en" if lang == "en" else "vi"
            loc_by_id = {did: localize_disease(info, lang) for did, info in by_id.items()}

            conflicts = []
            contexts = []
            group_evidences = {}
            hard_recs = []
            co_infection = None

            for fact in self.facts.values():
                if isinstance(fact, CanhBaoMauThuan):
                    r_id = fact["rule"]
                    conflicts.append(
                        {
                            "rule": r_id,
                            "title": rule_friendly_title(r_id, lang),
                            "code": fact["code"],
                            "message": _format_conflict(r_id, fact["code"], lang),
                        }
                    )
                elif isinstance(fact, BoiCanh):
                    r_id = fact["rule"]
                    vi_msg, en_msg = _CONTEXT_TEXT.get(r_id, ("", ""))
                    contexts.append(
                        {
                            "rule": r_id,
                            "title": rule_friendly_title(r_id, lang),
                            "tag": fact["tag"],
                            "reason": en_msg if lang == "en" else vi_msg,
                        }
                    )
                elif isinstance(fact, NghiNhom):
                    r_id = fact["rule"]
                    vi_r, en_r = _GROUP_REASON_TEXT.get(r_id, ("", ""))
                    group_evidences.setdefault(fact["group"], []).append(
                        {
                            "rule": r_id,
                            "cf": float(fact["cf"]),
                            "reason": en_r if lang == "en" else vi_r,
                        }
                    )
                elif isinstance(fact, DongNhiem):
                    dids = fact["diseases"].split(",")
                    co_infection = " + ".join(loc_by_id[d]["name"] for d in dids if d in loc_by_id)
                elif isinstance(fact, KhuyenNghiCung):
                    r_id = fact["rule"]
                    payload = {}
                    if r_id == "T4_HARD_CO_INFECTION":
                        dids = fact.get("extra", "").split(",")
                        payload["summary"] = " + ".join(loc_by_id[d]["name"] for d in dids if d in loc_by_id)
                    elif r_id == "T4_HARD_FUZZY_ACTION":
                        payload = {
                            "group": fact["group"],
                            "sev": fact["sev"],
                            "out": fact["out"],
                            "sev_lbl": fact["sev_lbl"],
                        }
                    hard_recs.append(
                        {
                            "rule": r_id,
                            "title": rule_friendly_title(r_id, lang),
                            "level": fact["level"],
                            "disease": fact["disease"],
                            "message": _format_hard_rec(r_id, payload, lang),
                        }
                    )

            group_hypotheses = []
            for grp, evs in group_evidences.items():
                cf_g = 0.0
                for e in evs:
                    cf_g = combine_cf(cf_g, e["cf"])
                group_hypotheses.append(
                    {
                        "group_raw": grp,
                        "group": group_label(grp, lang),
                        "cf": round(cf_g, 2),
                        "reasons": [e["reason"] for e in evs],
                        "rules": [e["rule"] for e in evs],
                    }
                )
            group_hypotheses.sort(key=lambda x: x["cf"], reverse=True)

            cf_details = getattr(self, "_cf_details", {})
            ranked = []
            all_fired_relevant = []

            for did, detail in cf_details.items():
                if detail["cf"] < SHOW_THRESHOLD:
                    continue
                raw_info = by_id[did]
                info = loc_by_id[did]
                disease_alerts = [r for r in hard_recs if r["disease"] in (did, "ALL")]

                # Mô tả điều kiện bắt buộc theo ngôn ngữ
                req_parts = [
                    code_label(e["code"], e["label"], lang) for e in raw_info.get("required", ())
                ]
                or_word = " OR " if lang == "en" else " hoặc "
                and_word = " AND " if lang == "en" else " và "
                for grp in raw_info.get("required_any", ()):
                    req_parts.append(
                        or_word.join(code_label(e["code"], e["label"], lang) for e in grp)
                    )
                cand_prefix = (
                    "Matched required signs: " if lang == "en" else "Thỏa điều kiện bắt buộc: "
                )
                cand_rule = {
                    "rule": detail["candidate_rule"]["rule"],
                    "reason": cand_prefix + and_word.join(req_parts),
                }

                loc_steps = []
                for st in detail["steps"]:
                    if st["kind"] == "fuzzy":
                        reason = st["reason_vi"]
                    else:
                        reason = localize_evidence_reason(
                            st["code"], st["reason_vi"], st["rule"], lang
                        )
                    if st["softened"]:
                        suffix = (
                            " (reduced due to possible co-infection)"
                            if lang == "en"
                            else " (giảm mức trừ do khả năng đồng nhiễm)"
                        )
                        reason = reason + suffix
                    loc_steps.append(
                        {
                            "rule": st["rule"],
                            "disease": did,
                            "kind": st["kind"],
                            "delta": st["delta"],
                            "cf_before": st["cf_before"],
                            "cf_after": st["cf_after"],
                            "reason": reason,
                        }
                    )

                ranked.append(
                    {
                        "id": did,
                        "name": info["name"],
                        "name_en": raw_info["name_en"],
                        "agent": info["agent"],
                        "group": info["group"],
                        "group_raw": raw_info["group"],
                        "score": round(detail["cf"], 2),
                        "cf": round(detail["cf"], 2),
                        "parts": info["parts"],
                        "stages": info["stages"],
                        "how_to_separate": info["how_to_separate"],
                        "harm": info["harm"],
                        "do_now": info["do_now"],
                        "avoid": info["avoid"],
                        "source": info["source"],
                        "confuse_with": info["confuse_with"],
                        "image": info.get("image", ""),
                        "credit": info.get("credit", ""),
                        "image_kind": info.get("image_kind", ""),
                        "candidate_rule": cand_rule,
                        "cf_steps": loc_steps,
                        "fuzzy_guidance": fuzzy_action_guidance(
                            raw_info["group"],
                            fuzzy_report["severity_term"],
                            fuzzy_report["outbreak_term"],
                            lang=lang,
                        ),
                        "hard_alerts": disease_alerts,
                    }
                )

            ranked.sort(key=lambda item: item["score"], reverse=True)
            ranked = ranked[:3]

            top_ids = {item["id"] for item in ranked}
            for item in ranked:
                for step in item["cf_steps"]:
                    all_fired_relevant.append(
                        {
                            "rule": step["rule"],
                            "disease": item["id"],
                            "disease_name": item["name"],
                            "delta": step["delta"],
                            "kind": step["kind"],
                            "cf_after": step["cf_after"],
                            "reason": step["reason"],
                        }
                    )
            if not all_fired_relevant:
                for did, detail in cf_details.items():
                    dname = loc_by_id[did]["name"]
                    for step in detail["steps"]:
                        reason = (
                            step["reason_vi"]
                            if step["kind"] == "fuzzy"
                            else localize_evidence_reason(step["code"], step["reason_vi"], step["rule"], lang)
                        )
                        all_fired_relevant.append(
                            {
                                "rule": step["rule"],
                                "disease": did,
                                "disease_name": dname,
                                "delta": step["delta"],
                                "kind": step["kind"],
                                "cf_after": step["cf_after"],
                                "reason": reason,
                            }
                        )

            effective_codes = {
                fact["code"] for fact in self.facts.values() if isinstance(fact, Co)
            }
            why_not = _build_why_not(ranked, cf_details, effective_codes, diseases, top_ids, lang)

            return {
                "lang": lang,
                "results": ranked,
                "fired": all_fired_relevant,
                "enough": bool(ranked),
                "conflicts": conflicts,
                "contexts": contexts,
                "group_hypotheses": group_hypotheses,
                "hard_recommendations": hard_recs,
                "co_infection": co_infection,
                "why_not": why_not,
                "fuzzy": fuzzy_report,
                "effective_codes": sorted(effective_codes),
                "all_candidate_cfs": {did: det["cf"] for did, det in cf_details.items()},
            }

    # --------------------------------------------------------- SINH LUẬT TẦNG 3 TỪ JSON
    for disease in diseases:
        did = disease["id"]
        dgroup = disease["group"]
        req_list = disease.get("required", [])
        req_any_list = disease.get("required_any", [])

        conds = [Co(code=entry["code"]) for entry in req_list]
        for group in req_any_list:
            conds.append(OR(*(Co(code=entry["code"]) for entry in group)))

        cand_rule_name = f"{did}__UNG_VIEN"

        def _make_cand_action(disease_id, group_name, rname):
            def action(self):
                self.declare(UngVien(disease=disease_id, group=group_name, rule=rname))

            action.__name__ = rname
            return action

        _bind(
            LuaEngine,
            cand_rule_name,
            Rule(AND(*conds), NOT(UngVien(disease=did)), salience=70)(
                _make_cand_action(did, dgroup, cand_rule_name)
            ),
        )

        buckets = [
            ("req", req_list),
            ("req_any", [entry for grp in req_any_list for entry in grp]),
            ("sup", disease.get("support", [])),
            ("exc", disease.get("exclude", [])),
        ]
        for kind, entries in buckets:
            for index, entry in enumerate(entries, start=1):
                rname = f"{did}__{kind}_{index}"

                def _make_ev_action(disease_id, weight, knd, label, code, rule_nm):
                    def action(self):
                        self.declare(
                            BangChung(
                                disease=disease_id,
                                cf=weight,
                                kind=knd,
                                code=code,
                                reason=label,
                                rule=rule_nm,
                            )
                        )

                    action.__name__ = rule_nm
                    return action

                _bind(
                    LuaEngine,
                    rname,
                    Rule(UngVien(disease=did), Co(code=entry["code"]), salience=60)(
                        _make_ev_action(did, entry["weight"], kind, entry["label"], entry["code"], rname)
                    ),
                )

        if did in HUMIDITY_FAVORED_DISEASES:
            fr_name = f"{did}__FUZZY_AM_CAO"

            def _make_humid_action(disease_id, rule_nm):
                def action(self, mu, lbl):
                    delta = round(0.12 * float(mu), 3)
                    if delta >= 0.04:
                        self.declare(
                            BangChung(
                                disease=disease_id,
                                cf=delta,
                                kind="fuzzy",
                                code="fuzzy_am_cao",
                                reason=lbl,
                                rule=rule_nm,
                            )
                        )

                action.__name__ = rule_nm
                return action

            _bind(
                LuaEngine,
                fr_name,
                Rule(
                    UngVien(disease=did),
                    FuzzyFact(var="am_do", level="am_cao", mu=MATCH.mu, label=MATCH.lbl),
                    NOT(Co(code="am_suong")),
                    salience=58,
                )(_make_humid_action(did, fr_name)),
            )

        if did in VIRUS_DISEASES:
            vr_name = f"{did}__FUZZY_RAY_DAY"

            def _make_bph_action(disease_id, rule_nm):
                def action(self, mu, lbl):
                    delta = round(0.16 * float(mu), 3)
                    if delta >= 0.05:
                        self.declare(
                            BangChung(
                                disease=disease_id,
                                cf=delta,
                                kind="fuzzy",
                                code="fuzzy_ray_day",
                                reason=lbl,
                                rule=rule_nm,
                            )
                        )

                action.__name__ = rule_nm
                return action

            _bind(
                LuaEngine,
                vr_name,
                Rule(
                    UngVien(disease=did),
                    FuzzyFact(var="mat_do_ray", level="day", mu=MATCH.mu, label=MATCH.lbl),
                    NOT(Co(code="ray_nau")),
                    salience=58,
                )(_make_bph_action(did, vr_name)),
            )

    # --------------------------------------------------------- TẦNG 3c: 15 LUẬT TÁCH CẶP DỄ NHẦM
    pairs = [
        ("TACH_dao_on_dom_nau", "DAO_ON_LA", -0.24, AND(Co(code="vet_tron"), NOT(Co(code="vet_thoi"))),
         "Có đốm tròn nhưng không có vết thoi, hạ đạo ôn lá"),
        ("TACH_dom_nau_dao_on", "DOM_NAU", -0.32, AND(Co(code="vet_thoi"), Co(code="tam_xam_trang")),
         "Vết thoi tâm xám trắng đặc trưng đạo ôn, hạ đốm nâu"),
        ("TACH_kho_van_thoi_be", "KHO_VAN", -0.26, AND(Co(code="bong_nghen"), Co(code="vet_be_dong"), NOT(Co(code="sat_mat_nuoc"))),
         "Bông nghẹn ở bẹ đòng, không có vết sát nước, hạ khô vằn"),
        ("TACH_thoi_be_kho_van", "THOI_BE", -0.28, AND(Co(code="sat_mat_nuoc"), Co(code="van_bau_duc"), NOT(Co(code="bong_nghen"))),
         "Vết vằn sát nước và bông vẫn thoát, hạ thối bẹ"),
        ("TACH_bac_la_soc", "BAC_LA", -0.22, AND(Co(code="soc_giua_gan"), NOT(Co(code="soc_gon_song"))),
         "Chỉ có sọc giữa gân, không có mép gợn sóng, hạ bạc lá"),
        ("TACH_soc_bac_la", "DOM_SOC_VK", -0.26, AND(Co(code="soc_gon_song"), NOT(Co(code="soc_giua_gan"))),
         "Vết gợn sóng mép lá, hạ đốm sọc vi khuẩn"),
        ("TACH_vang_lun_xoan", "VANG_LUN", -0.36, AND(Co(code="la_xoan"), Co(code="mep_rang_cua")),
         "Lá xoắn và mép răng cưa đặc trưng lùn xoắn lá, hạ vàng lùn"),
        ("TACH_xoan_vang", "LUN_XOAN", -0.30, AND(Co(code="la_vang_tu_chop"), NOT(Co(code="la_xoan"))),
         "Vàng từ chóp nhưng lá không xoắn, hạ lùn xoắn lá"),
        ("TACH_lua_co_vang", "VANG_LUN", -0.22, AND(Co(code="nhieu_choi"), Co(code="lun")),
         "Bụi rất nhiều chồi nhỏ dạng bụi cỏ, nhường kết luận cho lúa cỏ"),
        ("TACH_huu_co_phen", "NGH_PHEN", -0.22,
         AND(Co(code="rom_chua_phan"), OR(Co(code="re_den"), Co(code="re_thoi_hoi")), NOT(Co(code="dat_phen"))),
         "Có rơm chưa phân hủy và rễ đen/hôi, không khai báo đất phèn, hạ ngộ độc phèn"),
        ("TACH_thieu_phan_virus", "THIEU_DINH_DUONG", -0.32, AND(Co(code="lun"), Co(code="ray_nau")),
         "Lùn rõ kèm rầy nâu, không kết luận thiếu phân"),
        ("TACH_kresek_huu_co", "KRESEK", -0.28,
         AND(OR(Co(code="re_den"), Co(code="re_thoi_hoi")), Co(code="rom_chua_phan"), NOT(Co(code="gion_dich"))),
         "Rễ đen/hôi do rơm, không có dịch vi khuẩn, hạ kresek"),
        ("TACH_lem_lep_co_bong", "LEM_LEP", -0.30, Co(code="co_bong_thot"),
         "Cổ bông đã thắt nâu đen, lem lép không phải kết luận chính"),
        ("TACH_man_bac_la", "NGH_MAN", -0.32, AND(Co(code="soc_gon_song"), Co(code="gion_dich")),
         "Có vết bạc lá gợn sóng và giọt dịch vi khuẩn, hạ ngộ độc mặn"),
        ("TACH_thoi_than_duc", "THOI_THAN", -0.25, AND(Co(code="thay_sau_trong_than"), NOT(Co(code="long_trong_thoi"))),
         "Thấy sâu/phân sâu trong thân mà ruột lóng không mục, hạ thối thân"),
    ]
    for rule_name, disease_id, weight, condition, reason in pairs:
        def _make_pair_action(did_val, w_val, rsn, rnm):
            def action(self):
                self.declare(
                    BangChung(disease=did_val, cf=w_val, kind="tach", code="", reason=rsn, rule=rnm)
                )

            action.__name__ = rnm
            return action

        _bind(
            LuaEngine,
            rule_name,
            Rule(UngVien(disease=disease_id), condition, salience=50)(
                _make_pair_action(disease_id, weight, reason, rule_name)
            ),
        )

    return LuaEngine


def _get_engine_class(diseases: list[dict]):
    key = _disease_key(diseases)
    cls = _ENGINE_CACHE.get(key)
    if cls is None:
        cls = build_engine_class(diseases)
        _ENGINE_CACHE[key] = cls
    return cls


# ===================================================================== GIẢI THÍCH WHY NOT
def _match_disease_by_name(label: str, diseases: list[dict]) -> dict | None:
    low = label.strip().lower()
    for d in diseases:
        name_low = d["name"].lower()
        name_en_low = d.get("name_en", "").lower()
        if (
            low == name_low
            or low in name_low
            or name_low.startswith(low)
            or (name_en_low and (low == name_en_low or low in name_en_low))
        ):
            return d
    return None


def _build_why_not(
    ranked: list[dict],
    cf_details: dict,
    effective_codes: set[str],
    diseases: list[dict],
    top_ids: set[str],
    lang: str = "vi",
) -> list[dict]:
    explanations = []
    seen_ids = set(top_ids)
    by_id = {d["id"]: d for d in diseases}

    targets = []
    if ranked:
        top1_raw = by_id[ranked[0]["id"]]
        for cname in top1_raw.get("confuse_with", ()):
            matched = _match_disease_by_name(cname, diseases)
            if matched and matched["id"] not in seen_ids:
                targets.append(matched)
                seen_ids.add(matched["id"])

    for did, _det in sorted(cf_details.items(), key=lambda kv: kv[1]["cf"], reverse=True):
        if did not in seen_ids and did in by_id:
            targets.append(by_id[did])
            seen_ids.add(did)

    for d in targets[:4]:
        did = d["id"]
        loc = localize_disease(d, lang)
        if did in cf_details:
            det = cf_details[did]
            neg_reasons = [
                localize_evidence_reason(s["code"], s["reason_vi"], s["rule"], lang)
                for s in det["steps"]
                if s["delta"] < 0
            ]
            pct = int(round(max(0.0, det["cf"]) * 100))
            thresh_pct = int(round(SHOW_THRESHOLD * 100))
            if lang == "en":
                reason = (
                    f"Met required conditions, but confidence only reached {pct}% "
                    f"(below the {thresh_pct}% threshold or lower than top results)."
                )
                if neg_reasons:
                    reason += " Lowered by: " + "; ".join(neg_reasons[:2]) + "."
            else:
                reason = (
                    f"Đã thỏa điều kiện bắt buộc nhưng độ tin cậy chỉ đạt {pct}% "
                    f"(dưới ngưỡng {thresh_pct}% hoặc thấp hơn kết luận chính)."
                )
                if neg_reasons:
                    reason += " Bị giảm độ tin cậy do: " + "; ".join(neg_reasons[:2]) + "."
        else:
            missing = []
            for entry in d.get("required", ()):
                if entry["code"] not in effective_codes:
                    missing.append(code_label(entry["code"], CODE_LABELS.get(entry["code"], entry["label"]), lang))
            or_word = " or " if lang == "en" else " hoặc "
            for group in d.get("required_any", ()):
                if not any(entry["code"] in effective_codes for entry in group):
                    opts = or_word.join(
                        code_label(entry["code"], CODE_LABELS.get(entry["code"], entry["label"]), lang)
                        for entry in group
                    )
                    missing.append(f"({opts})")
            if lang == "en":
                reason = "Did not meet required signs — missing: " + "; ".join(missing) + "."
            else:
                reason = "Chưa đủ dấu hiệu bắt buộc — còn thiếu: " + "; ".join(missing) + "."

        explanations.append(
            {
                "id": did,
                "name": loc["name"],
                "reason": reason,
                "how_to_separate": loc.get("how_to_separate", ""),
            }
        )

    return explanations


# ===================================================================== HỎI PHÂN BIỆT ĐỘNG
def suggest_discriminating_questions(
    codes,
    diseases=None,
    fuzzy_inputs=None,
    max_questions: int = 4,
    lang: str = "vi",
) -> dict:
    lang = "en" if lang == "en" else "vi"
    diseases = diseases or load_diseases()
    report = chan_doan(codes, diseases=diseases, fuzzy_inputs=fuzzy_inputs, lang=lang)
    selected = set(report["effective_codes"])
    is_early_stage = bool(selected & EARLY_STAGES)

    def _allowed(code: str) -> bool:
        if code in selected or code not in CODE_LABELS:
            return False
        if code in ("khong_co_vet", "khong_hai_bong") or code.startswith("stage_") or code.startswith("bo_phan_"):
            return False
        if is_early_stage and code in PANICLE_CODES:
            return False
        return True

    results = report["results"]
    if (
        len(results) >= 2
        and (results[0]["cf"] - results[1]["cf"]) < 0.14
        and not report["co_infection"]
    ):
        d1_raw = next(d for d in diseases if d["id"] == results[0]["id"])
        d2_raw = next(d for d in diseases if d["id"] == results[1]["id"])
        d1_name = localize_disease(d1_raw, lang)["name"]
        d2_name = localize_disease(d2_raw, lang)["name"]

        w1 = {e["code"]: e["weight"] for b in ("required", "support", "exclude") for e in d1_raw.get(b, ())}
        w2 = {e["code"]: e["weight"] for b in ("required", "support", "exclude") for e in d2_raw.get(b, ())}
        for grp in d1_raw.get("required_any", ()):
            for e in grp:
                w1[e["code"]] = e["weight"]
        for grp in d2_raw.get("required_any", ()):
            for e in grp:
                w2[e["code"]] = e["weight"]

        scored = []
        for code in set(w1) | set(w2):
            if not _allowed(code):
                continue
            v1, v2 = w1.get(code, 0.0), w2.get(code, 0.0)
            diff = abs(v1 - v2)
            if diff >= 0.12:
                favor = d1_name if v1 > v2 else d2_name
                why = (
                    f"If present, this strongly points toward {favor} (helping separate {d1_name} from {d2_name})."
                    if lang == "en"
                    else f"Nếu có dấu hiệu này sẽ nghiêng rõ về {favor} (giúp tách bạch {d1_name} và {d2_name})."
                )
                scored.append(
                    (diff, {"code": code, "label": code_label(code, CODE_LABELS[code], lang), "why": why})
                )
        scored.sort(key=lambda item: item[0], reverse=True)
        questions = [item[1] for item in scored[:max_questions]]
        if questions:
            p1, p2 = int(round(results[0]["cf"] * 100)), int(round(results[1]["cf"] * 100))
            return {
                "needed": True,
                "mode": "tie_break",
                "title": (
                    f"Distinguish between {d1_name} and {d2_name}"
                    if lang == "en"
                    else f"Phân biệt {d1_name} và {d2_name}"
                ),
                "reason": (
                    f"Two candidates have very close confidence ({d1_name} {p1}% vs {d2_name} {p2}%). "
                    "Check whether any of these distinguishing signs appear in the field:"
                    if lang == "en"
                    else f"Hai bệnh đang có độ tin cậy rất gần nhau ({d1_name} {p1}% và {d2_name} {p2}%). "
                    "Hãy kiểm tra thêm các dấu hiệu phân biệt dưới đây ngoài ruộng:"
                ),
                "questions": questions,
            }

    if not report["enough"]:
        near = []
        for d in diseases:
            all_req = _all_required_entries(d)
            if is_early_stage and any(e["code"] in PANICLE_CODES for e in all_req):
                continue
            if any(e["code"] in selected and e["weight"] <= -0.30 for e in d.get("exclude", ())):
                continue
            matched_score = 0.0
            for e in d.get("required", ()):
                if e["code"] in selected:
                    matched_score += 2.0
            for grp in d.get("required_any", ()):
                if any(e["code"] in selected for e in grp):
                    matched_score += 2.0
            for e in d.get("support", ()):
                if e["code"] in selected and not e["code"].startswith("stage_"):
                    matched_score += 0.7 if not e["code"].startswith("bo_phan_") else 0.4
            if matched_score <= 0.0:
                continue

            missing_req = []
            for e in d.get("required", ()):
                if _allowed(e["code"]):
                    missing_req.append(e)
            for grp in d.get("required_any", ()):
                if not any(e["code"] in selected for e in grp):
                    for e in grp:
                        if _allowed(e["code"]):
                            missing_req.append(e)
            if missing_req:
                near.append((matched_score, len(missing_req), d, missing_req))

        near.sort(key=lambda item: (-item[0], item[1]))
        questions = []
        seen_codes = set()
        for _ms, _ml, d, mlist in near:
            dname = localize_disease(d, lang)["name"]
            for e in mlist:
                if e["code"] in seen_codes:
                    continue
                seen_codes.add(e["code"])
                why = (
                    f"Key required sign still needed to confirm or rule out {dname}."
                    if lang == "en"
                    else f"Đây là dấu hiệu bắt buộc còn thiếu để xác nhận hoặc loại trừ {dname}."
                )
                questions.append(
                    {"code": e["code"], "label": code_label(e["code"], CODE_LABELS[e["code"]], lang), "why": why}
                )
                if len(questions) >= max_questions:
                    break
            if len(questions) >= max_questions:
                break

        if questions:
            return {
                "needed": True,
                "mode": "missing_required",
                "title": (
                    "Check a few key missing signs"
                    if lang == "en"
                    else "Kiểm tra thêm vài dấu hiệu then chốt"
                ),
                "reason": (
                    "Current selections are not yet enough for a confident diagnosis. "
                    "Please check whether any of these key signs are present:"
                    if lang == "en"
                    else "Thông tin vừa chọn chưa đủ điều kiện bắt buộc để chốt kết luận. "
                    "Bạn hãy kiểm tra xem ruộng có dấu hiệu nào dưới đây không:"
                ),
                "questions": questions,
            }

    return {"needed": False, "mode": "none", "title": "", "reason": "", "questions": []}


# ===================================================================== ĐIỂM VÀO CHÍNH
def chan_doan(codes, diseases=None, fuzzy_inputs=None, lang: str = "vi"):
    """Chạy Hệ chuyên gia lai 4 tầng + MYCIN CF + Logic mờ Mamdani (hỗ trợ VI/EN)."""
    lang = "en" if lang == "en" else "vi"
    diseases = diseases or load_diseases()
    engine_cls = _get_engine_class(diseases)
    engine = engine_cls()
    engine.reset()

    seen = []
    known = set()
    for code in codes or ():
        if code and code not in known:
            engine.declare(Co(code=code))
            known.add(code)
            seen.append(code)
    engine.selected = seen

    fuzzy_report = evaluate_fuzzy(fuzzy_inputs=fuzzy_inputs, codes=seen, lang=lang)
    for cf_fact in fuzzy_report["context_facts"]:
        engine.declare(
            FuzzyFact(
                var=cf_fact["var"],
                level=cf_fact["level"],
                mu=cf_fact["mu"],
                label=cf_fact["label"],
            )
        )
    engine.declare(
        FuzzySeverity(
            severity_score=fuzzy_report["severity_score"],
            severity_term=fuzzy_report["severity_term"],
            severity_label=fuzzy_report["severity_label"],
            outbreak_score=fuzzy_report["outbreak_score"],
            outbreak_term=fuzzy_report["outbreak_term"],
            outbreak_label=fuzzy_report["outbreak_label"],
        )
    )

    engine.run()
    return engine.xuat_bao_cao(fuzzy_report, lang=lang)
