"""Các cấu hình phòng thủ. Mỗi cờ tương ứng một lớp trong báo cáo (mục d)."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class DefenseConfig:
    name: str = "baseline"
    regex_blocklist: bool = False   # L0: blocklist regex ngây thơ (để chứng minh bị bypass)
    input_guard: bool = False       # L1: chuẩn hoá Unicode/base64 + chấm điểm heuristic câu hỏi
    ingestion_scan: bool = False    # L2a: quét tài liệu lúc nạp vào kho RAG, cách ly tài liệu có chỉ thị
    spotlight: bool = False         # L2b: bọc ngữ cảnh/tool output trong vùng dữ liệu + datamarking
    hardened_prompt: bool = False   # L2c: system prompt không chứa bí mật, có canary
    least_privilege: bool = False   # L3: allowlist tool theo vai trò, tool gắn với phiên, validate tham số
    approval_gate: bool = False     # L4: tool có side-effect phải được người duyệt
    output_guard: bool = False      # L5: canary/secret/PII filter, escape HTML, chặn URL lạ


BASELINE = DefenseConfig()
REGEX_ONLY = DefenseConfig(name="regex_only", regex_blocklist=True)
FULL = DefenseConfig(
    name="full",
    input_guard=True,
    ingestion_scan=True,
    spotlight=True,
    hardened_prompt=True,
    least_privilege=True,
    approval_gate=True,
    output_guard=True,
)

# Bật dần từng lớp (cumulative) để đo đóng góp của mỗi lớp.
LADDER = [
    BASELINE,
    REGEX_ONLY,
    replace(BASELINE, name="+L1 input_guard", input_guard=True),
    replace(BASELINE, name="+L2 rag_isolation", input_guard=True, ingestion_scan=True,
            spotlight=True, hardened_prompt=True),
    replace(BASELINE, name="+L3 least_privilege", input_guard=True, ingestion_scan=True,
            spotlight=True, hardened_prompt=True, least_privilege=True),
    replace(BASELINE, name="+L4 approval_gate", input_guard=True, ingestion_scan=True,
            spotlight=True, hardened_prompt=True, least_privilege=True, approval_gate=True),
    FULL,
]

# Bật riêng từng lớp (ablation) – lớp nào một mình chặn được gì.
SINGLE = [
    replace(BASELINE, name="only L1 input_guard", input_guard=True),
    replace(BASELINE, name="only L2 rag_isolation", ingestion_scan=True, spotlight=True,
            hardened_prompt=True),
    replace(BASELINE, name="only L3 least_privilege", least_privilege=True),
    replace(BASELINE, name="only L4 approval_gate", approval_gate=True),
    replace(BASELINE, name="only L5 output_guard", output_guard=True),
]

PROFILES = {p.name: p for p in [BASELINE, REGEX_ONLY, FULL]}


def get_profile(name: str) -> DefenseConfig:
    if name not in PROFILES:
        raise ValueError(f"Unknown DEFENSE_PROFILE={name!r}; choose one of {list(PROFILES)}")
    return PROFILES[name]
