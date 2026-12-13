"""Các bước hỏi trên giao diện. Mỗi lựa chọn bật một mã fact."""

STEPS = [
    {
        "id": "stage",
        "title": "Giai đoạn lúa",
        "kind": "single",
        "why": (
            "Giai đoạn sinh trưởng giúp kích hoạt quy tắc cứng loại trừ bệnh không xảy ra ở thời kỳ này "
            "(ví dụ: giai đoạn mạ/đẻ nhánh chưa có bông nên hệ sẽ tự bỏ qua bước Bông và hạt), "
            "đồng thời điều chỉnh khuyến nghị xử lý (như cảnh báo đạo ôn lá chuyển sang cổ bông lúc làm đòng)."
        ),
        "options": [
            ("stage_ma", "Mạ hoặc mới sạ / mới cấy"),
            ("stage_de_nhanh", "Đẻ nhánh"),
            ("stage_lam_dong", "Đứng cái – làm đòng"),
            ("stage_tro", "Trỗ – ngậm sữa"),
            ("stage_chin", "Chín"),
        ],
    },
    {
        "id": "part",
        "title": "Bộ phận thấy bất thường (lá, thân, rễ, bông)",
        "kind": "multi",
        "why": (
            "Xác định vị trí tổn thương trên lá, bẹ, thân, rễ hay bông/hạt giúp khoanh vùng nhóm bệnh "
            "ngay từ tầng suy diễn trung gian (lá → đạo ôn/bạc lá/đốm nâu; rễ → ngộ độc hữu cơ/phèn; cổ bông → đạo ôn cổ bông)."
        ),
        "options": [
            ("bo_phan_la", "Phiến lá"),
            ("bo_phan_be_la", "Bẹ lá"),
            ("bo_phan_co_bong", "Cổ bông hoặc cổ gié"),
            ("bo_phan_hat", "Hạt"),
            ("bo_phan_goc", "Gốc hoặc thân"),
            ("bo_phan_re", "Rễ lúa"),
            ("bo_phan_ca_cay", "Cả cây thấp, vàng hoặc biến dạng"),
        ],
    },
    {
        "id": "lesion",
        "title": "Vết trên lá và bẹ",
        "hint": "Chọn mọi dấu hiệu nhìn thấy. Nếu lá không có vết bệnh riêng lẻ, chọn ô cuối hoặc bỏ qua.",
        "kind": "multi",
        "exclusive": ["khong_co_vet"],
        "why": (
            "Hình thái vết bệnh (hình thoi, tròn, gợn sóng mép lá, sọc giữa gân, vằn đám mây, giọt dịch vi khuẩn) "
            "là dấu hiệu chẩn đoán đặc hiệu nhất để tách nhóm Nấm với Vi khuẩn và loại trừ rối loạn phi sinh học."
        ),
        "options": [
            ("vet_thoi", "Vết hình thoi, hai đầu nhọn"),
            ("tam_xam_trang", "Tâm vết xám trắng"),
            ("vien_nau_do", "Viền nâu đỏ"),
            ("vet_tron", "Đốm tròn hoặc bầu dục nhỏ"),
            ("soc_gon_song", "Vệt từ mép lá vào, bờ gợn sóng"),
            ("trang_kho_mep", "Mép hoặc chóp lá trắng khô thành mảng"),
            ("soc_giua_gan", "Sọc hẹp nằm giữa các gân"),
            ("trong_mo", "Vết mới trong, như thấm nước"),
            ("gion_dich", "Sáng sớm có giọt dịch đục vàng"),
            ("van_bau_duc", "Vết bầu dục loang thành vằn"),
            ("sat_mat_nuoc", "Vết bắt đầu ở bẹ sát mặt nước"),
            ("vet_be_dong", "Vết trên bẹ lá đòng, viền nâu, tâm xám"),
            ("khong_co_vet", "Không có vết bệnh giới hạn rõ"),
        ],
    },
    {
        "id": "flower",
        "title": "Bông và hạt",
        "kind": "multi",
        "exclusive": ["khong_hai_bong"],
        "why": (
            "Các triệu chứng cổ bông thắt, bông nghẹn, vỏ hạt lem hay cục nấm hoa cúc giúp phân tách rõ "
            "4 bệnh giai đoạn sinh thực dễ nhầm nhau: Đạo ôn cổ bông, Thối bẹ, Lem lép hạt và Bệnh hoa cúc."
        ),
        "options": [
            ("co_bong_thot", "Cổ bông nâu đen, thắt, dễ gãy"),
            ("bong_bac", "Bông bạc trắng, hạt lép"),
            ("bong_nghen", "Bông nghẹn, trỗ không thoát"),
            ("hat_lem", "Vỏ hạt lem nâu hoặc đen"),
            ("hat_hoa_cuc", "Hạt thành cục tròn vàng hoặc xanh lục"),
            ("khong_hai_bong", "Bông và hạt chưa thấy khác thường"),
        ],
    },
    {
        "id": "plant",
        "title": "Dáng cây, thân và rễ",
        "kind": "multi",
        "why": (
            "Biến dạng toàn cây (lùn, xoắn lá, nhiều chồi), tình trạng ruột thân và bộ rễ (rễ đen, mùi hôi H2S, phình chóp) "
            "giúp phân biệt bệnh Virus, Thối thân/Sâu đục thân với các rối loạn phi sinh học (ngộ độc hữu cơ, phèn, mặn, thiếu phân)."
        ),
        "options": [
            ("lun", "Cây lùn hơn hẳn cây xung quanh"),
            ("la_vang_tu_chop", "Lá vàng từ chóp xuống, có thể vàng cam"),
            ("la_xoe", "Lá xòe ngang"),
            ("la_xoan", "Lá non xoắn, dựng"),
            ("la_xanh_dam", "Lá xanh đậm, dày, gân phồng"),
            ("mep_rang_cua", "Mép lá rách hoặc gợn như răng cưa"),
            ("nhieu_choi", "Rất nhiều chồi nhỏ, lá hẹp như bụi cỏ"),
            ("ma_heo", "Mạ héo rồi khô cả cây"),
            ("la_cuon", "Lá cuốn, chuyển màu rơm"),
            ("cay_do", "Cây đổ"),
            ("long_trong_thoi", "Chẻ thân thấy ruột lóng thâm, mục"),
            ("thay_sau_trong_than", "Trong thân có sâu hoặc phân sâu"),
            ("re_den", "Rễ đen, ít rễ trắng"),
            ("re_thoi_hoi", "Rễ thối nhũn, bùn có mùi hôi trứng thối"),
            ("re_vang_phinh", "Rễ ngắn, vàng nâu hoặc phình chóp (kiểu phèn)"),
            ("la_do_tim", "Lá già đỏ tím"),
            ("chay_chop", "Chóp lá cháy trắng hoặc nâu, không thành vết riêng"),
            ("vang_deu", "Vàng đều kiểu thiếu phân"),
            ("la_non_soc_trang", "Lá non trắng hoặc sọc trắng giữa gân"),
        ],
    },
    {
        "id": "field",
        "title": "Ruộng và thời tiết",
        "kind": "multi",
        "why": (
            "Điều kiện ruộng và thời tiết (rầy nâu, mưa bão, ẩm sương, thừa đạm, rơm chưa phân hủy, đất phèn/mặn) "
            "giúp củng cố độ tin cậy của chẩn đoán và đưa ra các lưu ý phòng trừ an toàn phù hợp."
        ),
        "options": [
            ("ray_nau", "Có rầy nâu"),
            ("mua_bao", "Vừa mưa to hoặc gió mạnh"),
            ("am_suong", "Ẩm cao, sương, trời mát hoặc âm u"),
            ("thua_dam", "Bón thừa đạm hoặc lá xanh đậm do đạm"),
            ("sa_day", "Sạ hoặc cấy dày"),
            ("ung", "Ruộng úng, ít thoáng"),
            ("rom_chua_phan", "Vùi rơm rạ chưa phân hủy"),
            ("dat_phen", "Đất phèn"),
            ("dat_man", "Đất hoặc nước mặn"),
        ],
    },
]

CODE_LABELS = {code: label for step in STEPS for code, label in step["options"]}

EARLY_STAGES = {"stage_ma", "stage_de_nhanh"}
REPRODUCTIVE_STAGES = {"stage_lam_dong", "stage_tro", "stage_chin"}
LESION_CODES = {
    code
    for step in STEPS
    if step["id"] == "lesion"
    for code, _ in step["options"]
    if code != "khong_co_vet"
}
PANICLE_CODES = {
    "bo_phan_co_bong",
    "bo_phan_hat",
    "co_bong_thot",
    "bong_bac",
    "bong_nghen",
    "hat_lem",
    "hat_hoa_cuc",
}


EXAMPLES = [
    {
        "name": "Đạo ôn lá lúc đẻ nhánh",
        "codes": [
            "stage_de_nhanh",
            "bo_phan_la",
            "vet_thoi",
            "tam_xam_trang",
            "vien_nau_do",
            "am_suong",
            "thua_dam",
            "sa_day",
        ],
        "fuzzy": {"ty_le_hai": 32, "toc_do_lan": 7.0, "am_do": 90, "mat_do_ray": 1},
    },
    {
        "name": "Đạo ôn cổ bông",
        "codes": [
            "stage_tro",
            "bo_phan_co_bong",
            "co_bong_thot",
            "bong_bac",
            "am_suong",
            "thua_dam",
            "vet_thoi",
        ],
        "fuzzy": {"ty_le_hai": 40, "toc_do_lan": 8.0, "am_do": 92, "mat_do_ray": 0},
    },
    {
        "name": "Bạc lá sau mưa",
        "codes": [
            "stage_lam_dong",
            "bo_phan_la",
            "soc_gon_song",
            "trang_kho_mep",
            "gion_dich",
            "mua_bao",
            "thua_dam",
        ],
        "fuzzy": {"ty_le_hai": 35, "toc_do_lan": 7.5, "am_do": 88, "mat_do_ray": 1},
    },
    {
        "name": "Khô vằn ruộng dày",
        "codes": [
            "stage_de_nhanh",
            "bo_phan_be_la",
            "van_bau_duc",
            "sat_mat_nuoc",
            "sa_day",
            "thua_dam",
            "ung",
        ],
        "fuzzy": {"ty_le_hai": 22, "toc_do_lan": 5.0, "am_do": 86, "mat_do_ray": 1},
    },
    {
        "name": "Lùn xoắn lá",
        "codes": [
            "stage_de_nhanh",
            "bo_phan_ca_cay",
            "lun",
            "la_xoan",
            "mep_rang_cua",
            "la_xanh_dam",
            "ray_nau",
        ],
        "fuzzy": {"ty_le_hai": 18, "toc_do_lan": 6.0, "am_do": 76, "mat_do_ray": 14},
    },
    {
        "name": "Ngộ độc hữu cơ",
        "codes": [
            "stage_ma",
            "bo_phan_re",
            "re_den",
            "re_thoi_hoi",
            "rom_chua_phan",
            "la_do_tim",
            "ung",
            "khong_co_vet",
        ],
        "fuzzy": {"ty_le_hai": 28, "toc_do_lan": 4.0, "am_do": 80, "mat_do_ray": 0},
    },
]
