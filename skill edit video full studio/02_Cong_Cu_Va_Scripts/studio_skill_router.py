#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bộ điều phối & kiểm định kiến trúc 4 Skill Trụ Cột + 53 Mô-đun chuẩn Full Studio"""

from __future__ import annotations

import argparse
import concurrent.futures
from dataclasses import dataclass
from pathlib import Path
import py_compile
import re
import subprocess
import sys
import tempfile
import time
import unicodedata


for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors=_stream.errors)


SKILL_STORE = Path(".agents") / "skills_modules"
PILLARS_DIR = Path(".agents") / "skills"
PILLAR_SKILLS: tuple[str, ...] = (
    "studio-cinema-pharma-ads",
    "studio-design-docs",
    "studio-qc-ops",
    "studio-video-motion",
)
AFTER_EFFECTS_KEYWORDS = (
    "after effects",
    "after effects 2027",
    "afterfx",
    "ae 2027",
    "ae2027",
    "lossless alpha",
)
AFTER_EFFECTS = Path(
    "C:/Program Files/Adobe/Adobe After Effects 2027/Support Files/AfterFX.exe"
)
IGNORED_DIR_PARTS = {"__pycache__", "node_modules", ".git", ".venv", "venv"}


@dataclass(frozen=True)
class Skill:
    guide: Path
    name: str
    description: str
    scripts: tuple[str, ...]
    templates: tuple[str, ...]

    @property
    def slug(self) -> str:
        return self.guide.parent.name


@dataclass(frozen=True)
class Route:
    priority: int
    skills: tuple[str, ...]
    keywords: tuple[str, ...]


# Kỹ năng đầu xử lý yêu cầu chính. Các mục sau hỗ trợ cùng quy trình.
ROUTES = (
    # --- Tác nhân Google Flow (Flow Agent · Tư duy sâu Gemini Neon · Omni 1.2 Flash 0% Veo · Nano Banana 3) ---
    Route(
        166,
        ("phim-ai-flow-prompt", "cinema-camera-and-staging", "photoshop-pro-studio"),
        (
            "tác nhân flow",
            "tac nhan flow",
            "flow agent",
            "flow_agent_run",
            "flow_agent_runner",
            "multi_shot",
            "extend_video",
            "edit_video",
            "character_builder",
            "try_on_outfit",
            "relight",
            "erase_object",
            "cutout_bg",
            "swap_subject",
        ),
    ),
    # --- 4 Siêu Kỹ Năng Mới V8 & V8.5 (#48, #49, #50, #51) ---
    Route(
        164,
        ("canva-brand-autofill-bridge", "agency-client-deliverables", "salon-fnb-bds-brand-factory"),
        (
            "canva csv bulk create",
            "canva bulk create",
            "canva csv",
            "bulk create",
            "canva brand check",
            "canva resize",
            "canva autofill",
            "canva brandkit",
            "canva brand kit",
            "canva_csv_campaign_matrix",
            "canva-brand-autofill-bridge",
            "ma trận csv canva",
            "ma tran csv canva",
            "xuất csv canva",
            "xuat csv canva",
            "autofill canva",
            "canva",
            "1080x1350",
        ),
    ),
    Route(
        163,
        ("zalo-fb-readonly-intel", "an-vuong-daily-autopilot", "agency-client-deliverables"),
        (
            "zalo-fb-readonly-intel",
            "zalo whitelist",
            "zalo_target_ok",
            "kiểm tra zalo",
            "kiem tra zalo",
            "kiểm tra đích zalo",
            "kiem tra dich zalo",
            "check zalo target",
            "check-zalo-target",
            "check zalo",
            "chống nhắn nhầm zalo",
            "chong nhan nham zalo",
            "nhắn tin zalo",
            "nhan tin zalo",
            "gửi zalo",
            "gui zalo",
            "zalo",
            "quét chỉ đọc",
            "quet chi doc",
            "readonly_knowledge_digest",
            "nhật ký cập nhật kiến thức zalo",
            "nhat ky cap nhat kien thuc zalo",
            "bóc tách ctkm",
            "boc tach ctkm",
            "nhóm zalo an vượng",
            "nhom zalo an vuong",
            "droppii an vượng",
            "droppii an vuong",
            "group fb an vượng",
            "group fb an vuong",
            "cộng đồng droppii",
            "cong dong droppii",
            "ct hằng",
            "ct hang",
            "quản lý ms",
            "quan ly ms",
        ),
    ),
    Route(
        161,
        ("ai-video-account-rotator", "phim-ai-flow-prompt", "htpm-k6-master-producer"),
        (
            "ai-video-account-rotator",
            "xoay vòng tài khoản",
            "xoay vong tai khoan",
            "xoay vòng nick",
            "xoay vong nick",
            "xoay vòng ai",
            "xoay vong ai",
            "điều phối tài khoản",
            "dieu phoi tai khoan",
            "tài khoản video ai",
            "tai khoan video ai",
            "quota tài khoản",
            "quota tai khoan",
            "account rotator",
            "quota scheduler",
            "multi_account_quota_scheduler",
            "chia batch tab",
            "gemini web pro",
            "gemini web",
            "carbon cao",
            "carbon high",
            "google ai ultra",
            "google ai studio",
            "aistudio",
            "gemini_aistudio_ask",
            "gemini-decision-2",
            "nano banana 3",
            "flow music",
            "project genie",
            "google vids",
            "u/0..u/9",
            "u0 u9",
            "cạn điểm",
            "can diem",
            "đổi nick",
            "doi nick",
            "capcutvid274",
            "studio_account",
            "chatgpt plus htpm",
            "tạo ảnh 4 tầng",
            "tao anh 4 tang",
            "tạo video 4 tầng",
            "tao video 4 tang",
            "chế độ thành phần flow",
            "flow thanh phan",
            "ingredients flow",
            "sora muse",
        ),
    ),
    Route(
        159,
        ("salon-fnb-bds-brand-factory", "tvc-khong-gian-dich-vu", "podcast-doanh-nhan-bds"),
        (
            "salon-fnb-bds-brand-factory",
            "feel chicken",
            "gà rán",
            "ga ran",
            "skanest",
            "yến sào skanest",
            "yen sao skanest",
            "yến sào",
            "yen sao",
            "f20 skanest",
            "f20 yến",
            "f20 yen",
            "win hair salon",
            "win hair",
            "ms nội thất",
            "ms noi that",
            "minn seii",
            "ms bđs",
            "ms bds",
            "salon fnb",
            "salon f&b",
            "brand factory",
            "thương hiệu đa ngành",
            "thuong hieu da nganh",
            "multi_industry_brand_composer",
            "f&b",
            "fnb",
            "nội thất",
            "noi that",
            "bảng màu ngành",
            "bang mau nganh",
        ),
    ),
    # --- 5 Siêu Nâng Cấp V8.5 Trên Các Kỹ Năng Cốt Lõi ---
    Route(
        158,
        ("capcut-pro-editor", "hyperframes", "hyperframes-cli"),
        (
            "capcut hyperframes bridge",
            "capcut hyperframes",
            "capcut->hyperframes",
            "capcut to hyperframes",
            "capcut sang hyperframes",
            "capcut_to_hyperframes_bridge",
            "chuyển draft sang hyperframes",
            "chuyen draft sang hyperframes",
            "capcut bridge",
        ),
    ),
    Route(
        158,
        ("phim-ai-flow-prompt", "video-qc-auditor", "ai-video-account-rotator"),
        (
            "k4 cast bible",
            "cast bible",
            "k4_character_cast_bible_guard",
            "chống hộp giả",
            "chong hop gia",
            "sku_ref",
            "hồ sơ dna nhân vật",
            "ho so dna nhan vat",
            "khóa nhân vật k4",
            "khoa nhan vat k4",
            "ch-mc",
            "ch-cd",
            "ch-cth",
        ),
    ),
    Route(
        158,
        ("tvc-khong-gian-dich-vu", "salon-fnb-bds-brand-factory", "hyperframes"),
        (
            "tvc showroom kol",
            "tvc showroom",
            "showroom kol",
            "thẻ tên đôi",
            "the ten doi",
            "kol lowerthird",
            "lowerthird",
            "lower third",
            "spatial_tvc_kol_lowerthird_builder",
            "bảng đen vàng fcp",
            "bang den vang fcp",
            "23 màu âm whoosh",
            "23 mau am whoosh",
            "phụ đề 43px",
            "phu de 43px",
        ),
    ),
    Route(
        158,
        ("media-use", "voice-studio-omnivoice-master", "video-qc-auditor"),
        (
            "smart bgm 38dbfs",
            "smart bgm 38 dbfs",
            "smart bgm",
            "38dbfs",
            "38 dbfs",
            "chống đè nhạc nền",
            "chong de nhac nen",
            "subtitle burn",
            "burn ass",
            "gắn phụ đề ass",
            "gan phu de ass",
            "smart_bgm_and_subtitle_burn_v8",
            "sidechain ducking",
            "voice pocket eq",
        ),
    ),
    Route(
        154,
        ("remotion-create", "remotion-best-practices", "remotion-studio"),
        (
            "remotion init",
            "khởi tạo dự án remotion",
            "khoi tao du an remotion",
            "khởi tạo remotion",
            "khoi tao remotion",
            "tạo dự án remotion",
            "tao du an remotion",
            "studio_remotion_project_init",
            "remotion create",
            "new remotion",
            "tạo video remotion",
            "remotion project init",
            "scaffold dự án remotion",
        ),
    ),
    # --- 4 Siêu Kỹ Năng Mới V7 ---
    Route(
        156,
        ("htpm-k6-master-producer", "talking-head-ngoi-ban", "video-qc-auditor"),
        (
            "htpm k6",
            "k6 hang thu",
            "k6 hằng thu",
            "hang thu k6",
            "hằng thu k6",
            "htpm sku",
            "ngoc long hoan",
            "ngọc long hoàn",
            "vien dat hop xanh",
            "viên đặt hộp xanh",
            "romance love",
            "romance vip",
            "gel phu khang",
            "gel phụ khang",
            "dieu kinh ht",
            "điều kinh ht",
            "da day ht",
            "dạ dày ht",
            "lt plus",
            "sp_cutout",
            "htpm_sku_and_delivery_guard",
        ),
    ),
    Route(
        138,
        ("htpm-k6-master-producer", "talking-head-ngoi-ban", "agency-client-deliverables"),
        ("htpm", "hằng thu pharma", "hang thu pharma", "hằng thu", "hang thu"),
    ),
    Route(
        155,
        ("voice-studio-omnivoice-master", "media-use", "video-qc-auditor"),
        (
            "voice studio",
            "omnivoice",
            # Kho 32 giọng VoiceStudio (đồng bộ 17/12/2026): THANH THANH TVC 78ef243f (mã cũ) -> Thanh Thanh giọng Bắc bcd202e4
            "thanh thanh tvc",
            "78ef243f",
            "khánh ái",
            "khanh ai",
            "0f307dd4",
            "thanh thanh (nữ quảng cáo)",
            "bcd202e4",
            "kho 32 giọng",
            "32 giọng",
            "32 giong",
            "xoay vòng giọng",
            "xoay vong giong",
            "3900/profiles",
            "nhân bản giọng",
            "nhan ban giong",
            "clone giọng",
            "clone giong",
            "căn lưới 24fps",
            "can luoi 24fps",
            "snap 24fps",
            "lưới 24fps",
            "cắt từ lặp",
            "cat tu lap",
            "từ lặp whisper",
            "tu lap whisper",
            "de-repeat",
            "runtimespecsready",
            "vo_24fps_grid_and_de_repeat",
            "tts studio",
            "lồng tiếng",
            "long tieng",
        ),
    ),
    Route(
        154,
        ("dao-ly-storytelling-vf", "voice-studio-omnivoice-master", "video-qc-auditor"),
        (
            "đạo lý",
            "dao ly",
            "storytelling",
            "chữa lành",
            "chua lanh",
            "triết lý sống",
            "triet ly song",
            "chiêm nghiệm",
            "chiem nghiem",
            "hệ thống vf",
            "he thong vf",
            "vf check",
            "vf look",
            "cỡ cảnh",
            "co canh",
            "nhịp thở cảm xúc",
            "non-speech rms",
            "dao_ly_shot_cadence_planner",
            "t tr c",
        ),
    ),
    Route(
        158,
        ("multi-platform-publish-matrix", "video-qc-auditor", "agency-client-deliverables"),
        (
            "xuất bản đa nền tảng",
            "xuat ban da nen tang",
            "publish matrix",
            "ma trận xuất bản",
            "ma tran xuat ban",
            "đăng tiktok",
            "dang tiktok",
            "youtube shorts",
            "facebook reels",
            "tv showroom",
            "phân luồng ngang",
            "phan luong ngang",
            "bàn giao đa kênh",
            "delivery validator",
            "platform delivery",
            "caption hashtags",
            "pre-publish",
            "kiểm định gói xuất bản",
            "platform_delivery_validator",
        ),
    ),
    # --- Sản xuất nội dung, Thương hiệu & Kịch bản ---
    Route(
        150,
        ("phim-ai-flow-prompt", "video-qc-auditor", "hyperframes"),
        (
            "k4",
            "chuyện trong nhà",
            "phim ngắn",
            "phim gia đình",
            "mẹ chồng nàng dâu",
            "drama gia đình",
            "phim cổ trang",
            "prompt flow",
            "flow prompt",
            "google flow",
            "phim ai",
            "ai short film",
            "flow storyboard",
            "flow_storyboard_compiler",
        ),
    ),
    Route(
        147,
        # Phim gia đình chị Hằng là của An Vượng (AVPM), không phải Hằng Thu Pharma
        ("an-vuong-daily-autopilot", "phim-ai-flow-prompt", "video-qc-auditor"),
        ("an vượng", "an vuong", "anvuong", "avpm", "chị hằng", "chi hang", "gia đình chị hằng", "gia dinh chi hang", "bojomi", "droppii", "chị hậu", "xoay trang phục", "av protein", "curcumilk", "collamela", "avpm_autopilot_guard"),
    ),
    Route(
        159,
        ("talking-head-ngoi-ban", "htpm-k6-master-producer", "talking-head-v3"),
        (
            "ngồi bàn batch",
            "ngoi ban batch",
            "ngoi ban v8",
            "behind_shoulder_card_generator",
            "14 reels",
            "5 theme variants",
            "edgesweep_gold",
            "lightsweep_emerald",
            "strokeup_ruby",
            "neonnumber_cyan",
            "ringsbg_amber",
            "xòe quạt 3d",
            "xoe quat 3d",
            "lật 3d sau vai",
            "carousel sau lưng",
            "chữ nhấn đỉnh đầu",
            "tắt phụ đề dưới",
        ),
    ),
    Route(
        145,
        ("talking-head-ngoi-ban", "htpm-k6-master-producer", "talking-head-v3"),
        ("ngồi bàn", "behind shoulder", "seated talking head", "desk talking head", "ngoi_ban_v6_validator_and_planner"),
    ),
    Route(
        146,
        ("kobe-motion-talking-head", "hyperframes", "media-use"),
        ("kobe motion", "kobe", "circle pip", "dark cyber", "light pastel saas", "10 kịch bản 3-hook", "plan_10_scripts_3hooks"),
    ),
    Route(
        136,
        ("talking-head-v3", "hyperframes", "video-qc-auditor"),
        ("talking head v3", "bojomi", "split b-roll", "talking_head_v3_master_pipeline"),
    ),
    Route(
        92,
        ("talking-head-v3", "talking-head-ngoi-ban", "hyperframes"),
        ("talking head", "chuyên gia tư vấn", "dược sĩ tư vấn"),
    ),
    Route(
        146,
        ("viet-han-video-ban-hang", "video-qc-auditor", "agency-client-deliverables"),
        ("việt hàn", "thiện trang", "bento y tế", "medical ads", "quảng cáo phòng khám", "11 lufs", "master_ads_loudness_11lufs"),
    ),
    Route(
        152,
        ("tvc-qc-san-pham", "hyperframes", "video-qc-auditor"),
        (
            "tvc sản phẩm",
            "tvc qc sản phẩm",
            "quảng cáo sản phẩm",
            "product tvc",
            "product commercial",
            "silk satin",
            "3d silk-satin",
            "gold glitter bling",
            "beat grid",
            "beat-grid 0.25s",
            "packshot",
            "tvc quảng cáo",
            "endcard bling",
            "tvc factory",
            "tvc full episode",
            "tvc_full_episode_generator",
            "sinh dự án tvc",
            "portal transitions",
            "showcase 3d thành phần",
            "brand end-card",
        ),
    ),
    Route(
        150,
        ("tvc-khong-gian-dich-vu", "salon-fnb-bds-brand-factory", "hyperframes"),
        (
            "tvc dịch vụ",
            "tvc không gian",
            "tvc cơ sở",
            "tvc phòng khám",
            "tvc nhà hàng",
            "service tvc",
            "venue commercial",
            "lut nvenc",
            "nvenc_lut_and_flash_sanitizer",
            "capcut beauty round-trip",
            "khử nháy luma",
        ),
    ),
    Route(
        144,
        ("tvc-khong-gian-dich-vu", "salon-fnb-bds-brand-factory", "tvc-qc-san-pham"),
        ("salon", "spa", "showroom"),
    ),
    Route(132, ("tvc-qc-san-pham", "tvc-khong-gian-dich-vu", "hyperframes"), AFTER_EFFECTS_KEYWORDS),
    Route(
        140,
        ("podcast-doanh-nhan-bds", "media-use", "video-qc-auditor"),
        ("podcast", "bđs", "bất động sản", "doanh nhân", "real estate", "business interview", "băng ngọc", "podcast_bds_pack_builder"),
    ),
    # --- Hậu kỳ, Đồ họa, Phân tích mẫu & Nghiệm thu ---
    Route(
        155,
        ("photoshop-pro-studio", "ps", "tvc-qc-san-pham"),
        (
            "cắt lưới 2x2",
            "cat luoi 2x2",
            "chia lưới 2x2",
            "lưới 2x2",
            "luoi 2x2",
            "quad 2x2",
            "split quad",
            "split-quad",
            "quad_splitter_and_contact_sheet",
            "contact sheet",
            "bảng duyệt ảnh",
            "bang duyet anh",
            "unify-bg",
            "đồng bộ nền 4 mảnh",
            "ảnh lưới 2x2",
        ),
    ),
    Route(
        160,
        ("photoshop-pro-studio", "ps", "brand-kit-cutout-vault"),
        (
            "chữ 3d vàng photoshop",
            "chu 3d vang photoshop",
            "3d gold text photoshop",
            "gold champagne text jsx",
            "silk satin ruby jsx",
            "ps_vietnamese_3d_gold_text_layer_jsx",
            "dodge burn trắng răng",
            "dodge and burn photoshop",
            "trắng răng tự nhiên photoshop",
            "retouch nha khoa việt hàn",
            "ps_editorial_dodge_burn_and_smile_jsx",
            "mood lighting lut photoshop",
            "gobo window shadow photoshop",
            "3d lut color lookup photoshop",
            "ps_commercial_mood_lighting_lut_jsx",
            "in ấn standee bleed cmyk",
            "in an standee bleed cmyk",
            "wobbler nhà thuốc preflight",
            "print bleed 300dpi photoshop",
            "ps_4k_print_bleed_and_cmyk_preflight",
            "camera raw xmp batch",
            "acr batch preset photoshop",
            "smart filter camera raw xmp",
            "ps_camera_raw_batch_xmp_applicator_jsx",
            "hdr nội thất bất động sản photoshop",
            "hdr noi that bat dong san photoshop",
            "window pull photoshop hdr",
            "ms nội thất hdr photoshop",
            "ps_hdr_property_interior_merge_jsx",
            "lọc ảnh workshop sự kiện",
            "loc anh workshop su kien",
            "cull ảnh workshop",
            "contact sheet sự kiện workshop",
            "ps_workshop_event_cull_and_group_grade",
            "chỉnh màu đèn hỗn hợp workshop",
            "chinh mau den hon hop workshop",
            "khử ám tím led workshop",
            "chỉnh ảnh workshop da tự nhiên",
            "ps_workshop_mixed_lighting_skin_fix_jsx",
            "retouch ảnh tập thể workshop",
            "retouch anh tap the workshop",
            "khử bóng trán flash diễn giả",
            "kéo sáng mặt hàng sau workshop",
            "ps_workshop_group_portrait_harmonizer_jsx",
            "bento album workshop collage",
            "ghep album bento workshop",
            "recap collage photoshop",
            "ps_workshop_bento_album_and_recap_collage_jsx",
            "đồng bộ màu keyframe xmp workshop",
            "dong bo mau keyframe xmp workshop",
            "approved keyframe delta matcher",
            "ps_workshop_lightroom_xmp_sync_and_batch_runner",
            "cân bằng da nhiều khuôn mặt workshop",
            "can bang da nhieu khuon mat workshop",
            "ps_workshop_auto_face_skin_zone_calibrator_jsx",
            "exif lens profile distortion ca workshop",
            "bù méo góc rộng khử viền tím led",
            "ps_workshop_exif_lens_profile_correction_jsx",
            "kiểm toán đồng nhất màu album workshop",
            "kiem toan dong nhat mau album workshop",
            "ps_workshop_sequence_consistency_auditor",
            "trang duyệt ảnh before after workshop",
            "proofing split slider workshop",
            "ps_workshop_client_proofing_gallery_builder",
        ),
    ),
    Route(
        160,
        ("ps", "photoshop-pro-studio", "brand-kit-cutout-vault"),
        (
            "ảnh sàn shopee tiktokshop",
            "anh san shopee tiktokshop",
            "shopee listing psd",
            "infographic usp photoshop",
            "ps_shopee_tiktokshop_listing_psd_builder",
            "mockup smart object batch",
            "thay smart object hàng loạt",
            "placedLayerEditContents mockup",
            "ps_perspective_smart_object_mockup_injector",
            "uxp bridge recover modal",
            "photoshop_busy recover",
            "neural filter uxp batchplay",
            "select and mask rìa tóc uxp",
            "ps_uxp_live_workflow_and_recovery",
            "thumbnail a/b 3-hook photoshop",
            "ab variant thumbnail psd",
            "pain desire contrarian thumb",
            "ps_social_thumbnail_ab_variant_generator",
            "dọn vật thừa ảnh workshop mcp",
            "don vat thua anh workshop mcp",
            "xóa chai nước biển exit workshop",
            "xuất 2048px web fullres workshop",
            "ps_event_distraction_cleanup_and_export_mcp",
            "kiểm tra sẵn sàng chỉnh ảnh workshop",
            "kiem tra san sang chinh anh workshop",
            "workshop readiness preflight photoshop",
            "ps_live_test_workshop_readiness_preflight",
            "thẻ tên vip diễn giả",
            "thẻ tên vip diễn giả workshop",
            "the ten vip dien gia workshop",
            "quote card workshop",
            "quote card testimonial workshop",
            "chứng nhận workshop photoshop",
            "ps_workshop_vip_namecard_and_testimonial_jsx",
            "mcp batch chunk checkpoint rollback photoshop",
            "ps_mcp_batch_session_orchestrator_and_rollback",
            "banner recap story highlights standee workshop",
            "ps_workshop_live_banner_and_standee_jsx",
        ),
    ),
    Route(
        160,
        ("brand-kit-cutout-vault", "photoshop-pro-studio", "ps"),
        (
            "tách nền chai thủy tinh defringe",
            "tach nen chai thuy tinh defringe",
            "glass specular cutout photoshop",
            "khử viền nền caro cutout",
            "ps_glass_gloss_and_edge_defringe_jsx",
            "bóng tiếp đất ambient occlusion cutout",
            "bong tiep dat ambient occlusion cutout",
            "natural floor contact shadow jsx",
            "ps_natural_floor_contact_shadow_jsx",
            "ghép ảnh workshop với sản phẩm thật",
            "ghep anh workshop voi san pham that",
            "recap workshop 9:16 16:9 sản phẩm",
            "ps_workshop_stage_product_composite_jsx",
            "kiểm toán alpha sp cutout",
            "vá kênh alpha cutout bị mất",
            "cutout_alpha_repair_and_integrity_auditor",
        ),
    ),
    Route(
        190,
        ("multi-platform-publish-matrix", "photoshop-pro-studio"),
        (
            "caption album workshop zalo oa alt text",
            "workshop_event_album_caption_and_seo_packer",
        ),
    ),
    Route(
        190,
        ("capcut-pro-editor", "photoshop-pro-studio"),
        (
            "slideshow ảnh workshop theo nhịp bpm capcut",
            "capcut_workshop_photo_beat_slideshow_builder",
        ),
    ),
    Route(
        190,
        ("agency-client-deliverables", "photoshop-pro-studio"),
        (
            "bàn giao ảnh workshop web fullres ct hằng",
            "workshop_client_handover_zip_and_link_pack",
        ),
    ),
    Route(
        192,
        ("capcut-pro-editor", "video-qc-auditor"),
        (
            "j cut l cut micro fade",
            "cầu nối j cut l cut",
            "capcut_jcut_lcut_and_micro_fade_timeline_surgeon",
        ),
    ),
    Route(
        192,
        ("studio-multi-brand-voice-and-bgm-mastering-hub", "video-qc-auditor"),
        (
            "đo non speech rms",
            "non speech rms 38 dbfs",
            "chống đè nhạc nền có sẵn",
            "multibrand_non_speech_bgm_detector_and_auto_duck_ffgraph",
        ),
    ),
    Route(
        165,
        ("blender-3d-ai-cinema", "phim-ai-flow-prompt", "tvc-qc-san-pham"),
        (
            "blender-3d-ai-cinema",
            "blender 3d ai cinema",
            "blender 5.3",
            "blender_scene_helper",
            "sân khấu 3d thô blender",
        ),
    ),
    Route(
        145,
        ("photoshop-pro-studio", "ps", "tvc-qc-san-pham"),
        ("psd", "birefnet", "retouch", "retouch ảnh", "cutout ảnh", "icc srgb", "poster 4 nhóm", "ps2026_commercial_batch_studio", "chuẩn hóa cutout"),
    ),
    Route(
        149,
        ("ps", "photoshop-pro-studio"),
        ("generative fill", "generative expand", "firefly", "photoshop mcp", "ps_mcp", "ps_batch", "ps_recipe", "eye_socket_guard", "harmonize", "ps_mcp_recipe_generator"),
    ),
    Route(122, ("ps", "photoshop-pro-studio", "tvc-qc-san-pham"), ("photoshop", "ps", "ps 2026", "photoshop 2026")),
    Route(
        142,
        ("capcut-pro-editor", "video-qc-auditor", "media-use"),
        ("capcut", "draft_content.json", "micro fade", "micro zoom", "draft doctor", "capcut_draft_doctor_and_safezone"),
    ),
    Route(
        142,
        ("premiere-pro-master-editor", "video-qc-auditor", "media-use"),
        ("premiere pro", "premiere", "xmeml", "final cut pro 7 xml", "fcp 7 xml", "premiere_xml_and_qc_bridge"),
    ),
    Route(
        152,
        ("reverse-any-video", "style-sampling", "hyperframes"),
        (
            "reverse video",
            "reverse a video",
            "reverse engineer video",
            "reverse engineer a video",
            "video reverse engineering",
            "phân tích video mẫu",
            "phân tích video tham chiếu",
            "tái tạo video",
            "dựng lại video",
            "video dna",
            "video_dna_reverse_engineer",
            "复刻这个视频",
            "照着这个视频做一个",
        ),
    ),
    Route(
        148,
        ("style-sampling", "reverse-any-video", "hyperframes"),
        (
            "style sampling",
            "theo phong cách",
            "in the style of",
            "sample this style",
            "an episode of",
            "nhân bản dna",
            "nhân bản tập",
            "clone episode",
            "episode dna",
            "episode_dna_cloner",
            "用这个风格做一集",
        ),
    ),
    Route(
        157,
        ("video-qc-auditor", "multi-platform-publish-matrix", "hyperframes"),
        (
            "kiểm duyệt",
            "nghiệm thu video",
            "forensic qc",
            "qc video",
            "video qc",
            "quality control",
            "batch qc",
            "qc_pass.json",
            "forensic_qc_analyzer",
            "kiểm duyệt hàng loạt",
        ),
    ),
    Route(120, ("video-qc-auditor", "hyperframes", "media-use"), ("qc", "forensic")),
    Route(
        130,
        ("media-use", "voice-studio-omnivoice-master", "hyperframes"),
        ("micro sfx", "mix audio", "phối âm", "phối bgm", "audio ducking", "voiceover", "tactile sfx", "studio_audio_sfx_mixer"),
    ),
    # --- HyperFrames, Figma & Trình chiếu ---
    Route(
        144,
        ("figma", "hyperframes", "hyperframes-registry"),
        ("figma", "figma.com", "figma tokens", "design tokens", "brandkit css", "brand-tokens.css", "figma_tokens_to_brandkit"),
    ),
    Route(
        144,
        ("slideshow", "hyperframes", "openai-pptx"),
        ("hyperframes slideshow", "hyperframes present", "presenter mode", "slideshow", "pitch deck", "agency pitch", "slide thuyết trình html", "speaker notes", "agency_pitch_deck_builder"),
    ),
    Route(
        146,
        ("remotion-to-hyperframes", "hyperframes", "remotion-best-practices"),
        ("remotion to hyperframes", "remotion sang hyperframes", "chuyển remotion", "port remotion", "tsx to html", "tsx_to_hf_mapper", "chuyển tsx"),
    ),
    Route(
        142,
        ("hyperframes-cli", "hyperframes", "hyperframes-registry"),
        ("hyperframes cli", "hyperframes check", "hyperframes render", "hyperframes preview", "hyperframes preflight", "render preflight", "kiểm tra trước render", "hyperframes_render_preflight"),
    ),
    Route(
        142,
        ("hyperframes-registry", "hyperframes", "hyperframes-cli"),
        ("hyperframes registry", "hyperframes add", "hyperframes catalog", "crt scanlines", "kho 448", "448 hiệu ứng", "offline pack", "liquid glass", "fcp pack", "offline_pack_finder"),
    ),
    Route(102, ("hyperframes", "hyperframes-cli", "hyperframes-registry"), ("hyperframes", "html stage", "sân khấu html", "hyperframes_stage_auditor")),
    # --- Remotion Suite (14 skills) ---
    Route(
        138,
        ("remotion-captions", "remotion-best-practices", "remotion-markup"),
        ("remotion captions", "remotion subtitle", "phụ đề remotion", "word glow", "phụ đề phát sáng", "remotion_word_glow_builder"),
    ),
    Route(134, ("remotion-create", "remotion-best-practices", "remotion-studio"), ("remotion create", "new remotion", "tạo video remotion")),
    Route(134, ("remotion-docs", "remotion-best-practices", "remotion-markup"), ("remotion docs", "remotion documentation", "tài liệu remotion")),
    Route(
        148,
        ("remotion-interactivity", "remotion-saas", "remotion-best-practices"),
        (
            "remotion interactivity",
            "interactive remotion",
            "remotion player",
            "interactive player",
            "hotspot",
            "thẻ sku khi dừng",
            "the sku khi dung",
            "pause sku",
            "nút nhảy mốc cảnh",
            "nut nhay moc canh",
            "interactive_player_hotspot_builder",
            "zod schema",
            "video tương tác",
            "video tuong tac",
        ),
    ),
    Route(134, ("remotion-license", "remotion-docs", "remotion-saas"), ("remotion license", "remotion pricing", "giấy phép remotion")),
    Route(
        148,
        ("remotion-maps", "remotion-markup", "remotion-best-practices"),
        (
            "remotion maps",
            "remotion map",
            "bản đồ remotion",
            "ban do remotion",
            "bản đồ 3d",
            "ban do 3d",
            "3d map flyover",
            "vietnam map",
            "bản đồ việt nam",
            "ban do viet nam",
            "flyover",
            "vietnam_3d_map_flyover_builder",
            "geojson",
            "maplibre",
            "mapbox",
            "maptiler",
            "cesiumjs",
        ),
    ),
    Route(
        148,
        ("remotion-markup", "remotion-best-practices", "remotion-studio"),
        (
            "remotion markup",
            "remotion effects",
            "remotion animation",
            "remotion physics",
            "physics remotion",
            "vật lý lớp phủ",
            "vat ly lop phu",
            "overlay physics",
            "overlay_physics_tsx_presets",
            "tsx presets",
            "iris circle wipe",
            "iris-pip",
            "thread-line follow",
            "thread-follow",
            "gravity particles",
            "landing ripple",
            "5-stop specular",
            "specular-5stop",
            "drop-bounce",
            "bidirectional blur-focus",
        ),
    ),
    Route(134, ("remotion-multimedia", "remotion-render", "remotion-best-practices"), ("mediabunny", "remotion multimedia")),
    Route(
        148,
        ("remotion-render", "remotion-studio", "remotion-best-practices"),
        (
            "remotion render",
            "render remotion",
            "xuất video remotion",
            "xuat video remotion",
            "nvenc remotion",
            "remotion nvenc",
            "h264_nvenc remotion",
            "remotion gpu",
            "nvenc_remotion_render_guard",
            "prores 4444",
            "webm alpha",
            "alpha channel",
            "trong suốt remotion",
        ),
    ),
    Route(134, ("remotion-saas", "remotion-interactivity", "remotion-best-practices"), ("remotion saas", "app remotion")),
    Route(134, ("remotion-studio", "remotion-render", "remotion-best-practices"), ("remotion studio", "remotion preview", "xem trước remotion")),
    Route(134, ("remotion-upgrade", "remotion-docs", "remotion-best-practices"), ("remotion upgrade", "upgrade remotion", "nâng cấp remotion")),
    Route(
        150,
        ("remotion-best-practices", "remotion-create", "remotion-studio"),
        ("remotion safezone", "remotion scaffold", "remotion 9:16", "blur-focus remotion", "drop-bounce remotion", "remotion_safezone_scaffold"),
    ),
    Route(104, ("remotion-best-practices", "remotion-create", "remotion-studio"), ("remotion",)),
    # --- Văn phòng, Tài chính, Hợp đồng & Mẫu ---
    Route(
        160,
        ("agency-client-deliverables", "openai-xlsx", "openai-docx"),
        ("media plan", "agency pack", "bàn giao chiến dịch", "campaign handoff", "kế hoạch chiến dịch", "báo cáo nghiệm thu", "media planning", "kế hoạch 3-hook", "bộ bàn giao", "build_agency_pack"),
    ),
    Route(
        134,
        ("openai-xlsx", "agency-client-deliverables", "openai-docx"),
        ("xlsx", "xls", "csv", "tsv", "spreadsheet", "google sheets", "bảng tính", "excel", "ngân sách ads", "roas", "tồn kho sku", "lịch sản xuất video", "kpi studio", "studio_kpi_financial_sheet"),
    ),
    Route(
        146,
        ("openai-excel-live", "openai-xlsx", "agency-client-deliverables"),
        ("excel live", "excel đang mở", "excel đang hoạt động", "open excel workbook", "excel add-in"),
    ),
    Route(
        132,
        ("openai-docx", "openai-pdf", "openai-template-creator"),
        ("docx", "microsoft word", "word", "google docs", "redline", "hợp đồng", "báo giá", "kịch bản 3 cột", "kịch bản quay dựng", "client_contract_and_script_docx"),
    ),
    Route(
        162,
        ("openai-pdf", "video-qc-auditor", "openai-docx"),
        (
            "biên bản nghiệm thu pdf",
            "bien ban nghiem thu pdf",
            "qc certificate",
            "chứng nhận qc pdf",
            "chung nhan qc pdf",
            "pdf từ qc_pass",
            "pdf tu qc pass",
            "xuất pdf nghiệm thu",
            "xuat pdf nghiem thu",
            "qc_certificate_pdf_exporter",
        ),
    ),
    Route(
        134,
        ("openai-pdf", "openai-docx", "video-qc-auditor"),
        ("pdf", "acroform", "poppler"),
    ),
    Route(
        134,
        ("openai-pptx", "slideshow", "openai-template-creator"),
        ("pptx", "powerpoint", "google slides", "presentation", "slide deck", "bài thuyết trình", "storyboard pptx", "campaign_storyboard_pptx_builder"),
    ),
    Route(
        150,
        ("openai-template-creator", "openai-docx", "openai-pptx"),
        ("template skill", "tạo skill mẫu", "reusable template", "mẫu tái sử dụng", "create-template-skill"),
    ),
)


# 43/43 điểm khởi chạy Python cho toàn bộ kỹ năng có scripts/*.py (V6/V7/V8/V8.5).
PYTHON_ENTRY_POINTS = {
    "agency-client-deliverables": ("build_agency_pack.py", "--self-test"),
    "ai-video-account-rotator": ("multi_account_quota_scheduler.py", "--self-test"),
    "an-vuong-daily-autopilot": ("avpm_autopilot_guard.py", "--self-test"),
    "canva-brand-autofill-bridge": ("canva_csv_campaign_matrix.py", "--self-test"),
    "capcut-pro-editor": ("capcut_draft_doctor_and_safezone.py", "--self-test"),
    "dao-ly-storytelling-vf": ("dao_ly_shot_cadence_planner.py", "--self-test"),
    "figma": ("figma_tokens_to_brandkit.py", "--self-test"),
    "blender-3d-ai-cinema": ("blender_scene_helper.py", "--self-test"),
    "htpm-k6-master-producer": ("htpm_sku_and_delivery_guard.py", "--self-test"),
    "hyperframes": ("hyperframes_stage_auditor.py", "--self-test"),
    "hyperframes-cli": ("hyperframes_render_preflight.py", "--self-test"),
    "hyperframes-registry": ("offline_pack_finder.py", "--self-test"),
    "kobe-motion-talking-head": ("plan_10_scripts_3hooks.py", "--topic", "Video tư vấn"),
    "media-use": ("studio_audio_sfx_mixer.py", "--self-test"),
    "multi-platform-publish-matrix": ("platform_delivery_validator.py", "--self-test"),
    "openai-docx": ("client_contract_and_script_docx.py", "--self-test"),
    "openai-pdf": ("qc_certificate_pdf_exporter.py", "--self-test"),
    "openai-pptx": ("campaign_storyboard_pptx_builder.py", "--self-test"),
    "openai-xlsx": ("studio_kpi_financial_sheet.py", "--self-test"),
    "phim-ai-flow-prompt": ("flow_storyboard_compiler.py", "--help"),
    "photoshop-pro-studio": ("ps2026_commercial_batch_studio.py", "--self-test"),
    "podcast-doanh-nhan-bds": ("podcast_bds_pack_builder.py", "--self-test"),
    "premiere-pro-master-editor": ("premiere_xml_and_qc_bridge.py", "--self-test"),
    "ps": ("ps_mcp_recipe_generator.py", "--self-test"),
    "remotion-best-practices": ("remotion_safezone_scaffold.py", "--self-test"),
    "remotion-captions": ("remotion_word_glow_builder.py", "--self-test"),
    "remotion-create": ("studio_remotion_project_init.py", "--self-test"),
    "remotion-interactivity": ("interactive_player_hotspot_builder.py", "--self-test"),
    "remotion-maps": ("vietnam_3d_map_flyover_builder.py", "--self-test"),
    "remotion-markup": ("overlay_physics_tsx_presets.py", "--self-test"),
    "remotion-render": ("nvenc_remotion_render_guard.py", "--self-test"),
    "remotion-to-hyperframes": ("tsx_to_hf_mapper.py", "--self-test"),
    "reverse-any-video": ("video_dna_reverse_engineer.py", "--self-test"),
    "salon-fnb-bds-brand-factory": ("multi_industry_brand_composer.py", "--self-test"),
    "slideshow": ("agency_pitch_deck_builder.py", "--self-test"),
    "style-sampling": ("episode_dna_cloner.py", "--self-test"),
    "talking-head-ngoi-ban": ("ngoi_ban_v6_validator_and_planner.py", "--episode", "1"),
    "talking-head-v3": ("talking_head_v3_master_pipeline.py", "--self-test"),
    "tvc-khong-gian-dich-vu": ("nvenc_lut_and_flash_sanitizer.py", "--self-test"),
    "tvc-qc-san-pham": ("tvc_full_episode_generator.py", "--self-test"),
    "video-qc-auditor": ("forensic_qc_analyzer.py", "--self-test"),
    "viet-han-video-ban-hang": ("master_ads_loudness_11lufs.py", "--help"),
    "voice-studio-omnivoice-master": ("vo_24fps_grid_and_de_repeat.py", "--self-test"),
    "zalo-fb-readonly-intel": ("readonly_knowledge_digest.py", "--self-test"),
}


# Chuyển nhánh theo ngữ cảnh cho các kỹ năng có cả script V6/V7 và công cụ chuyên sâu V8/V8.5.
CONTEXT_ENTRY_POINTS: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...] = (
    (
        "capcut-pro-editor",
        (
            "capcut hyperframes bridge",
            "capcut hyperframes",
            "capcut->hyperframes",
            "capcut to hyperframes",
            "capcut sang hyperframes",
            "capcut_to_hyperframes_bridge",
            "chuyển draft sang hyperframes",
            "chuyen draft sang hyperframes",
            "capcut bridge",
        ),
        ("capcut_to_hyperframes_bridge.py", "--self-test"),
    ),
    (
        "phim-ai-flow-prompt",
        (
            "k4 cast bible",
            "cast bible",
            "k4_character_cast_bible_guard",
            "chống hộp giả",
            "chong hop gia",
            "sku_ref",
            "hồ sơ dna nhân vật",
            "ho so dna nhan vat",
            "khóa nhân vật k4",
            "khoa nhan vat k4",
            "ch-mc",
            "ch-cd",
            "ch-cth",
        ),
        ("k4_character_cast_bible_guard.py", "--self-test"),
    ),
    (
        "tvc-khong-gian-dich-vu",
        (
            "tvc showroom kol",
            "tvc showroom",
            "showroom kol",
            "thẻ tên đôi",
            "the ten doi",
            "kol lowerthird",
            "lowerthird",
            "lower third",
            "spatial_tvc_kol_lowerthird_builder",
            "bảng đen vàng fcp",
            "bang den vang fcp",
            "23 màu âm whoosh",
            "23 mau am whoosh",
            "phụ đề 43px",
            "phu de 43px",
        ),
        ("spatial_tvc_kol_lowerthird_builder.py", "--self-test"),
    ),
    (
        "media-use",
        (
            "smart bgm 38dbfs",
            "smart bgm 38 dbfs",
            "smart bgm",
            "38dbfs",
            "38 dbfs",
            "non speech rms",
            "chống đè nhạc nền",
            "chong de nhac nen",
            "subtitle burn",
            "burn ass",
            "gắn phụ đề ass",
            "gan phu de ass",
            "smart_bgm_and_subtitle_burn_v8",
            "sidechain ducking",
            "voice pocket eq",
        ),
        ("smart_bgm_and_subtitle_burn_v8.py", "--self-test"),
    ),
    (
        "talking-head-ngoi-ban",
        (
            "ngồi bàn batch",
            "ngoi ban batch",
            "ngoi ban v8",
            "behind_shoulder_card_generator",
            "14 reels",
            "5 theme variants",
            "edgesweep_gold",
            "lightsweep_emerald",
            "strokeup_ruby",
            "neonnumber_cyan",
            "ringsbg_amber",
            "xòe quạt 3d",
            "xoe quat 3d",
            "lật 3d sau vai",
            "carousel sau lưng",
            "chữ nhấn đỉnh đầu",
            "tắt phụ đề dưới",
        ),
        ("behind_shoulder_card_generator.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "lọc ảnh workshop sự kiện",
            "loc anh workshop su kien",
            "cull ảnh workshop",
            "contact sheet sự kiện workshop",
            "ps_workshop_event_cull_and_group_grade",
        ),
        ("ps_workshop_event_cull_and_group_grade.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "cắt lưới 2x2",
            "cat luoi 2x2",
            "chia lưới 2x2",
            "lưới 2x2",
            "luoi 2x2",
            "quad 2x2",
            "split quad",
            "split-quad",
            "quad_splitter_and_contact_sheet",
            "contact sheet",
            "bảng duyệt ảnh",
            "bang duyet anh",
            "unify-bg",
            "đồng bộ nền 4 mảnh",
            "ảnh lưới 2x2",
        ),
        ("quad_splitter_and_contact_sheet.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "chữ 3d vàng photoshop",
            "chu 3d vang photoshop",
            "3d gold text photoshop",
            "gold champagne text jsx",
            "silk satin ruby jsx",
            "ps_vietnamese_3d_gold_text_layer_jsx",
        ),
        ("ps_vietnamese_3d_gold_text_layer_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "dodge burn trắng răng",
            "dodge and burn photoshop",
            "trắng răng tự nhiên photoshop",
            "retouch nha khoa việt hàn",
            "ps_editorial_dodge_burn_and_smile_jsx",
        ),
        ("ps_editorial_dodge_burn_and_smile_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "mood lighting lut photoshop",
            "gobo window shadow photoshop",
            "3d lut color lookup photoshop",
            "ps_commercial_mood_lighting_lut_jsx",
        ),
        ("ps_commercial_mood_lighting_lut_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "in ấn standee bleed cmyk",
            "in an standee bleed cmyk",
            "wobbler nhà thuốc preflight",
            "print bleed 300dpi photoshop",
            "ps_4k_print_bleed_and_cmyk_preflight",
        ),
        ("ps_4k_print_bleed_and_cmyk_preflight.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "camera raw xmp batch",
            "acr batch preset photoshop",
            "smart filter camera raw xmp",
            "ps_camera_raw_batch_xmp_applicator_jsx",
        ),
        ("ps_camera_raw_batch_xmp_applicator_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "hdr nội thất bất động sản photoshop",
            "hdr noi that bat dong san photoshop",
            "window pull photoshop hdr",
            "ms nội thất hdr photoshop",
            "ps_hdr_property_interior_merge_jsx",
        ),
        ("ps_hdr_property_interior_merge_jsx.py", "--self-test"),
    ),
    (
        "ps",
        (
            "ảnh sàn shopee tiktokshop",
            "anh san shopee tiktokshop",
            "shopee listing psd",
            "infographic usp photoshop",
            "ps_shopee_tiktokshop_listing_psd_builder",
        ),
        ("ps_shopee_tiktokshop_listing_psd_builder.py", "--self-test"),
    ),
    (
        "ps",
        (
            "mockup smart object batch",
            "thay smart object hàng loạt",
            "placedLayerEditContents mockup",
            "ps_perspective_smart_object_mockup_injector",
        ),
        ("ps_perspective_smart_object_mockup_injector.py", "--self-test"),
    ),
    (
        "ps",
        (
            "uxp bridge recover modal",
            "photoshop_busy recover",
            "neural filter uxp batchplay",
            "select and mask rìa tóc uxp",
            "ps_uxp_live_workflow_and_recovery",
        ),
        ("ps_uxp_live_workflow_and_recovery.py", "--self-test"),
    ),
    (
        "ps",
        (
            "thumbnail a/b 3-hook photoshop",
            "ab variant thumbnail psd",
            "pain desire contrarian thumb",
            "ps_social_thumbnail_ab_variant_generator",
        ),
        ("ps_social_thumbnail_ab_variant_generator.py", "--self-test"),
    ),
    (
        "brand-kit-cutout-vault",
        (
            "tách nền chai thủy tinh defringe",
            "tach nen chai thuy tinh defringe",
            "glass specular cutout photoshop",
            "khử viền nền caro cutout",
            "ps_glass_gloss_and_edge_defringe_jsx",
        ),
        ("ps_glass_gloss_and_edge_defringe_jsx.py", "--self-test"),
    ),
    (
        "brand-kit-cutout-vault",
        (
            "bóng tiếp đất ambient occlusion cutout",
            "bong tiep dat ambient occlusion cutout",
            "natural floor contact shadow jsx",
            "ps_natural_floor_contact_shadow_jsx",
        ),
        ("ps_natural_floor_contact_shadow_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "chỉnh màu đèn hỗn hợp workshop",
            "chinh mau den hon hop workshop",
            "khử ám tím led workshop",
            "chỉnh ảnh workshop da tự nhiên",
            "ps_workshop_mixed_lighting_skin_fix_jsx",
        ),
        ("ps_workshop_mixed_lighting_skin_fix_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "retouch ảnh tập thể workshop",
            "retouch anh tap the workshop",
            "khử bóng trán flash diễn giả",
            "kéo sáng mặt hàng sau workshop",
            "ps_workshop_group_portrait_harmonizer_jsx",
        ),
        ("ps_workshop_group_portrait_harmonizer_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "bento album workshop collage",
            "ghep album bento workshop",
            "recap collage photoshop",
            "ps_workshop_bento_album_and_recap_collage_jsx",
        ),
        ("ps_workshop_bento_album_and_recap_collage_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "đồng bộ màu keyframe xmp workshop",
            "dong bo mau keyframe xmp workshop",
            "approved keyframe delta matcher",
            "ps_workshop_lightroom_xmp_sync_and_batch_runner",
        ),
        ("ps_workshop_lightroom_xmp_sync_and_batch_runner.py", "--self-test"),
    ),
    (
        "ps",
        (
            "dọn vật thừa ảnh workshop mcp",
            "don vat thua anh workshop mcp",
            "xóa chai nước biển exit workshop",
            "xuất 2048px web fullres workshop",
            "ps_event_distraction_cleanup_and_export_mcp",
        ),
        ("ps_event_distraction_cleanup_and_export_mcp.py", "--self-test"),
    ),
    (
        "ps",
        (
            "kiểm tra sẵn sàng chỉnh ảnh workshop",
            "kiem tra san sang chinh anh workshop",
            "workshop readiness preflight photoshop",
            "ps_live_test_workshop_readiness_preflight",
        ),
        ("ps_live_test_workshop_readiness_preflight.py", "--self-test"),
    ),
    (
        "ps",
        (
            "thẻ tên vip diễn giả",
            "thẻ tên vip diễn giả workshop",
            "the ten vip dien gia workshop",
            "quote card workshop",
            "quote card testimonial workshop",
            "chứng nhận workshop photoshop",
            "ps_workshop_vip_namecard_and_testimonial_jsx",
        ),
        ("ps_workshop_vip_namecard_and_testimonial_jsx.py", "--self-test"),
    ),
    (
        "brand-kit-cutout-vault",
        (
            "ghép ảnh workshop với sản phẩm thật",
            "ghep anh workshop voi san pham that",
            "recap workshop 9:16 16:9 sản phẩm",
            "ps_workshop_stage_product_composite_jsx",
        ),
        ("ps_workshop_stage_product_composite_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "cân bằng da nhiều khuôn mặt workshop",
            "can bang da nhieu khuon mat workshop",
            "ps_workshop_auto_face_skin_zone_calibrator_jsx",
        ),
        ("ps_workshop_auto_face_skin_zone_calibrator_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "exif lens profile distortion ca workshop",
            "bù méo góc rộng khử viền tím led",
            "ps_workshop_exif_lens_profile_correction_jsx",
        ),
        ("ps_workshop_exif_lens_profile_correction_jsx.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "kiểm toán đồng nhất màu album workshop",
            "kiem toan dong nhat mau album workshop",
            "ps_workshop_sequence_consistency_auditor",
        ),
        ("ps_workshop_sequence_consistency_auditor.py", "--self-test"),
    ),
    (
        "photoshop-pro-studio",
        (
            "trang duyệt ảnh before after workshop",
            "proofing split slider workshop",
            "ps_workshop_client_proofing_gallery_builder",
        ),
        ("ps_workshop_client_proofing_gallery_builder.py", "--self-test"),
    ),
    (
        "ps",
        (
            "mcp batch chunk checkpoint rollback photoshop",
            "ps_mcp_batch_session_orchestrator_and_rollback",
        ),
        ("ps_mcp_batch_session_orchestrator_and_rollback.py", "--self-test"),
    ),
    (
        "ps",
        (
            "banner recap story highlights standee workshop",
            "ps_workshop_live_banner_and_standee_jsx",
        ),
        ("ps_workshop_live_banner_and_standee_jsx.py", "--self-test"),
    ),
    (
        "brand-kit-cutout-vault",
        (
            "kiểm toán alpha sp cutout",
            "vá kênh alpha cutout bị mất",
            "cutout_alpha_repair_and_integrity_auditor",
        ),
        ("cutout_alpha_repair_and_integrity_auditor.py", "--self-test"),
    ),
    (
        "multi-platform-publish-matrix",
        (
            "caption album workshop zalo oa alt text",
            "workshop_event_album_caption_and_seo_packer",
        ),
        ("workshop_event_album_caption_and_seo_packer.py", "--self-test"),
    ),
    (
        "capcut-pro-editor",
        (
            "slideshow ảnh workshop theo nhịp bpm capcut",
            "capcut_workshop_photo_beat_slideshow_builder",
        ),
        ("capcut_workshop_photo_beat_slideshow_builder.py", "--self-test"),
    ),
    (
        "agency-client-deliverables",
        (
            "bàn giao ảnh workshop web fullres ct hằng",
            "workshop_client_handover_zip_and_link_pack",
        ),
        ("workshop_client_handover_zip_and_link_pack.py", "--self-test"),
    ),
    (
        "capcut-pro-editor",
        (
            "j cut l cut micro fade",
            "cầu nối j cut l cut",
            "capcut_jcut_lcut_and_micro_fade_timeline_surgeon",
        ),
        ("capcut_jcut_lcut_and_micro_fade_timeline_surgeon.py", "--self-test"),
    ),
    (
        "studio-multi-brand-voice-and-bgm-mastering-hub",
        (
            "đo non speech rms",
            "non speech rms 38 dbfs",
            "chống đè nhạc nền có sẵn",
            "multibrand_non_speech_bgm_detector_and_auto_duck_ffgraph",
        ),
        ("multibrand_non_speech_bgm_detector_and_auto_duck_ffgraph.py", "--self-test"),
    ),
)


ACTIVE_53_MODULES: frozenset[str] = frozenset({
    "agency-client-deliverables",
    "ai-account-and-canvas-orchestrator",
    "an-vuong-daily-autopilot",
    "audio-voice-and-sfx-master",
    "brand-verticals-clinic-salon-fnb",
    "canva-and-figma-design-bridge",
    "capcut-pro-editor",
    "cinema-camera-and-staging",
    "color-grading-and-lut-master",
    "commercial-tvc-and-space-video",
    "google-drive-two-way-sync",
    "htpm-k6-master-producer",
    "hyperframes",
    "openai-docx",
    "openai-pdf",
    "openai-pptx",
    "openai-template-creator",
    "openai-xlsx",
    "pharmaceutical-ad-compliance-vn",
    "phim-ai-flow-prompt",
    "photoshop-pro-studio",
    "premiere-aftereffects-master",
    "studio-master-end-to-end-autopilot",
    "talking-head-vlog-master",
    "video-qc-auditor",
    "video-style-and-reverse-dna",
    "viral-3hook-script-architect",
    "zalo-intel-and-whitelist-guard",
})

_FOLDED_SLUG_REMAP = {
    "media-use": "audio-voice-and-sfx-master",
    "ps": "photoshop-pro-studio",
    "talking-head-v3": "talking-head-vlog-master",
    "slideshow": "openai-pptx",
    "openai-excel-live": "openai-xlsx",
    # 25 mô-đun lẻ đã gộp vật lý về 28 Mô-đun Tổng (0% mất dữ liệu)
    "talking-head-ngoi-ban": "talking-head-vlog-master",
    "kobe-motion-talking-head": "talking-head-vlog-master",
    "podcast-doanh-nhan-bds": "talking-head-vlog-master",
    "outfit-voice-lipsync-cloner": "talking-head-vlog-master",
    "cinema-shot-sizes": "cinema-camera-and-staging",
    "cinema-9-shot-storytelling": "cinema-camera-and-staging",
    "cinema-advanced-visual-staging": "cinema-camera-and-staging",
    "cinema-suspense-subtext-audiovision": "cinema-camera-and-staging",
    "blender-3d-ai-cinema": "cinema-camera-and-staging",
    "lut-color-grading-harmonizer": "color-grading-and-lut-master",
    "histogram-curves-degray-clarity": "color-grading-and-lut-master",
    "premiere-pro-master-editor": "premiere-aftereffects-master",
    "after-effects-2027-jsx-studio": "premiere-aftereffects-master",
    "premiere-aftereffects-dynamic-link-hub": "premiere-aftereffects-master",
    "hyperframes-cli": "hyperframes",
    "hyperframes-registry": "hyperframes",
    "reverse-any-video": "video-style-and-reverse-dna",
    "style-sampling": "video-style-and-reverse-dna",
    "voice-studio-omnivoice-master": "audio-voice-and-sfx-master",
    "tactile-sfx-foley-architect": "audio-voice-and-sfx-master",
    "tlh-3000-media-vault-curator": "audio-voice-and-sfx-master",
    "tvc-qc-san-pham": "commercial-tvc-and-space-video",
    "tvc-khong-gian-dich-vu": "commercial-tvc-and-space-video",
    "real-estate-3d-drone-callout-studio": "commercial-tvc-and-space-video",
    "k4-chuyen-trong-nha-director": "phim-ai-flow-prompt",
    "short-drama-cliffhanger-series-planner": "phim-ai-flow-prompt",
    "ai-video-account-rotator": "ai-account-and-canvas-orchestrator",
    "infinite-canvas-parallel-studio": "ai-account-and-canvas-orchestrator",
    "viet-han-video-ban-hang": "brand-verticals-clinic-salon-fnb",
    "salon-fnb-bds-brand-factory": "brand-verticals-clinic-salon-fnb",
    "brand-kit-cutout-vault": "photoshop-pro-studio",
    "vietnamese-3d-gradient-typography": "photoshop-pro-studio",
    "canva-brand-autofill-bridge": "canva-and-figma-design-bridge",
    "figma": "canva-and-figma-design-bridge",
    "zalo-fb-readonly-intel": "zalo-intel-and-whitelist-guard",
    "zalo-strict-whitelist-guard": "zalo-intel-and-whitelist-guard",
}

REQUIRED_V7_SCRIPTS = (
    "htpm-k6-master-producer/scripts/htpm_sku_and_delivery_guard.py",
    "audio-voice-and-sfx-master/scripts/vo_24fps_grid_and_de_repeat.py",
    "canva-and-figma-design-bridge/scripts/figma_tokens_to_brandkit.py",
    "hyperframes/scripts/offline_pack_finder.py",
    "openai-xlsx/scripts/studio_kpi_financial_sheet.py",
    "openai-pdf/scripts/qc_certificate_pdf_exporter.py",
    "openai-docx/scripts/client_contract_and_script_docx.py",
    "openai-pptx/scripts/campaign_storyboard_pptx_builder.py",
    "hyperframes/scripts/hyperframes_render_preflight.py",
    "video-style-and-reverse-dna/scripts/episode_dna_cloner.py",
)

REQUIRED_V8_SCRIPTS = (
    "brand-verticals-clinic-salon-fnb/scripts/multi_industry_brand_composer.py",
    "ai-account-and-canvas-orchestrator/scripts/multi_account_quota_scheduler.py",
    "zalo-intel-and-whitelist-guard/scripts/readonly_knowledge_digest.py",
    "commercial-tvc-and-space-video/scripts/tvc_full_episode_generator.py",
    "talking-head-vlog-master/scripts/behind_shoulder_card_generator.py",
    "photoshop-pro-studio/scripts/quad_splitter_and_contact_sheet.py",
)

REQUIRED_V85_SCRIPTS = (
    "canva-and-figma-design-bridge/scripts/canva_csv_campaign_matrix.py",
    "capcut-pro-editor/scripts/capcut_to_hyperframes_bridge.py",
    "phim-ai-flow-prompt/scripts/k4_character_cast_bible_guard.py",
    "commercial-tvc-and-space-video/scripts/spatial_tvc_kol_lowerthird_builder.py",
)

REQUIRED_V52_SCRIPTS = (
    "find_skill.py",
    "SKILL_INDEX.json",
    "cinema-camera-and-staging/scripts/nine_shot_storyboard_builder.py",
    "cinema-camera-and-staging/scripts/visual_story_blocking_and_matchcut_engine_v50.py",
    "cinema-camera-and-staging/scripts/cinema_grammar_planner.py",
    "cinema-camera-and-staging/scripts/suspense_kuleshov_and_audiovision_director_v50.py",
    "color-grading-and-lut-master/scripts/auto_histogram_curves_degray.py",
    "talking-head-vlog-master/scripts/outfit_voice_lipsync_pipeline.py",
    "viral-3hook-script-architect/scripts/hook_syllable_rhythm_and_tone_melody_scorer.py",
    "studio-master-end-to-end-autopilot/scripts/talking_head_vlog_unified_orchestrator.py",
)

HARMONIZED_TH_VLOG_SLUGS: frozenset[str] = frozenset({
    "talking-head-vlog-master",
    "cinema-camera-and-staging",
    "viral-3hook-script-architect",
    "photoshop-pro-studio",
    "color-grading-and-lut-master",
    "audio-voice-and-sfx-master",
    "premiere-aftereffects-master",
    "capcut-pro-editor",
    "hyperframes",
    "video-style-and-reverse-dna",
})

EXPECTED_PILLARS = 4
EXPECTED_MIN_SKILLS = 28
EXPECTED_MIN_SELF_TEST_SCRIPTS = 28

# Điểm khởi chạy chính cho đủ 28 Mô-đun Tổng hợp nhất
_CORE_53_EXTRA_ENTRIES = {
    "agency-client-deliverables": ("build_agency_pack.py", "--self-test"),
    "ai-account-and-canvas-orchestrator": ("multi_account_quota_scheduler.py", "--self-test"),
    "an-vuong-daily-autopilot": ("avpm_autopilot_guard.py", "--self-test"),
    "audio-voice-and-sfx-master": ("vo_24fps_grid_and_de_repeat.py", "--self-test"),
    "brand-verticals-clinic-salon-fnb": ("multi_industry_brand_composer.py", "--self-test"),
    "canva-and-figma-design-bridge": ("canva_csv_campaign_matrix.py", "--self-test"),
    "capcut-pro-editor": ("capcut_draft_doctor_and_safezone.py", "--self-test"),
    "cinema-camera-and-staging": ("cinema_grammar_planner.py", "--self-test"),
    "color-grading-and-lut-master": ("auto_histogram_curves_degray.py", "--self-test"),
    "commercial-tvc-and-space-video": ("tvc_full_episode_generator.py", "--self-test"),
    "google-drive-two-way-sync": ("drive_home_updater.py", "--self-test"),
    "htpm-k6-master-producer": ("htpm_sku_and_delivery_guard.py", "--self-test"),
    "hyperframes": ("hyperframes_stage_auditor.py", "--self-test"),
    "openai-docx": ("client_contract_and_script_docx.py", "--self-test"),
    "openai-pdf": ("qc_certificate_pdf_exporter.py", "--self-test"),
    "openai-pptx": ("campaign_storyboard_pptx_builder.py", "--self-test"),
    "openai-template-creator": ("brand_template_kit_packager.py", "--self-test"),
    "openai-xlsx": ("studio_kpi_financial_sheet.py", "--self-test"),
    "pharmaceutical-ad-compliance-vn": ("clinic_medical_service_ad_linter_vn.py", "--self-test"),
    "phim-ai-flow-prompt": ("flow_storyboard_compiler.py", "--help"),
    "photoshop-pro-studio": ("ps2026_commercial_batch_studio.py", "--self-test"),
    "premiere-aftereffects-master": ("premiere_xml_and_qc_bridge.py", "--self-test"),
    "studio-master-end-to-end-autopilot": ("daily_batch_queue_and_gpu_slot_scheduler.py", "--self-test"),
    "talking-head-vlog-master": ("ngoi_ban_v6_validator_and_planner.py", "--episode", "1"),
    "video-qc-auditor": ("forensic_qc_analyzer.py", "--self-test"),
    "video-style-and-reverse-dna": ("episode_dna_cloner.py", "--self-test"),
    "viral-3hook-script-architect": ("competitor_ad_hook_deconstructor.py", "--self-test"),
    "zalo-intel-and-whitelist-guard": ("readonly_knowledge_digest.py", "--self-test"),
}

for _slug, _entry in _CORE_53_EXTRA_ENTRIES.items():
    PYTHON_ENTRY_POINTS[_slug] = _entry
PYTHON_ENTRY_POINTS = {
    _slug: _entry
    for _slug, _entry in PYTHON_ENTRY_POINTS.items()
    if _slug in ACTIVE_53_MODULES
}

# Ánh xạ Route cũ về đúng 53 mô-đun hiện hành, loại bỏ slug đã gộp
_CLEANED_ROUTES: list[Route] = []
for _r in ROUTES:
    _remapped = []
    for _s in _r.skills:
        _target = _FOLDED_SLUG_REMAP.get(_s, _s)
        if _target in ACTIVE_53_MODULES and _target not in _remapped:
            _remapped.append(_target)
    # Chỉ giữ Route nếu mô-đun chính (đầu tiên) hoặc các mô-đun đích vẫn còn trong 53 mô-đun
    _primary_mapped = _FOLDED_SLUG_REMAP.get(_r.skills[0], _r.skills[0])
    if _remapped and (_r.skills[0] in ACTIVE_53_MODULES or _primary_mapped in ACTIVE_53_MODULES):
        # Tránh các route của Remotion/Slideshow/DAO-LY bị trỏ nhầm primary
        if _r.skills[0] in ACTIVE_53_MODULES or _r.skills[0] in _FOLDED_SLUG_REMAP:
            _CLEANED_ROUTES.append(Route(_r.priority, tuple(_remapped), _r.keywords))

_EXTRA_53_ROUTES = (
    Route(
        162,
        ("cinema-camera-and-staging", "phim-ai-flow-prompt", "talking-head-vlog-master"),
        (
            "9 shot", "nine shot", "3x3 storyboard", "nine_shot_storyboard_builder",
            "visual staging", "match cut", "matchcut", "blocking spielberg", "visual_story_blocking_and_matchcut_engine_v50",
            "cinema shot sizes", "cỡ cảnh điện ảnh", "co canh dien anh", "cinema_grammar_planner",
            "kuleshov", "audiovision", "hitchcock suspense", "suspense_kuleshov_and_audiovision_director_v50",
            "blender 3d", "sân khấu 3d", "san khau 3d", "blender_scene_helper", "cinema-camera-and-staging",
        ),
    ),
    Route(
        162,
        ("color-grading-and-lut-master", "photoshop-pro-studio", "premiere-aftereffects-master"),
        ("histogram", "degray", "auto_histogram_curves_degray", "khử xám ảnh", "khu xam anh", "color-grading-and-lut-master"),
    ),
    Route(
        162,
        ("talking-head-vlog-master", "cinema-camera-and-staging", "premiere-aftereffects-master"),
        (
            "outfit voice lipsync", "outfit_voice_lipsync_pipeline", "nhân bản trang phục giọng",
            "vlog", "làm vlog", "lam vlog", "vlog chia sẻ", "vlog chia se",
            "trung hòa talking head", "trung hoa talking head", "talking-head-vlog-master",
        ),
    ),
)
_EXISTING_ROUTED = {s for r in (*_CLEANED_ROUTES, *_EXTRA_53_ROUTES) for s in r.skills}
_AUTO_MISSING_ROUTES = tuple(
    Route(140, (_slug, "studio-master-end-to-end-autopilot", "video-qc-auditor"), (_slug, _slug.replace("-", " ")))
    for _slug in sorted(ACTIVE_53_MODULES)
    if _slug not in _EXISTING_ROUTED
)
ROUTES = (*_CLEANED_ROUTES, *_EXTRA_53_ROUTES, *_AUTO_MISSING_ROUTES)

_EXTRA_CONSOLIDATED_CONTEXT_ENTRIES: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...] = (
    (
        "canva-and-figma-design-bridge",
        ("figma", "figma design tokens", "design tokens", "figma_tokens_to_brandkit", "brandkit css"),
        ("figma_tokens_to_brandkit.py", "--self-test"),
    ),
    (
        "hyperframes",
        ("448 hiệu ứng", "448 hieu ung", "offline pack", "offline_pack_finder", "hyperframes-registry"),
        ("offline_pack_finder.py", "--self-test"),
    ),
    (
        "hyperframes",
        ("render preflight", "kiểm tra font", "kiem tra font", "hyperframes_render_preflight", "hyperframes-cli"),
        ("hyperframes_render_preflight.py", "--self-test"),
    ),
    (
        "cinema-camera-and-staging",
        ("9 shot", "nine shot", "3x3 storyboard", "nine_shot_storyboard_builder"),
        ("nine_shot_storyboard_builder.py", "--self-test"),
    ),
    (
        "cinema-camera-and-staging",
        ("visual staging", "matchcut", "match cut", "blocking spielberg", "visual_story_blocking_and_matchcut_engine_v50"),
        ("visual_story_blocking_and_matchcut_engine_v50.py", "--self-test"),
    ),
    (
        "cinema-camera-and-staging",
        ("kuleshov", "audiovision", "hitchcock suspense", "suspense_kuleshov_and_audiovision_director_v50"),
        ("suspense_kuleshov_and_audiovision_director_v50.py", "--self-test"),
    ),
    (
        "cinema-camera-and-staging",
        ("blender", "blender 5.3", "sân khấu 3d", "san khau 3d", "khóa góc máy", "blender_scene_helper"),
        ("blender_scene_helper.py", "--self-test"),
    ),
)

_SUITE_TOOLS_RE = re.compile(r"SUITE_TOOL_NAMES\s*:\s*tuple\[str,\s*\.\.\.\]\s*=\s*\((.*?)\)", re.S)
_SUITE_TOOLS_CACHE: dict[Path, frozenset[str]] = {}


def _read_suite_tools(suite_path: Path) -> frozenset[str]:
    resolved = suite_path.resolve()
    cached = _SUITE_TOOLS_CACHE.get(resolved)
    if cached is not None:
        return cached
    if not suite_path.is_file():
        _SUITE_TOOLS_CACHE[resolved] = frozenset()
        return frozenset()
    try:
        head = suite_path.read_text(encoding="utf-8", errors="ignore")[:32000]
    except OSError:
        return frozenset()
    m = _SUITE_TOOLS_RE.search(head)
    names = frozenset(re.findall(r"['\"]([^'\"]+)['\"]", m.group(1))) if m else frozenset()
    _SUITE_TOOLS_CACHE[resolved] = names
    return names


def _resolve_entry_in_skill(skill_dir: Path, entry: tuple[str, ...]) -> tuple[Path, tuple[str, ...]] | None:
    direct = skill_dir / "scripts" / entry[0]
    if direct.is_file():
        return direct, entry[1:]
    suite_path = skill_dir / "scripts" / f"{skill_dir.name.replace('-', '_')}_suite.py"
    stem = Path(entry[0]).stem
    if suite_path.is_file() and stem in _read_suite_tools(suite_path):
        return suite_path, (stem, *entry[1:])
    return None


def _required_script_exists(root: Path, rel: str) -> bool:
    if (root / rel).is_file():
        return True
    parts = Path(rel).parts
    if len(parts) == 3 and parts[1] == "scripts" and parts[2].endswith(".py"):
        mod_slug = parts[0]
        suite_path = root / mod_slug / "scripts" / f"{mod_slug.replace('-', '_')}_suite.py"
        if Path(parts[2]).stem in _read_suite_tools(suite_path):
            return True
    return False


_SKILLS_ROOT_FOR_FILTER = Path(__file__).resolve().parent.parent / "skills_modules"
CONTEXT_ENTRY_POINTS = tuple(
    (_mapped_slug, item[1], item[2])
    for item in (*_EXTRA_CONSOLIDATED_CONTEXT_ENTRIES, *CONTEXT_ENTRY_POINTS)
    for _mapped_slug in (_FOLDED_SLUG_REMAP.get(item[0], item[0]),)
    if _mapped_slug in ACTIVE_53_MODULES
    and _resolve_entry_in_skill(_SKILLS_ROOT_FOR_FILTER / _mapped_slug, item[2]) is not None
)


def find_skills_root() -> Path:
    here = Path(__file__).resolve().parent
    for directory in (here, *here.parents):
        if directory.name == SKILL_STORE.name and directory.parent.name == SKILL_STORE.parent.name:
            return directory
        candidate = directory / SKILL_STORE
        if candidate.is_dir():
            return candidate
    pkg_mod = Path(__file__).resolve().parent.parent / '01_Skills_Va_Dac_Vu' / '03_Kho_Mo_Dun'
    if pkg_mod.is_dir():
        return pkg_mod
    raise FileNotFoundError(f"Không tìm thấy {SKILL_STORE.as_posix()} từ {here}")


def _parse_frontmatter_fallback(block: str) -> dict[str, str]:
    result: dict[str, str] = {}
    current_key: str | None = None
    buffer: list[str] = []
    for raw in block.splitlines():
        match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if match and not raw.startswith((" ", "\t")):
            if current_key is not None:
                result[current_key] = " ".join(buffer).strip()
            current_key = match.group(1)
            val = match.group(2).strip()
            if val in {">-", "|", ">", "|-"}:
                buffer = []
            else:
                buffer = [val.strip("'\"")]
        elif current_key is not None:
            buffer.append(raw.strip())
    if current_key is not None:
        result[current_key] = " ".join(buffer).strip()
    return result


def read_frontmatter(guide: Path, yaml_mod=None) -> tuple[str, str]:
    lines = guide.read_text(encoding="utf-8-sig").splitlines()
    if lines and lines[0].strip() == "---":
        for index, line in enumerate(lines[1:], start=1):
            if line.rstrip() in {"---", "..."}:
                block = "\n".join(lines[1:index])
                if yaml_mod is not None:
                    try:
                        data = yaml_mod.safe_load(block)
                    except yaml_mod.YAMLError as exc:
                        raise ValueError(f"YAML lỗi trong {guide}: {exc}") from exc
                else:
                    data = _parse_frontmatter_fallback(block)
                if isinstance(data, dict) and all(
                    isinstance(data.get(key), str) and data[key].strip()
                    for key in ("name", "description")
                ):
                    return data["name"].strip(), " ".join(data["description"].split())
                break
    raise ValueError(f"Frontmatter cần có name và description trong {guide}")


def list_tools(skill_dir: Path, subdir: str) -> tuple[str, ...]:
    target = skill_dir / subdir
    if not target.is_dir():
        return ()
    tools = []
    for path in target.rglob("*"):
        relative = path.relative_to(skill_dir)
        if path.is_file() and not any(
            part.startswith(".") or part in IGNORED_DIR_PARTS for part in relative.parts
        ):
            tools.append(relative.as_posix())
    return tuple(sorted(tools, key=str.casefold))


def discover_skills(root: Path) -> dict[str, Skill]:
    try:
        import yaml as yaml_mod
    except ImportError:
        yaml_mod = None

    skills: dict[str, Skill] = {}
    for guide in sorted(root.glob("*/SKILL.md")):
        name, description = read_frontmatter(guide, yaml_mod)
        skill = Skill(
            guide=guide,
            name=name,
            description=description,
            scripts=list_tools(guide.parent, "scripts"),
            templates=list_tools(guide.parent, "templates"),
        )
        skills[skill.slug] = skill
    if not skills:
        raise ValueError(f"Kho không có tệp SKILL.md: {root}")
    return skills


def normalize(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold()).replace("đ", "d")
    accent_free = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(re.findall(r"[^\W_]+", accent_free))


# Lớp ý định: cụm từ người dùng hay nói thật (đã bỏ dấu khi so), kể cả khi không nhắc tên công cụ.
# Điểm 160-190: ý định hành động (kiểm duyệt, rà luật, gửi Zalo) cao hơn tên nhãn hàng (route HTPM 138)
# để "ký QC pass video HTPM" về kiểm duyệt, còn nhãn hàng đứng thứ hai. Đo bằng
# STUDIO_CHUAN/08_HE_THONG_VA_QC/danh_gia_skill_261224/do_dinh_tuyen.py (bộ học + bộ giữ riêng).
INTENT_HINTS: tuple[tuple[str, int, tuple[str, ...]], ...] = (
    ("video-qc-auditor", 186, (
        "kiem duyet", "qc pass", "ky qc", "ky duyet", "nhay den", "nhay trang", "lech tieng", "lech tieng hinh",
        "cut dau", "mat dau", "soi loi", "truoc khi gui khach", "truoc khi giao", "true peak", "loudness",
        "folder ngang", "dung ten", "sai ten", "vien den", "check video", "kiem tra video", "kiem video",
        "tran safe zone", "chung nhan qc",
    )),
    ("pharmaceutical-ad-compliance-vn", 188, (
        "soat chu", "co sao khong", "duoc dung", "khoa tai khoan", "bi khoa", "duyet noi dung", "het dau", "giam can nhanh",
        "luat quang cao", "vi pham", "dung luat", "kiem luat", "tpbvsk", "tpbs", "chua khoi", "than duoc",
        "khong phai la thuoc", "ra soat cau chu", "tu cam", "cam dung", "bi gay", "duyet noi dung y te",
        "ra soat quang cao", "claim", "ngoai le luat",
    )),
    ("zalo-intel-and-whitelist-guard", 182, (
        "chi doc", "doc nhom", "doc zalo", "nhom zalo", "whitelist", "gui zalo", "gui vao nhom", "quet nhom",
        "nhan zalo", "nhom facebook", "nhom fb", "ctkm moi",
    )),
    ("an-vuong-daily-autopilot", 190, ("avpm daily", "an vuong hang ngay", "an vuong hom nay")),
    ("an-vuong-daily-autopilot", 178, ("an vuong", "avpm", "droppii")),
    ("htpm-k6-master-producer", 176, ("hologram", "k6", "blazer", "scrub")),
    # Tên nhãn hàng thấp hơn loại video: "Ngồi bàn HTPM" về dựng ngồi bàn, HTPM đứng thứ hai.
    ("htpm-k6-master-producer", 172, ("hang thu", "htpm")),
    ("phim-ai-flow-prompt", 177, (
        "me chong", "nang dau", "k4", "drama", "cast bible", "doi mat", "giu mat", "flow prompt", "prompt flow",
        "ghep clip", "khong tua nhanh", "tap phim", "phim ngan", "phim gia dinh", "cong tien ky", "ai phan bien",
        "phong viet", "lam phim", "phim ai", "nhieu tap",
        "loi thoai cam xuc", "thoai cam xuc", "thoai doi that", "thoai an y", "subtext", "sua loi thoai",
        "thoai bi cung", "thoai ai", "chi dao dien xuat", "dien xuat cam xuc", "dao dien phim",
        "museviral", "phim drama", "quad blocking", "lat keo hoi nguoc", "8 mo tip lat keo",
        "drama cinema master", "dirty ots", "bang chung hinh anh thu hai",
    )),
    ("talking-head-vlog-master", 180, ("ngoi ban", "talking head", "vlog", "vlog f20", "chi oanh f20", "ban hong f20", "100 source f20", "kobe", "circle pip", "podcast")),
    ("talking-head-vlog-master", 175, (
        "khop mieng", "duoc si giai thich", "bac si giai thich", "noi truoc camera",
        "ngoi ban", "talking head", "nguoi noi", "circle pip", "kobe", "podcast", "doi trang phuc",
        "khop khau hinh", "khau hinh", "lipsync", "lip sync", "sau vai", "tach nguoi", "karaoke", "vlog",
        "tu van duoc si", "duoc si tu van", "cat silence",
    )),
    ("audio-voice-and-sfx-master", 176, (
        "am luong", "giong noi", "cach doc", "doc thanh", "robot", "bi re", "giong re", "tach nhac", "tach giong", "can am",
        "giong doc", "giong ai", "giong nu", "giong nam", "voice studio", "omnivoice", "phien am", "doc sai",
        "doc lai", "nhac nen", "sfx", "lufs", "clone giong", "nhan ban giong", "hoi tho", "doc cham", "doc nhanh",
        "mixkit", "bgm", "cat lap", "lap tu", "am thanh", "thu am", "foley", "tieng on",
        "emotional voice director", "nhip tho nguoi that", "dieu khac giong", "phien am tu muon",
        "chong doc ai", "sfx lien tuc", "sfx lo", "sfx toc toc",
    )),
    ("video-style-and-reverse-dna", 180, (
        "y chang", "bat chuoc", "nhip dung", "dung ra sao", "kieu clip nay", "phan tich clip", "phan tich video",
        "video mau", "lam the nao", "lam kieu gi", "boc dna", "boc nhip", "nhip cat", "bang mau", "hoc phong cach",
        "phong cach dung", "so cat", "do dai shot", "clip tham khao", "video tham khao", "nhan ban dna", "dna",
        "reverse", "giong video nay",
    )),
    ("viral-3hook-script-architect", 183, (
        "y tuong", "cau mo dau", "mo dau", "giat tit", "viet kich ban",
        "3 hook", "hook", "kich ban quang cao", "ma tran kich ban", "kich ban viral", "viral",
        "phan hoi thi truong", "10 kich ban", "kich ban a b c", "a b c", "y tuong noi dung", "kich ban reels",
        "kich ban tiktok",
    )),
    # "kịch bản" trơn là bối cảnh (thu âm cho kịch bản, hợp đồng kịch bản), nên thấp.
    ("viral-3hook-script-architect", 165, ("kich ban",)),
    ("photoshop-pro-studio", 176, (
        "xoa phong", "nen trang", "png", "tach lo", "tach chai", "chan dung", "chu noi", "chu vang",
        "photoshop", "retouch", "tach nen", "chu 3d", "bong do", "bong tiep dat", "luoi 2x2", "cat anh", "thumbnail",
        "mizuki", "lam min da", "xoa vat", "chai thuy tinh", "anh san pham", "ghep anh",
    )),
    ("photoshop-pro-studio", 160, ("poster", "banner", "anh bia")),
    ("color-grading-and-lut-master", 178, (
        "thieu sang", "nhot nhat", "ruc ro", "tong mau", "lech mau", "mau phim", "bi duc", "anh duc",
        "khu xam", "bi xam", "lut", "cube", "khop mau", "chinh mau", "mau da", "color grading", "grade mau",
        "can mau", "anh toi", "bi vang", "bi am",
    )),
    ("cinema-camera-and-staging", 176, (
        "quay can", "can hay toan", "dat may", "may de dau", "lia may", "flycam",
        "goc may", "co canh", "storyboard", "9 shot", "blender", "dan canh", "phan canh", "goc quay",
        "chuyen dong may", "blocking", "goc may cam xuc", "goc quay cam xuc", "tieu cu cam xuc",
        "dao dien goc may", "camera cam xuc", "goc quay phang", "khoa mieng g21", "chong nhep sai nguoi",
    )),
    ("cinema-camera-and-staging", 163, ("dao dien",)),
    ("brand-verticals-clinic-salon-fnb", 176, ("bento", "before after", "neo gia", "the bac si", "recap hoi thao", "feel chicken", "feelchicken", "doc dai hoc nha trang", "ga ngu vi", "mi cay muc khong lo")),
    # Tên nhãn/ngành là bối cảnh, thấp hơn việc cần làm (rà luật, lồng tiếng, bàn giao) như HTPM ở trên.
    ("brand-verticals-clinic-salon-fnb", 170, (
        "nail", "mau mong", "lam mong", "da lieu", "khach san",
        "viet han", "thien trang", "phong kham", "feel chicken", "bat dong san", "can ho", "salon", "spa",
        "fnb", "nha hang", "quan an", "nha khoa", "tham my vien",
    )),
    ("canva-and-figma-design-bridge", 184, ("canva", "figma", "bulk create", "csv")),
    ("capcut-pro-editor", 186, ("capcut", "draft content", "ban nhap capcut")),
    ("hyperframes", 186, (
        "hyperframe", "code html", "motion graphic bang code", "hyperframes", "gsap", "448 hieu ung", "kho hieu ung", "whip pan", "html thanh video")),
    # Phần mềm dựng là "cách làm", loại video là "làm gì": vlog dựng trên Premiere vẫn về talking-head.
    ("premiere-aftereffects-master", 178, (
        "premiere", "multicam", "multi cam", "xml", "edl", "lumetri", "mogrt", "wav master",
        "ki xao", "ky xao", "hieu ung ki xao", "hieu ung ky xao", "tool edit", "webgpu vfx",
        "light sweep", "chromatic", "light leak", "god rays", "camera shake", "sobel neon",
        "cat dung cam xuc", "edit cam xuc", "dung cam xuc", "film assembler", "j cut", "l cut",
        "jl cut", "motion blur", "mblur", "halation", "kodak 500t", "tia set hdr",
        "stroke up", "dip charcoal", "add transition",
    )),
    ("premiere-aftereffects-master", 168, ("after effects", "jsx", "ae", "vfx")),
    ("commercial-tvc-and-space-video", 178, ("tvc qc san pham", "tvc san pham", "be da", "phan chieu", "end card")),
    # Bối cảnh (TVC, 24fps, showroom) thấp hơn việc cụ thể: "chọn nhạc cho TVC" về âm thanh, "storyboard TVC" về máy quay.
    ("commercial-tvc-and-space-video", 165, ("tvc", "24fps", "showroom", "saas", "quang cao san pham")),
    ("agency-client-deliverables", 176, (
        "ket qua thang", "tong hop ket qua",
        "ho so ban giao", "media plan", "bao cao thang", "bao cao khach", "bao gia", "ban giao khach",
        "goi ban giao", "proposal",
    )),
    # Định dạng tệp người dùng gọi tên là tín hiệu mạnh nhất: "biên bản PDF từ qc_pass" về PDF,
    # "hợp đồng kịch bản docx" về Word. Không dùng "sheet" trơn (dính "contact sheet" của Photoshop).
    ("openai-xlsx", 192, ("excel", "xlsx", "google sheets")),
    ("openai-xlsx", 182, ("bang theo doi", "bang chi phi", "tinh luong", "bang tinh", "cong thuc")),
    ("openai-docx", 192, ("word", "docx", "google docs")),
    ("openai-docx", 182, ("hop dong", "track changes", "redline")),
    ("openai-pdf", 192, ("pdf", "acroform")),
    ("openai-pptx", 192, ("powerpoint", "pptx", "google slides")),
    ("openai-pptx", 182, ("trinh chieu", "bai thuyet trinh", "slide", "thuyet trinh")),
    ("openai-template-creator", 190, (
        "khuon dung lai", "dung lai nhieu lan", "template", "mau tai su dung", "tai su dung")),
    ("google-drive-two-way-sync", 184, (
        "google drive", "drive", "dong bo skill", "may o nha", "may cong ty", "may 3", "keo ve", "day len", "sync",
    )),
    ("google-drive-two-way-sync", 160, ("dong bo",)),
    ("ai-account-and-canvas-orchestrator", 180, (
        "doi tai khoan", "tai khoan gemini", "tai khoan chatgpt", "tai khoan ai", "het luot", "het han muc", "quota", "infinite canvas", "tao anh ai", "anh ai", "chatgpt plus", "gemini ultra",
        "batch tao anh", "flow omni", "gemini web", "xoay vong tai khoan",
    )),
    ("studio-master-end-to-end-autopilot", 174, (
        "chay du khau", "khong can hoi", "tu chon giup", "tron tu",
        "a den z", "tu a", "tu chay het", "tu lam het", "lam het giup", "lam tron goi", "autopilot", "tu dong het",
        "tron bo", "end to end",
    )),
)

_DESC_STOP = frozenset(
    "va cua cho voi cac mot nhung la co khi tu theo bang trong de duoc khong ra vao the gom file tep "
    "full studio video lam dung skill nay khac sang tren".split()
)


def _description_fallback(skills: dict[str, Skill], normalized: str) -> dict[str, int]:
    """Khi không cụm nào khớp: chấm điểm theo từ chung với description (IDF), tối đa 90 điểm."""
    import math

    words = [w for w in normalized.split() if len(w) > 1 and w not in _DESC_STOP]
    if not words:
        return {}
    grams = set(words) | {f"{a} {b}" for a, b in zip(words, words[1:])}
    docs = {slug: f" {normalize(s.description)} " for slug, s in skills.items()}
    n = len(docs)
    scores: dict[str, float] = {}
    for g in grams:
        hit = [slug for slug, d in docs.items() if f" {g} " in d]
        if not hit or len(hit) > n * 0.5:
            continue
        idf = math.log(n / len(hit)) * (1.6 if " " in g else 1.0)
        for slug in hit:
            scores[slug] = scores.get(slug, 0.0) + idf
    if not scores:
        return {}
    best = max(scores.values())
    return {slug: int(40 + 50 * v / best) for slug, v in scores.items() if v >= best * 0.35}


_EX_STOP = frozenset(
    "cho toi minh em anh chi giup nhe nha di voi va cua la co khong ko the nay do roi luon "
    "mot cac nhung duoc dc de thi ma o tu trong ra vao".split()
)
_EXAMPLE_INDEX: tuple[list[tuple[str, frozenset[str]]], dict[str, float]] | None = None


def _ex_features(text: str) -> frozenset[str]:
    words = [w for w in normalize(text).split() if w not in _EX_STOP]
    return frozenset(words) | frozenset(f"{a} {b}" for a, b in zip(words, words[1:]))


def _load_example_index() -> tuple[list[tuple[str, frozenset[str]]], dict[str, float]]:
    """Đọc routing_examples.json (câu ví dụ theo lời người dùng) một lần, tính IDF cho từng đặc trưng."""
    global _EXAMPLE_INDEX
    if _EXAMPLE_INDEX is None:
        import json
        import math

        docs: list[tuple[str, frozenset[str]]] = []
        path = Path(__file__).with_name("routing_examples.json")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        for slug, examples in data.items():
            if slug.startswith("_") or not isinstance(examples, list):
                continue
            docs.extend((slug, _ex_features(e)) for e in examples if isinstance(e, str))
        df: dict[str, int] = {}
        for _, feats in docs:
            for f in feats:
                df[f] = df.get(f, 0) + 1
        n = max(len(docs), 1)
        idf = {f: math.log(1 + n / c) * (1.5 if " " in f else 1.0) for f, c in df.items()}
        _EXAMPLE_INDEX = (docs, idf)
    return _EXAMPLE_INDEX


def _example_scores(skills: dict[str, Skill], normalized: str) -> dict[str, int]:
    """Lớp 'câu ví dụ gần nhất': cosine trọng số IDF giữa yêu cầu và từng câu ví dụ; điểm 110-185."""
    import math

    docs, idf = _load_example_index()
    q = _ex_features(normalized)
    qw = math.sqrt(sum(idf.get(f, 0.0) ** 2 for f in q)) or 1.0
    sims: dict[str, list[float]] = {}
    for slug, feats in docs:
        if slug not in skills:
            continue
        shared = q & feats
        if not shared:
            continue
        dw = math.sqrt(sum(idf[f] ** 2 for f in feats)) or 1.0
        sims.setdefault(slug, []).append(sum(idf.get(f, 0.0) ** 2 for f in shared) / (qw * dw))
    out: dict[str, int] = {}
    for slug, vals in sims.items():
        top = sorted(vals, reverse=True)[:2] + [0.0]
        score = min(1.0, top[0] + 0.35 * top[1])  # hai câu ví dụ cùng chỉ về một mô-đun thì chắc hơn một câu
        if score >= 0.2:
            out[slug] = int(110 + 75 * score)
    return out


def recommend(skills: dict[str, Skill], request: str) -> list[tuple[Skill, tuple[str, ...]]]:
    normalized = normalize(request)
    search_text = f" {normalized} "
    # QC trong tên TVC QC sản phẩm là viết tắt của quảng cáo.
    qc_text = search_text.replace(" tvc qc san pham ", " tvc san pham ")
    matches: dict[str, dict[str, int]] = {}

    for route in ROUTES:
        keyword = max(
            (
                term
                for term in route.keywords
                if f" {normalize(term)} " in (qc_text if term == "qc" else search_text)
            ),
            key=len,
            default=None,
        )
        if keyword is None:
            continue
        for slug, points in zip(route.skills, (route.priority, 62, 48)):
            if slug in skills:
                evidence = matches.setdefault(slug, {})
                evidence[keyword] = max(points, evidence.get(keyword, 0))

    for slug, points, terms in INTENT_HINTS:
        if slug not in skills:
            continue
        hit = max((t for t in terms if f" {t} " in search_text), key=len, default=None)
        if hit is not None:
            evidence = matches.setdefault(slug, {})
            evidence[hit] = max(points, evidence.get(hit, 0))

    for slug, points in _example_scores(skills, normalized).items():
        evidence = matches.setdefault(slug, {})
        evidence["câu ví dụ"] = max(points, evidence.get("câu ví dụ", 0))

    if not matches:
        for slug, points in _description_fallback(skills, normalized).items():
            matches.setdefault(slug, {})["mô tả"] = points

    for skill in skills.values():
        names = {normalize(skill.slug), normalize(skill.name)}
        explicit_id = re.search(rf"(?<![\w-]){re.escape(skill.slug)}(?![\w-])", request, re.IGNORECASE)
        if normalized in names or ("-" in skill.slug and explicit_id):
            matches.setdefault(skill.slug, {})[skill.slug] = 200

    def rank(slug: str) -> tuple[int, int, str]:
        scores = matches[slug].values()
        return -max(scores), -sum(scores), slug

    return [
        (skills[slug], tuple(sorted(matches[slug], key=matches[slug].get, reverse=True)))
        for slug in sorted(matches, key=rank)[:3]
    ]


def powershell_literal(value: str | Path) -> str:
    return "'" + re.sub(r"['\u2018\u2019]", lambda match: match[0] * 2, str(value)) + "'"


def _format_python_command(skill: Skill, entry: tuple[str, ...]) -> tuple[str, str]:
    resolved = _resolve_entry_in_skill(skill.guide.parent, entry)
    if resolved is not None:
        script, eff_args = resolved
    else:
        script, eff_args = skill.guide.parent / "scripts" / entry[0], entry[1:]
    args = " ".join(arg if arg.startswith("--") else powershell_literal(arg) for arg in eff_args)
    label = {"--self-test": "Tự kiểm tra", "--help": "Xem cách dùng CLI"}.get(entry[1], "Chạy mẫu")
    return label, f"& {powershell_literal(sys.executable)} -X utf8 {powershell_literal(script)} {args}"


def command_for(skill: Skill, evidence: tuple[str, ...]) -> tuple[str, str]:
    jsx = "scripts/ae2027_luxury_tvc_builder.jsx"
    if (
        skill.slug in {"tvc-qc-san-pham", "commercial-tvc-and-space-video"}
        and jsx in skill.scripts
        and any(keyword in AFTER_EFFECTS_KEYWORDS for keyword in evidence)
        and AFTER_EFFECTS.is_file()
    ):
        return (
            "Dựng composition trong project After Effects đang mở",
            f"& {powershell_literal(AFTER_EFFECTS)} -r {powershell_literal(skill.guide.parent / jsx)}",
        )

    evidence_norm = {normalize(item) for item in evidence}
    for ctx_slug, ctx_terms, ctx_entry in CONTEXT_ENTRY_POINTS:
        if (
            ctx_slug == skill.slug
            and _resolve_entry_in_skill(skill.guide.parent, ctx_entry) is not None
            and any(normalize(term) in evidence_norm for term in ctx_terms)
        ):
            return _format_python_command(skill, ctx_entry)

    entry = PYTHON_ENTRY_POINTS.get(skill.slug)
    if entry and _resolve_entry_in_skill(skill.guide.parent, entry) is not None:
        return _format_python_command(skill, entry)

    mjs = "scripts/create-template-skill.mjs"
    if skill.slug == "openai-template-creator" and mjs in skill.scripts:
        return (
            "Mở hướng dẫn tạo template skill (Node .mjs)",
            f"Get-Content -LiteralPath {powershell_literal(skill.guide)} -Encoding UTF8",
        )

    return "Mở hướng dẫn quy trình", f"Get-Content -LiteralPath {powershell_literal(skill.guide)} -Encoding UTF8"


def print_inventory(root: Path, skills: dict[str, Skill]) -> None:
    print(f"Kho Full Studio · 4 Skill Trụ Cột + {len(skills)} Mô-đun Tổng hợp nhất · {root}")
    for skill in skills.values():
        label = skill.slug if skill.name == skill.slug else f"{skill.slug}  [{skill.name}]"
        print(f"\n{label}\n  {skill.description}")
        for folder, files in (("scripts", skill.scripts), ("templates", skill.templates)):
            print(f"  {folder}/ ({len(files)})")
            for file in files:
                print(f"    {file}")


def _discover_self_test_scripts(root: Path) -> list[Path]:
    """Thu thập 53 entry-point scripts của 53 mô-đun chuẩn + find_skill.py để kiểm định nhanh & sạch."""
    found: dict[Path, Path] = {}
    fs = root / "find_skill.py"
    if fs.is_file():
        found[fs.resolve()] = fs
    for slug in sorted(ACTIVE_53_MODULES):
        entry = PYTHON_ENTRY_POINTS.get(slug)
        if not entry:
            continue
        candidate = root / slug / "scripts" / entry[0]
        found[candidate.resolve()] = candidate
    return sorted(found.values(), key=lambda p: p.relative_to(root).as_posix().casefold())


def _discover_pillars(root: Path) -> dict[str, Skill]:
    try:
        import yaml as yaml_mod
    except ImportError:
        yaml_mod = None
    pillars_root = root.parent / "skills"
    pillars: dict[str, Skill] = {}
    for slug in PILLAR_SKILLS:
        guide = pillars_root / slug / "SKILL.md"
        if not guide.is_file():
            continue
        name, description = read_frontmatter(guide, yaml_mod)
        pillars[slug] = Skill(guide=guide, name=name, description=description, scripts=(), templates=())
    return pillars


def self_test(root: Path) -> int:
    t_start = time.perf_counter()
    failures = 0

    # 1A. Kiểm tra 4 Skill Trụ Cột ở .agents\skills\
    try:
        pillars = _discover_pillars(root)
    except ValueError as exc:
        print(f"[FAIL] discover_pillars: {exc}", file=sys.stderr)
        return 1
    missing_pillars = [p for p in PILLAR_SKILLS if p not in pillars]
    print(f"pillars_discovered: {len(pillars)}/{EXPECTED_PILLARS} Skill Trụ Cột ({', '.join(sorted(pillars))})")
    if len(pillars) != EXPECTED_PILLARS or missing_pillars:
        failures += 1
        print(f"[FAIL] Thiếu Skill Trụ Cột: {missing_pillars}", file=sys.stderr)

    # 1B. Kiểm tra 53/53 Mô-đun chuẩn ở .agents\skills_modules\ & hợp lệ YAML frontmatter
    try:
        skills = discover_skills(root)
    except ValueError as exc:
        print(f"[FAIL] discover_skills: {exc}", file=sys.stderr)
        return 1

    skill_count_ok = len(skills) >= EXPECTED_MIN_SKILLS
    print(f"skills_discovered: {len(skills)}/{EXPECTED_MIN_SKILLS} mô-đun chuẩn · {root}")
    if not skill_count_ok:
        failures += 1
        print(f"[FAIL] Thiếu mô-đun: tìm thấy {len(skills)} < {EXPECTED_MIN_SKILLS}", file=sys.stderr)

    missing_route_slugs = sorted({slug for route in ROUTES for slug in route.skills if slug not in skills})
    missing_entry_slugs = sorted(slug for slug in PYTHON_ENTRY_POINTS if slug not in skills)
    broken_entry_scripts = sorted(
        f"{slug}:{entry[0]}"
        for slug, entry in PYTHON_ENTRY_POINTS.items()
        if slug in skills and _resolve_entry_in_skill(root / slug, entry) is None
    )
    broken_ctx_scripts = sorted(
        f"{slug}:{entry[0]}"
        for slug, _, entry in CONTEXT_ENTRY_POINTS
        if slug not in skills or _resolve_entry_in_skill(root / slug, entry) is None
    )
    missing_python_skill_entries = sorted(
        slug
        for slug, skill in skills.items()
        if any(rel.endswith(".py") and rel.count("/") == 1 for rel in skill.scripts)
        and slug not in PYTHON_ENTRY_POINTS
    )
    routed_slugs = {slug for route in ROUTES for slug in route.skills if slug in skills}
    unrouted_skills = sorted(slug for slug in skills if slug not in routed_slugs)
    if (
        missing_route_slugs
        or missing_entry_slugs
        or broken_entry_scripts
        or broken_ctx_scripts
        or missing_python_skill_entries
        or unrouted_skills
    ):
        failures += 1
        print(
            f"[FAIL] Định tuyến lệch: missing_route={missing_route_slugs}, "
            f"missing_entry={missing_entry_slugs}, broken_entry={broken_entry_scripts}, "
            f"broken_ctx={broken_ctx_scripts}, missing_py_entries={missing_python_skill_entries}, "
            f"unrouted={unrouted_skills}",
            file=sys.stderr,
        )
    else:
        print(
            f"routing_coverage: {len(routed_slugs)}/{len(skills)} mô-đun có Route riêng ({len(ROUTES)} luật) · "
            f"{len(PYTHON_ENTRY_POINTS)}/{len(PYTHON_ENTRY_POINTS)} entry Python hợp lệ"
        )

    # 2. Kiểm tra py_compile 100% file .py trong kho 53 mô-đun + studio_skill_router.py
    sources = sorted(
        path
        for path in root.rglob("*.py")
        if path.is_file() and not any(part in IGNORED_DIR_PARTS for part in path.parts)
    )
    router_self = Path(__file__).resolve()
    if router_self not in sources:
        sources.append(router_self)
    if not sources:
        print(f"[FAIL] Không tìm thấy tệp Python trong {root}", file=sys.stderr)
        return 1

    compile_failures = 0
    with tempfile.TemporaryDirectory(prefix="studio-skill-router-") as temporary:
        bytecode = str(Path(temporary) / "check.pyc")
        for source in sources:
            try:
                py_compile.compile(str(source), cfile=bytecode, doraise=True)
            except (OSError, py_compile.PyCompileError) as exc:
                compile_failures += 1
                print(f"[FAIL] py_compile {source}: {exc}", file=sys.stderr)

    failures += compile_failures
    print(f"py_compile: {len(sources) - compile_failures}/{len(sources)} tệp Python đạt · {root}")

    # 3. Kiểm tra các script cốt lõi của kiến trúc 4 Trụ Cột + 53 Mô-đun tồn tại
    for label, required in (
        ("v7_required_scripts", REQUIRED_V7_SCRIPTS),
        ("v8_required_scripts", REQUIRED_V8_SCRIPTS),
        ("v85_required_scripts", REQUIRED_V85_SCRIPTS),
        ("v52_core_scripts", REQUIRED_V52_SCRIPTS),
    ):
        missing = [rel for rel in required if not _required_script_exists(root, rel)]
        if missing:
            failures += len(missing)
            for rel in missing:
                print(f"[FAIL] Thiếu {label}: {rel}", file=sys.stderr)
        print(f"{label}: {len(required) - len(missing)}/{len(required)} công cụ tồn tại")

    # 4. Chạy kiểm định toàn bộ 28 entry point của 28 Mô-đun Tổng + find_skill.py
    entry_jobs: list[tuple[str, Path, tuple[str, ...]]] = []
    fs_script = root / "find_skill.py"
    if fs_script.is_file():
        entry_jobs.append(("find_skill.py", fs_script, ("--self-test",)))
    harmonizer_script = root / "studio-master-end-to-end-autopilot" / "scripts" / "talking_head_vlog_unified_orchestrator.py"
    if harmonizer_script.is_file():
        entry_jobs.append((
            "studio-master-end-to-end-autopilot/scripts/talking_head_vlog_unified_orchestrator.py",
            harmonizer_script,
            ("--self-test",),
        ))
    for slug in sorted(ACTIVE_53_MODULES):
        entry = PYTHON_ENTRY_POINTS.get(slug)
        if entry:
            resolved = _resolve_entry_in_skill(root / slug, entry)
            if resolved is not None:
                sc_path, sc_args = resolved
                entry_jobs.append((f"{slug}/scripts/{sc_path.name}::{Path(entry[0]).stem}", sc_path, sc_args))
            else:
                entry_jobs.append((f"{slug}/scripts/{entry[0]}", root / slug / "scripts" / entry[0], entry[1:]))

    if len(entry_jobs) < EXPECTED_MIN_SELF_TEST_SCRIPTS:
        failures += 1
        print(
            f"[FAIL] Số entry kiểm định ít hơn kỳ vọng: {len(entry_jobs)} < {EXPECTED_MIN_SELF_TEST_SCRIPTS}",
            file=sys.stderr,
        )
    print(f"batch_self_test: chạy song song {len(entry_jobs)} entry points (28 Mô-đun Tổng + find_skill.py)...")

    def _run_one_entry(job: tuple[str, Path, tuple[str, ...]]) -> tuple[str, bool, float, str]:
        rel, script, args = job
        if not script.is_file():
            return rel, False, 0.0, "không tồn tại"
        t0 = time.perf_counter()
        try:
            proc = subprocess.run(
                [sys.executable, "-X", "utf8", str(script), *args],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
            dt = time.perf_counter() - t0
            combined = f"{proc.stdout}\n{proc.stderr}"
            if "--self-test" in args:
                ok = proc.returncode == 0 and ("SELF_TEST_OK" in combined or "SELF-TEST PASS" in combined)
            else:
                ok = proc.returncode == 0
            if ok:
                return rel, True, dt, ""
            tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-3:]
            return rel, False, dt, f"rc={proc.returncode} · {' | '.join(tail)}"
        except Exception as exc:  # noqa: BLE001
            return rel, False, time.perf_counter() - t0, str(exc)

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        results_list = list(pool.map(_run_one_entry, entry_jobs))

    script_passed = 0
    for rel, ok, dt, detail in results_list:
        if ok:
            script_passed += 1
            print(f"  [PASS] {rel} ({dt:.2f}s)")
        else:
            failures += 1
            print(f"  [FAIL] {rel} ({dt:.2f}s) · {detail}", file=sys.stderr)
    print(f"module_entry_tests: {script_passed}/{len(entry_jobs)} entry (4 Trụ Cột + 28 Mô-đun Tổng) PASS")

    # 5. Kiểm tra định tuyến nhanh (--recommend smoke check) trên 28 Mô-đun Tổng hợp nhất
    smoke_cases: tuple[tuple[str, str, str | None], ...] = (
        ("Ngồi bàn HTPM, dựng video tư vấn dọc", "talking-head-vlog-master", "ngoi_ban_v6_validator_and_planner.py"),
        ("HTPM K6 Ngọc Long Hoàn cutout SP", "htpm-k6-master-producer", "htpm_sku_and_delivery_guard.py"),
        ("Voice Studio OmniVoice THANH THANH TVC cắt lặp 24fps", "audio-voice-and-sfx-master", "vo_24fps_grid_and_de_repeat.py"),
        ("Voice Studio Khánh Ái 0f307dd4 xoay vòng kho 32 giọng cắt lặp 24fps", "audio-voice-and-sfx-master", "vo_24fps_grid_and_de_repeat.py"),
        ("Figma design tokens sang brandkit css", "canva-and-figma-design-bridge", "figma_tokens_to_brandkit.py"),
        ("Tìm kho 448 hiệu ứng offline HyperFrames", "hyperframes", "offline_pack_finder.py"),
        ("Xuất bảng tính KPI ngân sách Ads ROAS tồn kho SKU", "openai-xlsx", "studio_kpi_financial_sheet.py"),
        ("Xuất biên bản nghiệm thu PDF từ qc_pass.json", "openai-pdf", "qc_certificate_pdf_exporter.py"),
        ("Soạn hợp đồng báo giá kịch bản 3 cột docx", "openai-docx", "client_contract_and_script_docx.py"),
        ("Tạo PowerPoint storyboard chiến dịch pptx", "openai-pptx", "campaign_storyboard_pptx_builder.py"),
        ("HyperFrames render preflight kiểm tra font", "hyperframes", "hyperframes_render_preflight.py"),
        ("Nhân bản DNA tập phim mới từ blueprint", "video-style-and-reverse-dna", "episode_dna_cloner.py"),
        ("Kiểm duyệt forensic batch qc video", "video-qc-auditor", "forensic_qc_analyzer.py"),
        ("Salon Feel Chicken SKANEST MS BĐS", "brand-verticals-clinic-salon-fnb", "multi_industry_brand_composer.py"),
        ("Xoay vòng tài khoản Video AI Gemini Web Pro Flow", "ai-account-and-canvas-orchestrator", "multi_account_quota_scheduler.py"),
        ("Kiểm tra Zalo whitelist CT Hằng chống nhắn nhầm", "zalo-intel-and-whitelist-guard", "readonly_knowledge_digest.py"),
        ("TVC QC sản phẩm full episode generator Beat-Grid", "commercial-tvc-and-space-video", "tvc_full_episode_generator.py"),
        ("Ngồi bàn batch 14 reels 5 theme variants sau vai", "talking-head-vlog-master", "behind_shoulder_card_generator.py"),
        ("Cắt lưới 2x2 Photoshop và tạo Contact Sheet QA", "photoshop-pro-studio", "quad_splitter_and_contact_sheet.py"),
        ("Canva CSV Bulk Create", "canva-and-figma-design-bridge", "canva_csv_campaign_matrix.py"),
        ("CapCut->HyperFrames bridge", "capcut-pro-editor", "capcut_to_hyperframes_bridge.py"),
        ("K4 Cast Bible", "phim-ai-flow-prompt", "k4_character_cast_bible_guard.py"),
        ("TVC Showroom KOL", "commercial-tvc-and-space-video", "spatial_tvc_kol_lowerthird_builder.py"),
        ("Chữ 3D vàng Photoshop ps_vietnamese_3d_gold_text_layer_jsx", "photoshop-pro-studio", "ps_vietnamese_3d_gold_text_layer_jsx.py"),
        ("Tách nền chai thủy tinh defringe glass specular cutout", "photoshop-pro-studio", "ps_glass_gloss_and_edge_defringe_jsx.py"),
        ("Bóng tiếp đất ambient occlusion cutout floor contact shadow", "photoshop-pro-studio", "ps_natural_floor_contact_shadow_jsx.py"),
        ("Kiểm toán Alpha SP cutout bị mất", "photoshop-pro-studio", "cutout_alpha_repair_and_integrity_auditor.py"),
        ("Cầu nối J-cut L-cut micro fade micro zoom CapCut", "capcut-pro-editor", "capcut_jcut_lcut_and_micro_fade_timeline_surgeon.py"),
        ("Dựng sân khấu 3D thô Blender 5.3 khóa góc máy", "cinema-camera-and-staging", "blender_scene_helper.py"),
        ("Cỡ cảnh điện ảnh cinema_grammar_planner", "cinema-camera-and-staging", "cinema_grammar_planner.py"),
        ("9 shot 3x3 storyboard nine_shot_storyboard_builder", "cinema-camera-and-staging", "nine_shot_storyboard_builder.py"),
        ("Visual staging matchcut blocking spielberg", "cinema-camera-and-staging", "visual_story_blocking_and_matchcut_engine_v50.py"),
        ("Kuleshov audiovision suspense", "cinema-camera-and-staging", "suspense_kuleshov_and_audiovision_director_v50.py"),
        ("Khử xám ảnh histogram degray", "color-grading-and-lut-master", "auto_histogram_curves_degray.py"),
        ("Làm vlog talking head chia sẻ góc quay dựng Premiere AE", "talking-head-vlog-master", "ngoi_ban_v6_validator_and_planner.py"),
        ("Viết lời thoại cảm xúc có ẩn ý subtext và chỉ đạo diễn xuất phim AI", "phim-ai-flow-prompt", "flow_storyboard_compiler.py"),
        ("Đạo diễn góc máy cảm xúc và tiêu cự 85mm cho cảnh sững sờ", "cinema-camera-and-staging", "cinema_grammar_planner.py"),
        ("Edit kĩ xảo VFX Light Sweep Light Leak và cắt dựng cảm xúc L-Cut", "premiere-aftereffects-master", "premiere_xml_and_qc_bridge.py"),
        ("Điêu khắc nhịp thở người thật phiên âm từ mượn chống SFX lố", "audio-voice-and-sfx-master", "vo_24fps_grid_and_de_repeat.py"),
        ("Dựng kỹ xảo motion blur halation chữ stroke up và chuyển cảnh jl cut trên Tool Edit", "premiere-aftereffects-master", "premiere_xml_and_qc_bridge.py"),
        ("Làm phim drama gia đình vượt chuẩn MuseViral quad blocking 8 mô típ lật kèo hỏi ngược", "phim-ai-flow-prompt", "flow_storyboard_compiler.py"),
        ("Edit video kiểu vlog F20 chị Oanh 100 source multicam Bản Hồng", "talking-head-vlog-master", "ngoi_ban_v6_validator_and_planner.py"),
        ("Quảng cáo nhận diện quán Feel Chicken Dốc Đại Học Nha Trang gà ngũ vị mì cay mực khổng lồ", "brand-verticals-clinic-salon-fnb", "multi_industry_brand_composer.py"),
    )
    smoke_ok = 0
    for query, expected_top, expected_script in smoke_cases:
        recs = recommend(skills, query)
        if not recs or recs[0][0].slug != expected_top:
            failures += 1
            got = recs[0][0].slug if recs else "NONE"
            print(
                f"  [FAIL] recommend({query!r}) -> {got} (kỳ vọng {expected_top})",
                file=sys.stderr,
            )
            continue
        _, cmd = command_for(recs[0][0], recs[0][1])
        if expected_script and expected_script not in cmd and Path(expected_script).stem not in cmd:
            failures += 1
            print(
                f"  [FAIL] command_for({query!r}) -> {cmd} (kỳ vọng {expected_script})",
                file=sys.stderr,
            )
            continue
        smoke_ok += 1
    print(f"recommend_smoke_tests: {smoke_ok}/{len(smoke_cases)} tình huống định tuyến chính xác")

    # 6. Chống tụt điểm định tuyến trên câu nói thật (routing_tests/*.json). Ngưỡng = mức đo 24/12/2026 trừ 5 điểm.
    import json as _json
    floors = {"hoc.json": (0.94, 0.95), "giu_rieng.json": (0.90, 0.95), "kiem_cuoi.json": (0.90, 0.95),
              "mu.json": (0.64, 0.76)}
    tests_dir = Path(__file__).with_name("routing_tests")
    for fname, (min_top1, min_top3) in floors.items():
        fpath = tests_dir / fname
        if not fpath.is_file():
            failures += 1
            print(f"routing_regression {fname}: FAIL (thiếu tệp {fpath})", file=sys.stderr)
            continue
        cases = _json.loads(fpath.read_text(encoding="utf-8"))
        t1 = t3 = 0
        for case in cases:
            got = [sk.slug for sk, _ in recommend(skills, case["q"])]
            t1 += bool(got) and got[0] in case["expect"]
            t3 += any(g in case["expect"] for g in got)
        n = max(len(cases), 1)
        ok = t1 / n >= min_top1 and t3 / n >= min_top3
        failures += 0 if ok else 1
        print(f"routing_regression {fname}: top1 {t1}/{n} · top3 {t3}/{n} {'PASS' if ok else 'FAIL (tụt dưới ngưỡng)'}",
              file=sys.stdout if ok else sys.stderr)

    total_elapsed = time.perf_counter() - t_start
    print(f"total_elapsed: {total_elapsed:.2f}s")
    if failures:
        print(f"SELF_TEST_FAIL ({failures} lỗi)", file=sys.stderr)
        return 1
    print("SELF_TEST_OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Điều phối và kiểm định 4 skill trụ cột + các mô-đun chuẩn Full Studio")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--list", action="store_true", help="Liệt kê các mô-đun chuẩn, scripts/ và templates/.")
    modes.add_argument("--recommend", metavar="YÊU_CẦU", help="Gợi ý tối đa 3 kỹ năng và lệnh PowerShell.")
    modes.add_argument(
        "--self-test",
        action="store_true",
        help="Kiểm tra 4 skill trụ cột + các mô-đun chuẩn, py_compile 100%% tệp .py, chạy kiểm định entry points và bộ câu định tuyến.",
    )
    args = parser.parse_args(argv)

    try:
        root = find_skills_root()
        if args.self_test:
            return self_test(root)
        skills = discover_skills(root)
        if args.list:
            print_inventory(root, skills)
            return 0

        if not args.recommend.strip():
            parser.error("--recommend cần một yêu cầu có nội dung.")
        results = recommend(skills, args.recommend)
        query = ' '.join(args.recommend.casefold().replace('-', ' ').split())
        plus = root.parent / 'extensions' / 'studio-chatgpt-plus' / 'SKILL.md'
        show_plus = plus.is_file() and any(term in query for term in (
            'chatgpt plus', 'chat gpt plus', 'chatgpt images', 'deep research',
            'quota plus', 'hạn mức plus', 'hệ sinh thái openai', 'codex plus'))
        if show_plus:
            print(f"Tiện ích studio-chatgpt-plus · Đọc {plus}")
        if not results and not show_plus:
            print("Chưa tìm thấy kỹ năng phù hợp. Dùng --list để tra theo tên kỹ năng.")
        if results and set(results[0][1]) <= {"câu ví dụ", "mô tả"}:
            print(
                "Độ tin cậy thấp (không khớp cụm từ nào, chỉ gần câu ví dụ/mô tả): "
                "đọc dòng description của 3 mô-đun dưới rồi tự chọn; nếu chọn khác, thêm câu của người dùng "
                "vào .agents/skills/routing_examples.json đúng mô-đun."
            )
        for index, (skill, evidence) in enumerate(results, start=1):
            label, command = command_for(skill, evidence)
            print(f"{index}. {skill.slug} · Khớp {', '.join(evidence)}")
            print(f"   {label}\n   {command}")

        matched_slugs = {skill.slug for skill, _ in results}
        th_vlog_terms = (
            "vlog", "talking head", "talking a head", "ngồi bàn", "ngoi ban", "kobe",
            "góc quay", "goc quay", "chia sẻ", "chia se", "tư vấn", "tu van",
            "dựng video", "dung video", "premiere", "after effects", "ae", "capcut",
        )
        harmonizer = root / "studio-master-end-to-end-autopilot" / "scripts" / "talking_head_vlog_unified_orchestrator.py"
        if harmonizer.is_file() and (
            bool(matched_slugs & HARMONIZED_TH_VLOG_SLUGS)
            or any(f" {term} " in f" {query} " for term in th_vlog_terms)
        ):
            print(
                "\n[DÂY CHUYỀN TRUNG HÒA 7 TẦNG × 5 NHỊP — DÙNG HẾT 13 MÔ-ĐUN TỔNG + 98 CÔNG CỤ V52 (0% CHIA LẺ / 0% XÓA THÔNG TIN)]"
            )
            print(
                "   Tầng 1 (video-style-and-reverse-dna + viral-3hook-script-architect) -> "
                "Tầng 2 (cinema-camera-and-staging: Góc quay & 9-Shot Match-Cut) -> "
                "Tầng 3 (talking-head-vlog-master: RVM Sau Vai × Sân khấu Ẩn dụ SVG & PiP) -> "
                "Tầng 4 (photoshop-pro-studio: Chữ 3D VN X=540 Auto-Mute) -> "
                "Tầng 5 (color-grading-and-lut-master: Khử xám + Da I-Line 126° + 3D LUT) -> "
                "Tầng 6 (audio-voice-and-sfx-master: Whisper 1.00x + Smart BGM + Micro-SFX -14 LUFS) -> "
                "Tầng 7 (premiere-aftereffects-master × capcut-pro-editor × hyperframes + video-qc-auditor)"
            )
            print(
                f"   & {powershell_literal(sys.executable)} -X utf8 {powershell_literal(harmonizer)} "
                f"--brief {powershell_literal(args.recommend.strip())}"
            )
        return 0
    except (OSError, ValueError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
