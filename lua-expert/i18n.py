"""Từ điển đa ngôn ngữ (Tiếng Việt / Tiếng Anh) và nhãn hiển thị thân thiện.

Mục tiêu:
- Tiếng Việt hoàn toàn thuần Việt, không chèn thuật ngữ tiếng Anh trong ngoặc.
- Tiếng Anh đầy đủ, tự nhiên cho toàn bộ giao diện, câu hỏi, cơ sở tri thức và giải thích.
- Chuyển hóa toàn bộ mã kỹ thuật (như T4_HARD_STOP_NITROGEN, DAO_ON_LA__req_1, FM_S6...)
  thành tên mô tả tự nhiên dễ đọc cho người dùng.
"""

from __future__ import annotations

UI = {
    "vi": {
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
    },
    "en": {
        "window_title": "Rice Disease Diagnosis Expert System",
        "header_title": "Rice Disease Diagnosis",
        "header_subtitle": "Identifies 18 rice diseases & disorders · Rule-based inference with fuzzy severity assessment",
        "intro_desc": (
            "Select observed symptoms on leaves, stems, roots, and panicles, then estimate field conditions. "
            "The system performs 4-stage reasoning, calculates diagnostic confidence (threshold {threshold}%), "
            "assesses severity using fuzzy logic, and explains every conclusion clearly."
        ),
        "intro_features_title": "Key system capabilities:",
        "intro_features": (
            "• 4-Stage Inference: Biological consistency check → Cause group narrowing → Disease diagnosis → Safety guidance.",
            "• Fuzzy Field Assessment: Evaluates damage rate, spread speed, humidity, and planthopper density to tailor urgency.",
            "• Adaptive Questioning: Automatically skips panicle questions at early stages and asks targeted follow-ups when results are close.",
            "• Transparent Explanations: Explains why each step is asked, how evidence builds confidence, and why look-alike diseases were ruled out.",
        ),
        "intro_kb_prefix": "Knowledge base covers {count} diagnoses: {names}.",
        "intro_examples_title": "Quick Sample Cases",
        "btn_gallery": "Disease Photo Library",
        "btn_start": "Start Diagnosis",
        "btn_back": "Back",
        "btn_home": "Home",
        "btn_next": "Next",
        "btn_diagnose": "Diagnose",
        "btn_skip_to_result": "Skip and view results",
        "btn_confirm_diagnose": "Confirm Diagnosis",
        "btn_edit_fuzzy": "Back to field conditions",
        "btn_new_case": "New Diagnosis",
        "gallery_title": "Rice Disease Visual Reference Library",
        "gallery_meta": "Affected parts: {parts}  ·  Growth stages: {stages}",
        "step_header": "Step {cur}/{total}  ·  {title}",
        "btn_why": "? Why ask this step",
        "why_prefix": "Why we ask: ",
        "how_single": "Click an image to select one option.",
        "how_multi": "Click an image to select, click again to unselect. Multiple selections allowed.",
        "early_stage_note": " (Early stage selected: the Panicle & Grain step will be skipped automatically.)",
        "status_warn_single": "Please select one option before continuing.",
        "status_selected_single": "Selected: {label}",
        "status_selected_multi": "Selected {count}/{total} symptoms",
        "status_skip_multi": "No option selected — you may skip this step",
        "fuzzy_step_title": "Estimate Field Severity & Conditions",
        "fuzzy_step_desc": (
            "Adjust the sliders to reflect current field conditions. Fuzzy logic evaluates overall severity, "
            "outbreak risk, and refines both confidence and recommended urgency."
        ),
        "fuzzy_preview": "Live Estimate:  Severity {sev:.1f}/100 ({sev_lbl})  ·  Outbreak Risk {out:.1f}/100 ({out_lbl})",
        "fuzzy_membership_prefix": "Fuzzy level: ",
        "verify_header": "Quick Verification  ·  {title}",
        "verify_why_prefix": "Why check this: ",
        "safety_section_title": "Important Safety Guidelines",
        "no_result_title": "Not enough evidence for a conclusion.",
        "no_result_desc": (
            "No disease met its required conditions and reached {threshold}% confidence. "
            "Review 'Why not other diseases?' below to see missing key signs, or consult a local plant protection officer."
        ),
        "result_title": "Diagnosis Results",
        "result_co_infection": "  ·  Possible co-infection: {summary}",
        "confidence_label": "Confidence {pct}%",
        "group_agent": "Category: {group}  ·  Cause: {agent}",
        "parts_stages": "Affected parts: {parts}  ·  Typical stages: {stages}",
        "desc_label": "Identification: ",
        "harm_label": "Impact: ",
        "fuzzy_guide_prefix": "Recommended urgency based on field severity: ",
        "do_now_title": "Recommended Actions",
        "avoid_prefix": "Avoid: ",
        "separate_prefix": "How to distinguish from {confuse}: ",
        "source_prefix": "Reference: ",
        "fuzzy_card_title_custom": "Field Severity Assessment (from your slider values)",
        "fuzzy_card_title_default": "Field Severity Assessment (estimated from field context)",
        "fuzzy_metric_severity": "Severity Index",
        "fuzzy_metric_outbreak": "Outbreak Risk Index",
        "fuzzy_inputs_line": "Field inputs: Damage {ty_le_hai:.0f}%  ·  Spread {toc_do_lan:.1f}/10  ·  Humidity {am_do:.0f}%  ·  Planthoppers {mat_do_ray:.0f}/hill",
        "explain_section_title": "How the System Reached This Conclusion",
        "tab_how": "Reasoning Steps (4 Stages)",
        "tab_whynot": "Why Not Other Diseases?",
        "tab_fuzzy": "Field Severity Details",
        "toggle_tech_ids": "Show technical rule IDs",
        "layer1_title": "Stage 1 — Consistency Check & Field Context",
        "layer1_empty": "• No biological conflicts or extra context factors detected.",
        "layer2_title": "Stage 2 — Suspected Cause Group",
        "layer2_empty": "• Not enough specific signs to narrow down a cause group.",
        "layer2_item": "• {group} group (match {pct}%): {reasons}",
        "layer3_title": "Stage 3 — Evidence Breakdown by Diagnosis",
        "layer3_empty": "• No disease reached the {threshold}% confidence threshold.",
        "layer3_cand": "▸ {name} (Final confidence: {pct}%) — {reason}",
        "layer3_step": "   • {kind} ({sign}{delta_pct}%): {reason}  [Confidence: {before}% → {after}%]",
        "layer4_title": "Stage 4 — Safety Rules Applied",
        "whynot_empty": "No closely related diseases require further comparison for this case.",
        "whynot_q": "Why wasn't {name} selected?",
        "whynot_reason": "• Reason: ",
        "whynot_sep": "• Field distinction: ",
        "fuzzy_detail_1": "1. Evaluation of Each Field Factor",
        "fuzzy_detail_2": "2. Active Severity Assessments",
        "fuzzy_detail_3": "3. Active Outbreak Risk Assessments",
        "fuzzy_detail_4": "4. Field Conditions Applied to Disease Confidence",
        "fuzzy_strength": "Influence {pct}%",
        "conflict_tag": "Auto-adjusted",
    },
}

EVIDENCE_KIND_LABELS = {
    "vi": {
        "req": "Dấu hiệu bắt buộc",
        "req_any": "Dấu hiệu bắt buộc",
        "sup": "Dấu hiệu ủng hộ",
        "fuzzy": "Từ tình trạng ruộng",
        "exc": "Dấu hiệu loại trừ",
        "tach": "Phân biệt cặp dễ nhầm",
    },
    "en": {
        "req": "Required symptom",
        "req_any": "Required symptom",
        "sup": "Supporting evidence",
        "fuzzy": "Field condition",
        "exc": "Excluding evidence",
        "tach": "Look-alike distinction",
    },
}

RULE_FRIENDLY_TITLES = {
    "vi": {
        "T1_HARD_CONFLICT_STAGE_PANICLE": "Kiểm tra phù hợp giai đoạn sinh trưởng",
        "T1_HARD_CONFLICT_NO_PANICLE": "Điều chỉnh lựa chọn trùng lặp trên bông",
        "T1_SUY_KHONG_CO_VET": "Xác nhận tình trạng mặt lá",
        "T1_BOI_CANH_NAM": "Điều kiện thuận lợi cho bệnh nấm",
        "T1_BOI_CANH_VI_KHUAN": "Điều kiện thuận lợi cho bệnh vi khuẩn",
        "T1_BOI_CANH_VIRUS": "Ghi nhận môi giới truyền virus",
        "T1_BOI_CANH_DAT_RE": "Ghi nhận bất lợi về đất, nước hoặc rễ",
        "T4_HARD_VIRUS_NO_CHEMICAL": "Lưu ý an toàn với bệnh virus",
        "T4_HARD_ABIOTIC_NO_PESTICIDE": "Lưu ý an toàn với rối loạn đất / nước / phân bón",
        "T4_HARD_BACTERIA_NO_FUNGICIDE": "Lưu ý chọn đúng thuốc cho bệnh vi khuẩn",
        "T4_HARD_BLAST_TO_NECK_ALERT": "Cảnh báo nguy cơ đạo ôn cổ bông",
        "T4_HARD_STOP_NITROGEN": "Cảnh báo dinh dưỡng — Ngưng bón đạm",
        "T4_HARD_BPH_VECTOR_URGENT": "Cảnh báo kiểm soát rầy nâu truyền bệnh",
        "T4_HARD_CO_INFECTION": "Cảnh báo khả năng mắc đồng thời nhiều bệnh",
        "T4_HARD_FUZZY_ACTION": "Khuyến nghị mức độ xử lý theo tình trạng ruộng",
    },
    "en": {
        "T1_HARD_CONFLICT_STAGE_PANICLE": "Growth stage consistency check",
        "T1_HARD_CONFLICT_NO_PANICLE": "Panicle selection conflict adjustment",
        "T1_SUY_KHONG_CO_VET": "Leaf surface status confirmation",
        "T1_BOI_CANH_NAM": "Conditions favoring fungal diseases",
        "T1_BOI_CANH_VI_KHUAN": "Conditions favoring bacterial diseases",
        "T1_BOI_CANH_VIRUS": "Viral vector presence detected",
        "T1_BOI_CANH_DAT_RE": "Soil, water, or root stress detected",
        "T4_HARD_VIRUS_NO_CHEMICAL": "Viral disease safety rule",
        "T4_HARD_ABIOTIC_NO_PESTICIDE": "Abiotic disorder safety rule",
        "T4_HARD_BACTERIA_NO_FUNGICIDE": "Bacterial treatment guidance",
        "T4_HARD_BLAST_TO_NECK_ALERT": "Neck blast transition alert",
        "T4_HARD_STOP_NITROGEN": "Nitrogen alert — Stop urea application",
        "T4_HARD_BPH_VECTOR_URGENT": "Urgent brown planthopper vector control",
        "T4_HARD_CO_INFECTION": "Possible co-infection detected",
        "T4_HARD_FUZZY_ACTION": "Field severity action threshold",
    },
}

GROUP_NAMES = {
    "vi": {
        "Nấm": "Nấm",
        "Vi khuẩn": "Vi khuẩn",
        "Virus": "Virus",
        "Phi sinh học": "Phi sinh học",
    },
    "en": {
        "Nấm": "Fungal",
        "Vi khuẩn": "Bacterial",
        "Virus": "Viral",
        "Phi sinh học": "Abiotic",
    },
}

# ===================================================================== CÂU HỎI TIẾNG ANH
STEP_TEXT_EN = {
    "stage": {
        "title": "Rice Growth Stage",
        "hint": "",
        "why": (
            "Growth stage helps enforce biological rules (for example, seedling or tillering rice cannot have panicle diseases "
            "so the Panicle & Grain step is skipped automatically) and adapts treatment warnings."
        ),
    },
    "part": {
        "title": "Affected Plant Parts (Leaf, Stem, Root, Panicle)",
        "hint": "",
        "why": (
            "Identifying where symptoms appear (leaf blade, sheath, stem, root, or panicle) narrows down the suspected cause group "
            "before evaluating specific diseases."
        ),
    },
    "lesion": {
        "title": "Lesions on Leaves and Sheaths",
        "hint": "Select every sign you see. If leaves have no distinct spots, select the last option or skip.",
        "why": (
            "Lesion shape and texture (spindle-shaped, circular, wavy margins, interveinal streaks, cloud-like sheath blotches, "
            "or bacterial ooze) are the clearest signs for separating fungal, bacterial, and abiotic issues."
        ),
    },
    "flower": {
        "title": "Panicle and Grain",
        "hint": "",
        "why": (
            "Panicle and grain symptoms distinguish four look-alike reproductive-stage diseases: "
            "Neck blast, Sheath rot, Grain discoloration, and False smut."
        ),
    },
    "plant": {
        "title": "Plant Shape, Stem, and Roots",
        "hint": "",
        "why": (
            "Whole-plant deformities (stunting, twisted leaves, excessive tillers), stem interior rot, and root health "
            "(black roots, rotten-egg odor, swollen tips) separate viral diseases and stem rot from soil or nutrient disorders."
        ),
    },
    "field": {
        "title": "Field and Weather Conditions",
        "hint": "",
        "why": (
            "Field history and weather (brown planthoppers, storms, dew/humidity, excess nitrogen, unincorporated straw, "
            "acid-sulfate or saline soil) reinforce confidence and trigger safety guidance."
        ),
    },
}

CODE_LABELS_EN = {
    "stage_ma": "Seedling / newly sown or transplanted",
    "stage_de_nhanh": "Tillering",
    "stage_lam_dong": "Stem elongation – booting",
    "stage_tro": "Heading – milk stage",
    "stage_chin": "Ripening / maturity",
    "bo_phan_la": "Leaf blade",
    "bo_phan_be_la": "Leaf sheath",
    "bo_phan_co_bong": "Panicle neck or branches",
    "bo_phan_hat": "Grains",
    "bo_phan_goc": "Base or stem",
    "bo_phan_re": "Rice roots",
    "bo_phan_ca_cay": "Whole plant stunted, yellow, or deformed",
    "vet_thoi": "Spindle-shaped lesions, pointed at both ends",
    "tam_xam_trang": "Grayish-white lesion center",
    "vien_nau_do": "Reddish-brown lesion border",
    "vet_tron": "Small circular or oval brown spots",
    "soc_gon_song": "Stripes from leaf margin inward with wavy edges",
    "trang_kho_mep": "Leaf margins or tips dried into whitish patches",
    "soc_giua_gan": "Narrow streaks running between leaf veins",
    "trong_mo": "Young lesions translucent and water-soaked",
    "gion_dich": "Milky yellow bacterial ooze droplets in early morning",
    "van_bau_duc": "Oval lesions merging into cloud-like blotches",
    "sat_mat_nuoc": "Lesions starting on lower sheath near waterline",
    "vet_be_dong": "Brown-bordered, gray-centered lesions on flag leaf sheath",
    "khong_co_vet": "No distinct, well-defined disease lesions",
    "co_bong_thot": "Panicle neck dark brown, constricted, easily broken",
    "bong_bac": "White, empty panicle with unfilled grains",
    "bong_nghen": "Panicle choked, failing to emerge fully",
    "hat_lem": "Grain husks discolored brown or black",
    "hat_hoa_cuc": "Individual grains swollen into yellow or green powdery balls",
    "khong_hai_bong": "Panicles and grains appear normal",
    "lun": "Plants noticeably shorter than surrounding rice",
    "la_vang_tu_chop": "Leaves yellowing or turning orange from tip downward",
    "la_xoe": "Leaves spreading horizontally",
    "la_xoan": "Young leaves twisted and erect",
    "la_xanh_dam": "Leaves abnormally dark green, thick, with swollen veins",
    "mep_rang_cua": "Leaf margins ragged or notched like saw teeth",
    "nhieu_choi": "Excessive small tillers with narrow grass-like leaves",
    "ma_heo": "Seedlings wilting green then drying out completely",
    "la_cuon": "Leaves rolling inward and turning straw-colored",
    "cay_do": "Plants lodging / falling over",
    "long_trong_thoi": "Split stem shows dark, rotted inner internodes",
    "thay_sau_trong_than": "Caterpillars or frass visible inside the stem",
    "re_den": "Black roots with very few healthy white roots",
    "re_thoi_hoi": "Soft rotting roots with rotten-egg mud odor",
    "re_vang_phinh": "Short yellow-brown roots or swollen tips (acid soil)",
    "la_do_tim": "Older leaves turning reddish-purple",
    "chay_chop": "Leaf tips scorched white or brown without separate spots",
    "vang_deu": "Uniform yellowing typical of nutrient deficiency",
    "la_non_soc_trang": "Young leaves whitish or white-striped between veins",
    "ray_nau": "Brown planthoppers present",
    "mua_bao": "Recent heavy rain or strong wind",
    "am_suong": "High humidity, heavy dew, cool or overcast weather",
    "thua_dam": "Excess nitrogen fertilizer / lush dark green foliage",
    "sa_day": "Dense sowing or transplanting",
    "ung": "Waterlogged, poorly drained field",
    "rom_chua_phan": "Fresh unincorporated rice straw buried in soil",
    "dat_phen": "Acid-sulfate soil",
    "dat_man": "Saline soil or brackish irrigation water",
}

EXAMPLE_NAMES_EN = {
    "Đạo ôn lá lúc đẻ nhánh": "Leaf blast at tillering",
    "Đạo ôn cổ bông": "Neck blast at heading",
    "Bạc lá sau mưa": "Bacterial blight after storm",
    "Khô vằn ruộng dày": "Sheath blight in dense field",
    "Lùn xoắn lá": "Rice ragged stunt (viral)",
    "Ngộ độc hữu cơ": "Organic toxicity (root stress)",
}

# ===================================================================== LOGIC MỜ TIẾNG ANH
FUZZY_SPECS_EN = {
    "ty_le_hai": {
        "title": "Proportion of affected plants / leaves",
        "unit": "%",
        "why": "Estimating affected area helps distinguish whether damage is above action threshold or only requires monitoring.",
        "terms": {"thap": "Low", "trung_binh": "Moderate", "cao": "High"},
    },
    "toc_do_lan": {
        "title": "Spread speed over the past 3–5 days",
        "unit": "/10",
        "why": "Rapid spread combined with high humidity sharply increases the outbreak risk score.",
        "terms": {"cham": "Slow", "vua": "Moderate", "nhanh": "Fast"},
    },
    "am_do": {
        "title": "Air / canopy humidity",
        "unit": "%",
        "why": "High humidity (85–100%) strongly favors fungal spores (blast, sheath blight) and bacterial blight spread.",
        "terms": {"kho": "Dry / airy", "vua": "Moderate", "am_cao": "High humidity"},
    },
    "mat_do_ray": {
        "title": "Observed brown planthopper density",
        "unit": "per hill",
        "why": "High brown planthopper density strengthens viral disease confidence and triggers urgent vector control.",
        "terms": {"it": "Low", "trung_binh": "Moderate", "day": "Dense (above threshold)"},
    },
}

FUZZY_OUT_LABELS_EN = {
    "severity": {
        "nhe": "Mild",
        "trung_binh": "Moderate",
        "nang": "Severe",
        "rat_nang": "Critical",
    },
    "outbreak": {
        "thap": "Low",
        "trung_binh": "Moderate",
        "cao": "High",
    },
}

FUZZY_RULES_EN = {
    "FM_S1": "Low damage and slow spread → Mild severity",
    "FM_S2": "Low damage and moderate spread → Mild severity",
    "FM_S3": "Low damage but fast spread → Moderate severity",
    "FM_S4": "Moderate damage and slow spread → Moderate severity",
    "FM_S5": "Moderate damage and moderate spread → Moderate severity",
    "FM_S6": "Moderate damage and fast spread → Severe",
    "FM_S7": "Moderate damage with high humidity → Escalated to Severe",
    "FM_S8": "High damage and slow spread → Severe",
    "FM_S9": "High damage and moderate spread → Severe",
    "FM_S10": "High damage and fast spread → Critical severity",
    "FM_S11": "High damage with high humidity → Critical alert",
    "FM_S12": "Dense planthoppers and fast spread → Critical alert",
    "FM_S13": "Dense planthoppers with moderate damage → Severe",
    "FM_O1": "Dry canopy and slow spread → Low outbreak risk",
    "FM_O2": "Moderate humidity and slow spread → Low outbreak risk",
    "FM_O3": "Moderate humidity and moderate spread → Moderate outbreak risk",
    "FM_O4": "High humidity despite slow spread → Moderate outbreak risk",
    "FM_O5": "High humidity and moderate spread → High outbreak risk",
    "FM_O6": "High humidity and fast spread → High outbreak risk",
    "FM_O7": "Fast spread and high damage → High outbreak risk",
    "FM_O8": "Moderate planthopper density and moderate spread → Moderate outbreak risk",
    "FM_O9": "Dense planthoppers above threshold → High outbreak risk",
}

# ===================================================================== CÁC LUẬT TÁCH CẶP TIẾNG ANH
PAIR_REASONS_EN = {
    "TACH_dao_on_dom_nau": "Circular spots present without spindle lesions — lowering Leaf blast",
    "TACH_dom_nau_dao_on": "Classic spindle lesions with gray-white center — lowering Brown spot",
    "TACH_kho_van_thoi_be": "Choked panicle on flag sheath without waterline lesions — lowering Sheath blight",
    "TACH_thoi_be_kho_van": "Waterline sheath blotches with normal heading — lowering Sheath rot",
    "TACH_bac_la_soc": "Only interveinal streaks without wavy margins — lowering Bacterial blight",
    "TACH_soc_bac_la": "Wavy margin lesions present — lowering Bacterial leaf streak",
    "TACH_vang_lun_xoan": "Twisted leaves with ragged margins — lowering Grassy stunt",
    "TACH_xoan_vang": "Yellowing from tips without leaf twisting — lowering Ragged stunt",
    "TACH_lua_co_vang": "Excessive narrow grass-like tillers — favoring severe grassy stunt type",
    "TACH_huu_co_phen": "Fresh straw and black/rotting roots without acid soil — lowering Acid-sulfate stress",
    "TACH_thieu_phan_virus": "Clear stunting with planthoppers — ruling out simple nutrient deficiency",
    "TACH_kresek_huu_co": "Black/rotting roots from straw without bacterial ooze — lowering Kresek",
    "TACH_lem_lep_co_bong": "Panicle neck is constricted — Grain discoloration is not the primary cause",
    "TACH_man_bac_la": "Wavy blight stripes and bacterial ooze present — lowering Salinity stress",
    "TACH_thoi_than_duc": "Stem borer larvae present without rotted inner internodes — lowering Stem rot",
}

# ===================================================================== CƠ SỞ TRI THỨC 18 BỆNH TIẾNG ANH
DISEASE_EN = {
    "DAO_ON_LA": {
        "name": "Leaf Blast",
        "agent": "Magnaporthe oryzae (Pyricularia oryzae)",
        "parts": ["Leaf blade"],
        "stages": ["Seedling", "Tillering", "Stem elongation – booting"],
        "confuse_with": ["Brown Spot", "Bacterial Leaf Blight"],
        "how_to_separate": "Leaf blast has spindle-shaped lesions with gray centers and brown borders. Brown spot is rounder without pointed tips. Bacterial blight runs along wavy margins with morning bacterial ooze.",
        "harm": "Scorches leaves and cuts photosynthesis; if it moves to the panicle neck, yield loss can be severe.",
        "do_now": [
            "Stop nitrogen fertilization immediately and avoid drying the field before top-dressing nitrogen.",
            "Maintain steady, moderate water levels.",
            "At early onset, apply blast-specific fungicides (such as tricyclazole or azoxystrobin + difenoconazole) per label and local plant protection guidance.",
            "Remove localized heavily infected patches if caught early.",
        ],
        "avoid": [
            "Applying extra urea while leaves are actively burning.",
            "Spraying nitrogen-rich foliar fertilizers.",
        ],
        "source": "IRRI Rice Doctor — Leaf Blast; Vietnam Plant Protection guidelines",
        "credit": "Spindle-shaped lesions with gray-white centers and dark brown borders on leaf blades; severe outbreaks scorch patches during cool, humid, overcast weather with excess nitrogen.",
    },
    "DAO_ON_CO_BONG": {
        "name": "Neck Blast",
        "agent": "Magnaporthe oryzae",
        "parts": ["Panicle neck", "Panicle branches", "Stem nodes"],
        "stages": ["Booting", "Heading – milk stage"],
        "confuse_with": ["Grain Discoloration", "Sheath Rot"],
        "how_to_separate": "Neck blast constricts and breaks the panicle neck, causing white empty panicles. Grain discoloration only stains husks while necks stay healthy. Sheath rot traps the panicle inside the flag sheath.",
        "harm": "Breaks panicles and leaves grains empty, causing heavy yield losses during heading.",
        "do_now": [
            "Apply preventive sprays just before and right after heading if leaf blast occurred earlier or weather is overcast and humid.",
            "Use recommended blast fungicides such as tricyclazole or difenoconazole mixtures per local guidance.",
            "Avoid late nitrogen applications.",
        ],
        "avoid": [
            "Waiting until panicles turn white before intervening.",
            "Applying split nitrogen doses during heading.",
        ],
        "source": "IRRI Rice Doctor — Neck Blast; local extension guidelines",
        "credit": "Dark brown constricted rotting lesions on the panicle neck causing panicles to snap and grains to remain white and unfilled.",
    },
    "KHO_VAN": {
        "name": "Sheath Blight",
        "agent": "Rhizoctonia solani",
        "parts": ["Leaf sheath", "Leaf blade"],
        "stages": ["Tillering", "Booting", "Heading"],
        "confuse_with": ["Sheath Rot", "Stem Rot"],
        "how_to_separate": "Sheath blight starts low near the waterline with cloud-like merging blotches. Sheath rot attacks high on the flag leaf sheath and chokes the panicle. Stem rot decays inner stem tissue and causes lodging.",
        "harm": "Kills leaves prematurely and causes unfilled grains, especially in dense, heavily fertilized fields.",
        "do_now": [
            "Drain water intermittently to reduce humidity at the plant base.",
            "Stop nitrogen top-dressing.",
            "Spray hexaconazole, propiconazole, or validamycin when lesions climb above lower sheaths.",
        ],
        "avoid": [
            "Keeping deep standing water while lesions spread upward.",
            "Seeding too densely in the following crop on infected fields.",
        ],
        "source": "IRRI Rice Doctor — Sheath Blight",
        "credit": "Cloud-like or tiger-stripe lesions with dark brown margins and pale gray centers starting near the waterline and climbing up to the flag leaf.",
    },
    "DOM_NAU": {
        "name": "Brown Spot",
        "agent": "Bipolaris oryzae",
        "parts": ["Leaf blade", "Grains"],
        "stages": ["Seedling", "Tillering", "Booting", "Ripening"],
        "confuse_with": ["Leaf Blast"],
        "how_to_separate": "Brown spot lesions are circular to oval without pointed spindle tips and usually occur on nutrient-poor soils. Leaf blast spreads faster in humid, high-nitrogen fields with larger pointed lesions.",
        "harm": "Weakens foliage, discolors grains, and reduces milling quality, especially on poor soils.",
        "do_now": [
            "Apply balanced fertilizer and supplement potassium so rice is not nutrient-starved.",
            "Treat seeds before planting next season.",
            "If leaf scorching is severe, spray propiconazole or mancozeb per local guidance.",
        ],
        "avoid": [
            "Misdiagnosing as leaf blast and spraying only tricyclazole without fixing soil nutrition.",
        ],
        "source": "IRRI Rice Doctor — Brown Spot",
        "credit": "Small circular or oval dark brown spots, sometimes with faint yellow halos, commonly appearing on poor, acid, or nutrient-deficient soils.",
    },
    "THOI_BE": {
        "name": "Sheath Rot",
        "agent": "Sarocladium oryzae",
        "parts": ["Flag leaf sheath", "Panicle"],
        "stages": ["Booting", "Heading"],
        "confuse_with": ["Sheath Blight", "Neck Blast"],
        "how_to_separate": "Sheath rot occurs high on the flag sheath enclosing the panicle and blocks emergence. Sheath blight starts low near the water. Neck blast constricts the neck after heading.",
        "harm": "Rots panicles inside the boot, producing empty and discolored grains.",
        "do_now": [
            "Spray early when lesions appear on the flag leaf sheath using hexaconazole or difenoconazole + propiconazole.",
            "Keep canopy airy and avoid excess nitrogen.",
        ],
        "avoid": [
            "Confusing with sheath blight and only treating the lower plant base.",
        ],
        "source": "IRRI Rice Doctor — Sheath Rot",
        "credit": "Flag leaf sheath turns dark brown with grayish centers and occasional whitish/pinkish mold under high humidity, choking panicle emergence.",
    },
    "THOI_THAN": {
        "name": "Stem Rot",
        "agent": "Nakataea sigmoidea (Magnaporthe salvinii)",
        "parts": ["Plant base", "Stem internodes"],
        "stages": ["Late tillering", "Booting", "Ripening"],
        "confuse_with": ["Sheath Blight", "Stem Borer"],
        "how_to_separate": "Stem borers leave entry holes and frass inside the stem. Stem rot has no larvae, turns inner tissue black and rotted with tiny dark sclerotia. Sheath blight stays on outer sheaths.",
        "harm": "Causes severe lodging and unfilled grains from booting through maturity.",
        "do_now": [
            "Drain the field to dry the soil surface and improve aeration.",
            "Incorporate or manage infected stubble thoroughly before next season.",
            "Consult a plant protection officer before spraying because foliar sprays have limited effect once stems rot inside.",
        ],
        "avoid": [
            "Keeping the field deeply flooded continuously.",
            "Treating as stem borer when no larvae or bore holes are found.",
        ],
        "source": "IRRI Rice Doctor — Stem Rot",
        "credit": "Lower stems and inner internodes turn black, soft, and hollow with foul decay, causing plants to lodge and panicles to remain unfilled.",
    },
    "HOA_CUC": {
        "name": "False Smut",
        "agent": "Ustilaginoidea virens",
        "parts": ["Grains"],
        "stages": ["Heading", "Ripening"],
        "confuse_with": ["Grain Discoloration"],
        "how_to_separate": "False smut transforms individual grains into unmistakable round powdery spore balls. Grain discoloration only stains the husk without swelling into balls.",
        "harm": "Lowers grain quality and contaminates harvested paddy with fungal toxins.",
        "do_now": [
            "Collect and destroy infected panicles away from irrigation canals.",
            "Next season, apply preventive sprays at heading using propiconazole or azoxystrobin if fields have a history of false smut.",
            "Reduce late nitrogen and increase potassium.",
        ],
        "avoid": [
            "Saving seed from infected fields.",
            "Mixing smutted grains with clean paddy during drying.",
        ],
        "source": "IRRI Rice Doctor — False Smut",
        "credit": "Individual grains swell into round velvety spore balls turning from yellow-orange to dark olive green or black during humid heading and ripening.",
    },
    "LEM_LEP": {
        "name": "Grain Discoloration",
        "agent": "Fungal complex (Bipolaris, Curvularia, Alternaria, Fusarium) and occasionally bacteria",
        "parts": ["Grains", "Husks"],
        "stages": ["Heading", "Milk stage", "Ripening"],
        "confuse_with": ["Neck Blast", "False Smut", "Brown Spot"],
        "how_to_separate": "Grain discoloration stains husks without constricting the panicle neck or forming powdery smut balls. If the neck snaps, prioritize Neck blast.",
        "harm": "Reduces head rice recovery, grain weight, and seed vigor.",
        "do_now": [
            "Apply preventive fungicides 3–5 days before heading and after heading if rainy, using hexaconazole, difenoconazole + propiconazole, or azoxystrobin + difenoconazole.",
            "Harvest promptly and dry grain thoroughly.",
        ],
        "avoid": [
            "Using heavily discolored paddy as seed without seed treatment.",
        ],
        "source": "IRRI — Grain Discoloration; Vietnam extension manuals",
        "credit": "Brown, black, or gray blotches on grain husks caused by fungal/bacterial complexes during humid heading and ripening, resulting in empty or stained grains.",
    },
    "BAC_LA": {
        "name": "Bacterial Leaf Blight",
        "agent": "Xanthomonas oryzae pv. oryzae",
        "parts": ["Leaf blade", "Leaf margin"],
        "stages": ["Tillering", "Booting", "Heading"],
        "confuse_with": ["Bacterial Leaf Streak", "Leaf Blast", "Kresek"],
        "how_to_separate": "Bacterial blight runs from margins inward with wavy borders and morning ooze. Leaf streak forms narrow translucent lines between veins. Leaf blast produces discrete spindle lesions.",
        "harm": "Whitens leaves and causes unfilled grains; spreads rapidly across susceptible varieties after storms.",
        "do_now": [
            "Stop nitrogen fertilization immediately.",
            "Avoid walking through or brushing wet rice foliage.",
            "Apply approved bactericides (such as bronopol or oxolinic acid + streptomycin sulfate) per label and local plant protection advice.",
            "Plant less susceptible varieties next season.",
        ],
        "avoid": [
            "Spraying pure fungicides like tricyclazole.",
            "Applying urea after heavy rainstorms.",
        ],
        "source": "IRRI Rice Doctor — Bacterial Blight",
        "credit": "Water-soaked stripes start at leaf tips or margins, turning yellow then dry straw-white with wavy borders; milky yellow bacterial ooze appears in early morning.",
    },
    "KRESEK": {
        "name": "Kresek (Seedling Bacterial Blight)",
        "agent": "Xanthomonas oryzae pv. oryzae",
        "parts": ["Seedlings", "Whole hills"],
        "stages": ["Seedling", "Newly transplanted"],
        "confuse_with": ["Stem Borer at Seedling Stage", "Leaf Blast", "Organic Toxicity"],
        "how_to_separate": "Kresek wilts seedlings without larvae inside the stem. Stem borers leave larvae or frass. Organic toxicity shows black rotting roots and reddish old leaves without bacterial ooze.",
        "harm": "Kills whole hills rapidly, forcing replanting or gap-filling.",
        "do_now": [
            "Uproot and destroy infected hills away from water channels.",
            "Lower field water depth and stop nitrogen.",
            "Consult local plant protection officers on approved bactericides; never transplant infected seedlings.",
        ],
        "avoid": [
            "Gap-filling with seedlings taken from the same infected nursery bed.",
        ],
        "source": "IRRI Rice Doctor — Bacterial Blight (Kresek phase)",
        "credit": "Acute systemic phase in seedlings or young transplants where leaves wilt green, roll inward, and dry out rapidly across entire tillers or hills.",
    },
    "DOM_SOC_VK": {
        "name": "Bacterial Leaf Streak",
        "agent": "Xanthomonas oryzae pv. oryzicola",
        "parts": ["Leaf blade"],
        "stages": ["Tillering", "Booting"],
        "confuse_with": ["Bacterial Leaf Blight"],
        "how_to_separate": "Leaf streak stays confined as many narrow translucent streaks between veins. Bacterial blight forms broad wavy-edged patches along leaf margins.",
        "harm": "Reduces photosynthesis; usually milder than bacterial blight but spreads quickly after rain.",
        "do_now": [
            "Stop nitrogen and minimize mechanical leaf injury.",
            "Apply approved bactericides if streaks expand rapidly.",
            "Do not save untreated seed from severely infected fields.",
        ],
        "avoid": [
            "Treating as fungal blast using tricyclazole alone.",
        ],
        "source": "IRRI Rice Doctor — Bacterial Leaf Streak",
        "credit": "Narrow dark-green water-soaked streaks between leaf veins turning yellow-orange to brown, often dotted with tiny yellow bacterial ooze beads.",
    },
    "VANG_LUN": {
        "name": "Rice Grassy Stunt (Yellow Stunt)",
        "agent": "Rice grassy stunt virus (RGSV)",
        "parts": ["Whole plant"],
        "stages": ["Tillering", "Booting"],
        "confuse_with": ["Rice Ragged Stunt", "Severe Grassy Type", "Nutrient Deficiency", "Organic Toxicity"],
        "how_to_separate": "Yellow stunt combines clear stunting with tip-downward yellowing without twisted ragged leaves. Ragged stunt has dark green twisted leaves. Nutrient deficiency yellows leaves without sharp localized stunting after planthoppers.",
        "harm": "Prevents or severely reduces heading; viral infection cannot be cured by chemicals.",
        "do_now": [
            "Uproot and bury infected hills early while incidence is low.",
            "Control brown planthoppers when above local threshold using approved insecticides.",
            "Time sowing next season to avoid peak planthopper migration.",
        ],
        "avoid": [
            "Applying urea or foliar fertilizers hoping plants will turn green again.",
            "Spraying fungicides.",
        ],
        "source": "IRRI — Grassy Stunt; Mekong Delta VL-LXL guidelines",
        "credit": "Stunted rice plants with leaves turning yellow-orange from tip downward, spreading foliage, and poor heading; transmitted by brown planthoppers.",
    },
    "LUN_XOAN": {
        "name": "Rice Ragged Stunt",
        "agent": "Rice ragged stunt virus (RRSV)",
        "parts": ["Leaves", "Whole plant"],
        "stages": ["Tillering", "Booting"],
        "confuse_with": ["Rice Grassy Stunt", "Severe Grassy Type"],
        "how_to_separate": "Ragged stunt produces dark green, thick, twisted leaves with notched margins. Yellow stunt turns orange-yellow without ragged twists. Grassy type produces dense clusters of tiny narrow tillers.",
        "harm": "Causes severe stunting, choked panicles, and empty grains; no chemical cure exists.",
        "do_now": [
            "Uproot and bury infected patches promptly.",
            "Monitor and control brown planthoppers at recommended thresholds.",
            "Use certified seed and escape planthopper flights next season.",
        ],
        "avoid": [
            "Spraying fungicides or adding nitrogen to revive virus-infected plants.",
        ],
        "source": "IRRI — Ragged Stunt; Vietnam RRSV documentation",
        "credit": "Severely stunted plants with abnormally dark green, stiff, twisted leaves and ragged saw-toothed margins, typically linked to brown planthopper outbreaks.",
    },
    "LUA_CO": {
        "name": "Severe Grassy Stunt (Grass-like Type)",
        "agent": "Rice grassy stunt virus (RGSV)",
        "parts": ["Whole plant"],
        "stages": ["Tillering"],
        "confuse_with": ["Rice Grassy Stunt", "Rice Ragged Stunt"],
        "how_to_separate": "Produces excessive narrow grass-like tillers forming a dense tuft. Milder yellow stunt has fewer tillers with stronger yellowing. Ragged stunt has dark, thick, twisted leaves.",
        "harm": "Produces no panicles and acts as a viral reservoir for planthoppers to spread to healthy rice.",
        "do_now": [
            "Uproot and bury entire infected clumps thoroughly.",
            "Control brown planthoppers across adjacent fields.",
            "Never leave infected clumps in the field until harvest.",
        ],
        "avoid": [
            "Applying fertilizers to stimulate tillering.",
        ],
        "source": "Mekong Delta Plant Protection RGSV documentation",
        "credit": "Severely stunted plants producing numerous tiny narrow pale-green tillers resembling a tuft of grass, rarely heading; spread by brown planthoppers.",
    },
    "NGH_HUU_CO": {
        "name": "Organic Toxicity",
        "agent": "Toxic gases from anaerobic decomposition of buried rice straw (not a pathogen)",
        "parts": ["Roots", "Older leaves"],
        "stages": ["Seedling", "Recovery", "Early tillering"],
        "confuse_with": ["Acid-Sulfate Stress", "Kresek", "Nutrient Deficiency"],
        "how_to_separate": "Linked to buried fresh straw, black rotting roots, and rotten-egg mud odor. Acid stress occurs on acid-sulfate soils even without straw. Kresek wilts whole seedlings and may show bacterial ooze.",
        "harm": "Stalls growth and tillering; plants recover once soil is aerated—no pesticides needed.",
        "do_now": [
            "Drain the field until fine surface cracks appear for a few days so new white roots grow.",
            "Apply lime if soil is acidic, then re-introduce fresh water gradually.",
            "Do not spray fungicides or bactericides when no disease lesions are present.",
        ],
        "avoid": [
            "Keeping the field deeply flooded.",
            "Applying nitrogen while roots remain black and rotted.",
        ],
        "source": "Vietnam extension guidelines on organic toxicity in direct-seeded rice",
        "credit": "Roots turn black and rotted with foul odor and very few white roots, leaving young plants stunted with reddish-yellow older leaves after burying fresh straw.",
    },
    "NGH_PHEN": {
        "name": "Acid-Sulfate Soil Stress",
        "agent": "Acid-sulfate soil with dissolved iron and aluminum (not a pathogen)",
        "parts": ["Leaves", "Roots"],
        "stages": ["Seedling", "Tillering"],
        "confuse_with": ["Organic Toxicity", "Brown Spot", "Phosphorus Deficiency"],
        "how_to_separate": "Turns leaves reddish-purple uniformly across acid-sulfate areas without discrete spots. Brown spot has distinct bordered spots. Organic toxicity is tied to fresh straw and black smelly roots.",
        "harm": "Stunts plants and limits tillering; does not spread contagiously like a disease.",
        "do_now": [
            "Flush acid salts with fresh water if available, then drain out.",
            "Apply agricultural lime according to soil acidity.",
            "Choose acid-tolerant rice varieties for affected zones.",
        ],
        "avoid": [
            "Spraying fungicides when leaves only redden uniformly due to acid stress.",
        ],
        "source": "Mekong Delta acid-sulfate soil rice guidelines",
        "credit": "Leaf tips turn reddish-brown or purple-orange while roots stay short, yellow-brown, or swollen at tips, especially after rain flushes acid into the root zone.",
    },
    "NGH_MAN": {
        "name": "Salinity Stress",
        "agent": "High salt concentration in soil or irrigation water (not a pathogen)",
        "parts": ["Leaf tips", "Roots"],
        "stages": ["Seedling", "Tillering", "Booting"],
        "confuse_with": ["Bacterial Leaf Blight", "Acid-Sulfate Stress"],
        "how_to_separate": "Salinity scorches tips inward uniformly across salt-affected plots without bacterial ooze. Bacterial blight has wavy borders along margins and spreads after storms.",
        "harm": "Kills seedlings or causes empty grains if salinity hits at heading; not treatable with pesticides.",
        "do_now": [
            "Close water gates against brackish water and flush with fresh water when available.",
            "Avoid applying nitrogen while leaves are salt-scorched.",
            "Use salt-tolerant varieties in coastal intrusion zones.",
        ],
        "avoid": [
            "Spraying bactericides just because leaf tips turn white.",
        ],
        "source": "Coastal salinity management guidelines for rice",
        "credit": "Leaf tips and edges dry and scorch white-brown, slowing growth and tillering in coastal or brackish-irrigated fields.",
    },
    "THIEU_DINH_DUONG": {
        "name": "Nutrient Deficiency (Nitrogen, Potassium, or Zinc)",
        "agent": "Nutrient imbalance (not a pathogen)",
        "parts": ["Leaves"],
        "stages": ["Tillering", "Booting"],
        "confuse_with": ["Rice Grassy Stunt", "Brown Spot", "Acid-Sulfate Stress"],
        "how_to_separate": "Nutrient deficiency does not cause sharp localized stunting with planthoppers and shows no distinct disease lesions. Zinc deficiency leaves white interveinal stripes on young leaves.",
        "harm": "Reduces tillering and yield, but recovers well once the right nutrient is supplied.",
        "do_now": [
            "Nitrogen deficiency: older leaves yellow uniformly first — apply balanced nitrogen while roots are healthy white.",
            "Potassium deficiency: older leaf tips and margins dry brown — supplement potassium.",
            "Zinc deficiency: young leaves turn white or striped — apply zinc per soil recommendations.",
            "If uncertain which nutrient is lacking, bring leaf or soil samples to a local extension station.",
        ],
        "avoid": [
            "Spraying disease pesticides when no disease lesions exist.",
            "Over-applying nitrogen if fungal or bacterial lesions are also present.",
        ],
        "source": "IRRI Rice Doctor — Nutrient Disorders (N, K, Zn)",
        "credit": "Nitrogen: uniform pale yellowing starting on older leaves.\nPotassium: scorching of older leaf tips/margins and weak stems.\nZinc: white or rusty interveinal streaks on young leaves in prolonged flooded or high-pH soils.",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    lang = "en" if lang == "en" else "vi"
    text = UI[lang][key]
    return text.format(**kwargs) if kwargs else text


def rule_friendly_title(rule_id: str, lang: str = "vi") -> str:
    lang = "en" if lang == "en" else "vi"
    return RULE_FRIENDLY_TITLES[lang].get(rule_id, rule_id)


def evidence_kind_label(kind: str, lang: str = "vi") -> str:
    lang = "en" if lang == "en" else "vi"
    return EVIDENCE_KIND_LABELS[lang].get(kind, kind)


def group_label(group: str, lang: str = "vi") -> str:
    lang = "en" if lang == "en" else "vi"
    return GROUP_NAMES[lang].get(group, group)


def code_label(code: str, fallback_vi: str, lang: str = "vi") -> str:
    if lang == "en":
        return CODE_LABELS_EN.get(code, fallback_vi)
    return fallback_vi


def localize_step(step: dict, lang: str = "vi") -> dict:
    if lang != "en":
        return step
    tr = STEP_TEXT_EN.get(step["id"], {})
    return {
        **step,
        "title": tr.get("title", step["title"]),
        "hint": tr.get("hint", step.get("hint", "")),
        "why": tr.get("why", step.get("why", "")),
        "options": [(c, CODE_LABELS_EN.get(c, lbl)) for c, lbl in step["options"]],
    }


def localize_example_name(name_vi: str, lang: str = "vi") -> str:
    if lang == "en":
        return EXAMPLE_NAMES_EN.get(name_vi, name_vi)
    return name_vi


def localize_disease(info: dict, lang: str = "vi") -> dict:
    """Trả về thông tin bệnh theo ngôn ngữ (giữ nguyên mọi khóa cấu trúc)."""
    if lang != "en":
        return info
    tr = DISEASE_EN.get(info["id"])
    if not tr:
        return info
    return {
        **info,
        "name": tr["name"],
        "group": group_label(info["group"], "en"),
        "agent": tr["agent"],
        "parts": tr["parts"],
        "stages": tr["stages"],
        "confuse_with": tr["confuse_with"],
        "how_to_separate": tr["how_to_separate"],
        "harm": tr["harm"],
        "do_now": tr["do_now"],
        "avoid": tr["avoid"],
        "source": tr["source"],
        "credit": tr["credit"],
    }


def localize_evidence_reason(code: str, fallback_vi: str, rule_id: str, lang: str = "vi") -> str:
    if lang != "en":
        return fallback_vi
    if rule_id in PAIR_REASONS_EN:
        return PAIR_REASONS_EN[rule_id]
    if code and code in CODE_LABELS_EN:
        return CODE_LABELS_EN[code]
    return fallback_vi
