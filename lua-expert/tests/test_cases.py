"""Bộ kiểm thử toàn diện cho Hệ chuyên gia lai chẩn đoán bệnh lúa (18 bệnh + CF + Fuzzy + Hard Rules)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import draw_options
from engine import (
    chan_doan,
    combine_cf,
    load_diseases,
    suggest_discriminating_questions,
)
from fuzzy import evaluate_fuzzy
from i18n import CODE_LABELS_EN, DISEASE_EN, FUZZY_RULES_EN, RULE_FRIENDLY_TITLES, STEP_TEXT_EN
from questions import CODE_LABELS, EXAMPLES, STEPS

EXPECT = {
    "Đạo ôn lá lúc đẻ nhánh": "DAO_ON_LA",
    "Đạo ôn cổ bông": "DAO_ON_CO_BONG",
    "Bạc lá sau mưa": "BAC_LA",
    "Khô vằn ruộng dày": "KHO_VAN",
    "Lùn xoắn lá": "LUN_XOAN",
    "Ngộ độc hữu cơ": "NGH_HUU_CO",
}

ALL_18_CASES = {
    "DAO_ON_LA": ["stage_de_nhanh", "bo_phan_la", "vet_thoi", "tam_xam_trang", "vien_nau_do", "am_suong"],
    "DAO_ON_CO_BONG": ["stage_tro", "bo_phan_co_bong", "co_bong_thot", "bong_bac", "am_suong"],
    "KHO_VAN": ["stage_lam_dong", "bo_phan_be_la", "van_bau_duc", "sat_mat_nuoc", "sa_day", "thua_dam"],
    "DOM_NAU": ["stage_de_nhanh", "bo_phan_la", "vet_tron", "vien_nau_do", "dat_phen"],
    "THOI_BE": ["stage_lam_dong", "bo_phan_be_la", "bong_nghen", "vet_be_dong", "am_suong"],
    "THOI_THAN": ["stage_lam_dong", "bo_phan_goc", "long_trong_thoi", "cay_do", "ung"],
    "HOA_CUC": ["stage_tro", "bo_phan_hat", "hat_hoa_cuc", "am_suong", "thua_dam"],
    "LEM_LEP": ["stage_tro", "bo_phan_hat", "hat_lem", "mua_bao", "am_suong"],
    "BAC_LA": ["stage_lam_dong", "bo_phan_la", "soc_gon_song", "trang_kho_mep", "gion_dich", "mua_bao"],
    "KRESEK": ["stage_ma", "bo_phan_ca_cay", "ma_heo", "la_cuon", "gion_dich"],
    "DOM_SOC_VK": ["stage_de_nhanh", "bo_phan_la", "soc_giua_gan", "trong_mo", "gion_dich", "mua_bao"],
    "VANG_LUN": ["stage_de_nhanh", "bo_phan_ca_cay", "lun", "la_vang_tu_chop", "la_xoe", "ray_nau"],
    "LUN_XOAN": ["stage_de_nhanh", "bo_phan_ca_cay", "lun", "la_xoan", "mep_rang_cua", "la_xanh_dam", "ray_nau"],
    "LUA_CO": ["stage_de_nhanh", "bo_phan_ca_cay", "lun", "nhieu_choi", "ray_nau"],
    "NGH_HUU_CO": ["stage_ma", "bo_phan_re", "re_den", "re_thoi_hoi", "rom_chua_phan", "la_do_tim", "ung"],
    "NGH_PHEN": ["stage_de_nhanh", "bo_phan_re", "dat_phen", "la_do_tim", "re_vang_phinh", "khong_co_vet"],
    "NGH_MAN": ["stage_de_nhanh", "bo_phan_la", "dat_man", "chay_chop", "khong_co_vet"],
    "THIEU_DINH_DUONG": ["stage_de_nhanh", "bo_phan_la", "vang_deu", "la_non_soc_trang", "khong_co_vet"],
}


def test_examples():
    for example in EXAMPLES:
        report = chan_doan(example["codes"], fuzzy_inputs=example.get("fuzzy"))
        assert report["enough"], example["name"]
        top = report["results"][0]["id"]
        assert top == EXPECT[example["name"]], (example["name"], top, report["results"])
        assert report["fired"], example["name"]
        assert report["fuzzy"]["is_custom"] is True


def test_all_18_diseases():
    diseases = load_diseases()
    assert len(diseases) == 18
    assert set(ALL_18_CASES) == {d["id"] for d in diseases}
    for expected_id, codes in ALL_18_CASES.items():
        report = chan_doan(codes, diseases)
        assert report["enough"], f"Khong ra ket qua cho {expected_id}"
        top = report["results"][0]["id"]
        assert top == expected_id, f"Mong doi {expected_id}, nhan {top}: {report['results']}"


def test_empty():
    report = chan_doan(["stage_chin"])
    assert report["enough"] is False


def test_brown_spot_not_blast():
    report = chan_doan(
        ["stage_de_nhanh", "bo_phan_la", "vet_tron", "vien_nau_do", "dat_phen", "khong_hai_bong"]
    )
    assert report["results"][0]["id"] == "DOM_NAU"
    ids = [item["id"] for item in report["results"]]
    assert "DAO_ON_LA" not in ids


def test_lem_lep_at_chin_stage():
    """Sửa lỗi dead-code cũ: Lem lép hạt phải chẩn đoán được cả ở giai đoạn Chín."""
    report = chan_doan(["stage_chin", "bo_phan_hat", "hat_lem", "am_suong"])
    assert report["enough"]
    assert report["results"][0]["id"] == "LEM_LEP"


def test_nutrient_deficiency_skip_lesion_step():
    """Nếu người dùng bỏ qua bước vết lá (không bấm khong_co_vet), Tầng 1 tự suy diễn."""
    report = chan_doan(["stage_de_nhanh", "bo_phan_la", "vang_deu", "la_non_soc_trang"])
    assert report["enough"]
    assert report["results"][0]["id"] == "THIEU_DINH_DUONG"
    assert any(c["rule"] == "T1_SUY_KHONG_CO_VET" for c in report["contexts"])


def test_kresek_stem_borer_exclusion():
    """Mã thay_sau_trong_than phải hạ điểm KRESEK đúng với nhãn chuyên môn."""
    clean = chan_doan(["stage_ma", "ma_heo", "la_cuon", "gion_dich"])
    with_borer = chan_doan(["stage_ma", "ma_heo", "la_cuon", "thay_sau_trong_than"])
    cf_clean = clean["all_candidate_cfs"]["KRESEK"]
    cf_borer = with_borer["all_candidate_cfs"]["KRESEK"]
    assert cf_borer < cf_clean


def test_root_symptoms_organic_and_acid():
    """Triệu chứng rễ mới (re_thoi_hoi, re_vang_phinh, bo_phan_re) hoạt động đúng."""
    r_org = chan_doan(["stage_ma", "bo_phan_re", "re_thoi_hoi", "rom_chua_phan", "ung"])
    assert r_org["enough"] and r_org["results"][0]["id"] == "NGH_HUU_CO"

    r_base_acid = chan_doan(["stage_de_nhanh", "dat_phen", "la_do_tim"])
    r_root_acid = chan_doan(["stage_de_nhanh", "bo_phan_re", "dat_phen", "la_do_tim", "re_vang_phinh"])
    assert r_root_acid["results"][0]["id"] == "NGH_PHEN"
    assert r_root_acid["results"][0]["cf"] > r_base_acid["results"][0]["cf"]


def test_hard_rule_biological_conflict():
    """Quy tắc cứng Tầng 1 phải chặn tổ hợp vô lý: Mạ + Cổ bông thắt."""
    report = chan_doan(["stage_ma", "bo_phan_co_bong", "co_bong_thot", "bong_bac"])
    assert report["enough"] is False
    assert len(report["conflicts"]) >= 2
    assert any(c["rule"] == "T1_HARD_CONFLICT_STAGE_PANICLE" for c in report["conflicts"])


def test_hard_rule_safety_recommendations():
    r_virus = chan_doan(ALL_18_CASES["LUN_XOAN"])
    rules_v = {h["rule"] for h in r_virus["hard_recommendations"]}
    assert "T4_HARD_VIRUS_NO_CHEMICAL" in rules_v
    assert "T4_HARD_BPH_VECTOR_URGENT" in rules_v

    r_abio = chan_doan(ALL_18_CASES["NGH_PHEN"])
    rules_a = {h["rule"] for h in r_abio["hard_recommendations"]}
    assert "T4_HARD_ABIOTIC_NO_PESTICIDE" in rules_a

    r_bac = chan_doan(ALL_18_CASES["BAC_LA"])
    rules_b = {h["rule"] for h in r_bac["hard_recommendations"]}
    assert "T4_HARD_BACTERIA_NO_FUNGICIDE" in rules_b

    r_blast_dong = chan_doan(
        ["stage_lam_dong", "bo_phan_la", "vet_thoi", "tam_xam_trang", "thua_dam", "am_suong"]
    )
    rules_bd = {h["rule"] for h in r_blast_dong["hard_recommendations"]}
    assert "T4_HARD_BLAST_TO_NECK_ALERT" in rules_bd
    assert "T4_HARD_STOP_NITROGEN" in rules_bd


def test_co_infection():
    """Đồng nhiễm khác nhóm tác nhân (Đạo ôn lá + Bạc lá) không tự triệt tiêu thành rỗng."""
    report = chan_doan(
        [
            "stage_lam_dong",
            "bo_phan_la",
            "vet_thoi",
            "tam_xam_trang",
            "vien_nau_do",
            "soc_gon_song",
            "trang_kho_mep",
            "gion_dich",
            "mua_bao",
        ]
    )
    ids = {item["id"] for item in report["results"]}
    assert {"DAO_ON_LA", "BAC_LA"}.issubset(ids), report["results"]
    assert report["co_infection"] is not None
    assert any(h["rule"] == "T4_HARD_CO_INFECTION" for h in report["hard_recommendations"])


def test_mycin_cf_math():
    assert round(combine_cf(0.4, 0.5), 4) == 0.7
    assert round(combine_cf(-0.4, -0.5), 4) == -0.7
    assert combine_cf(0.6, -0.3) < 0.6
    assert 0.0 < combine_cf(0.6, -0.3) < 0.5


def test_fuzzy_mamdani_monotonic():
    low = evaluate_fuzzy({"ty_le_hai": 5, "toc_do_lan": 1.5, "am_do": 60, "mat_do_ray": 0})
    med = evaluate_fuzzy({"ty_le_hai": 25, "toc_do_lan": 5.0, "am_do": 76, "mat_do_ray": 2})
    high = evaluate_fuzzy({"ty_le_hai": 42, "toc_do_lan": 7.5, "am_do": 90, "mat_do_ray": 2})
    crit = evaluate_fuzzy({"ty_le_hai": 75, "toc_do_lan": 9.0, "am_do": 95, "mat_do_ray": 20})
    assert low["severity_score"] < med["severity_score"] < high["severity_score"] < crit["severity_score"]
    assert low["severity_term"] == "nhe"
    assert med["severity_term"] == "trung_binh"
    assert high["severity_term"] == "nang"
    assert crit["severity_term"] == "rat_nang"
    assert low["outbreak_score"] < crit["outbreak_score"]


def test_hybrid_fuzzy_to_experta():
    """Biến mờ mật độ rầy cao tự nạp FuzzyFact vào Experta tăng CF bệnh Virus & bật cảnh báo."""
    base_codes = ["stage_de_nhanh", "lun", "la_xoan", "mep_rang_cua"]
    r_low = chan_doan(base_codes, fuzzy_inputs={"ty_le_hai": 15, "toc_do_lan": 3, "am_do": 70, "mat_do_ray": 0})
    r_high = chan_doan(base_codes, fuzzy_inputs={"ty_le_hai": 45, "toc_do_lan": 8, "am_do": 75, "mat_do_ray": 20})
    assert r_high["results"][0]["cf"] > r_low["results"][0]["cf"]
    assert any(h["rule"] == "T4_HARD_BPH_VECTOR_URGENT" for h in r_high["hard_recommendations"])


def test_explainability_and_why_not():
    report = chan_doan(EXAMPLES[0]["codes"], fuzzy_inputs=EXAMPLES[0]["fuzzy"])
    top_ids = {item["id"] for item in report["results"]}
    # Tất cả luật trong fired phải thuộc bệnh kết luận (không còn rác từ 17 bệnh khác)
    assert all(item["disease"] in top_ids for item in report["fired"])
    assert any(g["group"] == "Nấm" for g in report["group_hypotheses"])
    assert len(report["why_not"]) >= 2
    assert report["results"][0]["cf_steps"]


def test_discriminating_questions():
    # Chế độ thiếu điều kiện bắt buộc
    dq_miss = suggest_discriminating_questions(["stage_de_nhanh", "bo_phan_la", "vet_thoi"])
    assert dq_miss["needed"] is True
    assert dq_miss["mode"] == "missing_required"
    assert any(q["code"] == "tam_xam_trang" for q in dq_miss["questions"])

    # Ca đã rất rõ ràng thì không làm phiền hỏi thêm
    dq_clear = suggest_discriminating_questions(EXAMPLES[0]["codes"], fuzzy_inputs=EXAMPLES[0]["fuzzy"])
    assert dq_clear["needed"] is False


def test_knowledge_base_integrity():
    diseases = load_diseases()
    data_dir = ROOT / "data"
    all_ui_codes = {code for step in STEPS for code, _ in step["options"]}
    assert all_ui_codes == set(CODE_LABELS)
    assert all_ui_codes == set(draw_options.ICONS)

    for d in diseases:
        assert isinstance(d.get("credit"), str) and d["credit"].strip(), d["id"]
        assert (data_dir / d["image"]).exists(), d["id"]
        for bucket in ("required", "support", "exclude"):
            for entry in d.get(bucket, ()):
                assert entry["code"] in all_ui_codes, (d["id"], entry["code"])
        for grp in d.get("required_any", ()):
            for entry in grp:
                assert entry["code"] in all_ui_codes, (d["id"], entry["code"])

    for code in all_ui_codes:
        assert any(
            (data_dir / "options" / f"{code}{ext}").exists()
            for ext in (".jpg", ".jpeg", ".png")
        ), f"Thieu anh lua chon: {code}"


def test_bilingual_coverage_and_friendly_labels():
    diseases = load_diseases()
    # 100% bao phủ bản dịch tiếng Anh cho 18 bệnh, 59 triệu chứng, 6 bước
    assert set(DISEASE_EN) == {d["id"] for d in diseases}
    assert set(CODE_LABELS_EN) == set(CODE_LABELS)
    assert set(STEP_TEXT_EN) == {s["id"] for s in STEPS}
    assert len(FUZZY_RULES_EN) == 22

    # Kiểm tra chẩn đoán song ngữ cho ra cùng ID bệnh nhưng tên & giải thích theo đúng ngôn ngữ
    codes = EXAMPLES[0]["codes"]
    fz = EXAMPLES[0]["fuzzy"]
    r_vi = chan_doan(codes, diseases, fuzzy_inputs=fz, lang="vi")
    r_en = chan_doan(codes, diseases, fuzzy_inputs=fz, lang="en")
    assert r_vi["results"][0]["id"] == r_en["results"][0]["id"] == "DAO_ON_LA"
    assert r_vi["results"][0]["name"] == "Đạo ôn lá"
    assert r_en["results"][0]["name"] == "Leaf Blast"
    assert r_en["results"][0]["group"] == "Fungal"
    assert r_en["fuzzy"]["severity_label"] in ("Mild", "Moderate", "Severe", "Critical")

    # Mọi quy tắc cứng đều có tên thân thiện ở cả 2 ngôn ngữ (không có dấu _)
    for lang in ("vi", "en"):
        for r_id, title in RULE_FRIENDLY_TITLES[lang].items():
            assert title and "_" not in title, (lang, r_id, title)
    for rec in r_vi["hard_recommendations"] + r_en["hard_recommendations"]:
        assert rec["title"] and "_" not in rec["title"], rec


if __name__ == "__main__":
    tests = [
        test_examples,
        test_all_18_diseases,
        test_empty,
        test_brown_spot_not_blast,
        test_lem_lep_at_chin_stage,
        test_nutrient_deficiency_skip_lesion_step,
        test_kresek_stem_borer_exclusion,
        test_root_symptoms_organic_and_acid,
        test_hard_rule_biological_conflict,
        test_hard_rule_safety_recommendations,
        test_co_infection,
        test_mycin_cf_math,
        test_fuzzy_mamdani_monotonic,
        test_hybrid_fuzzy_to_experta,
        test_explainability_and_why_not,
        test_discriminating_questions,
        test_knowledge_base_integrity,
        test_bilingual_coverage_and_friendly_labels,
    ]
    for fn in tests:
        fn()
    print(f"ok ({len(tests)} test suites passed)")
