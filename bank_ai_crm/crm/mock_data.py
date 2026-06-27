from __future__ import annotations


CUSTOMERS = [
    {
        "id": "C001",
        "name": "Nguyễn Văn An",
        "segment": "Priority",
        "city": "Hà Nội",
        "rm_owner": "Trần Minh",
        "preferred_channel": "email",
        "relationship_since": "2019-04-12",
        "tags": ["vay_mua_nha", "bao_hiem", "tiet_kiem_lon"],
        "profile_summary": "Khách hàng ưu tiên, có khoản vay mua nhà và tiền gửi kỳ hạn lớn.",
        "risk_flags": ["KYC hợp lệ", "Không có nợ quá hạn"],
        "products": [
            {
                "type": "home_loan",
                "name": "Vay mua nhà An Gia",
                "balance_vnd": 2_000_000_000,
                "opened_at": "2024-08-15",
            },
            {
                "type": "term_deposit",
                "name": "Tiết kiệm 12 tháng Online",
                "amount_vnd": 1_500_000_000,
                "maturity_date": "2026-07-01",
                "rate": "5.2%",
            },
        ],
    },
    {
        "id": "C002",
        "name": "Lê Thị Mai",
        "segment": "Mass Affluent",
        "city": "TP.HCM",
        "rm_owner": "Trần Minh",
        "preferred_channel": "phone",
        "relationship_since": "2021-11-02",
        "tags": ["tiet_kiem", "the_tin_dung"],
        "profile_summary": "Khách hàng gửi tiết kiệm đều, phản hồi tốt với ưu đãi lãi suất.",
        "risk_flags": ["KYC hợp lệ"],
        "products": [
            {
                "type": "term_deposit",
                "name": "Tiết kiệm Phát Lộc",
                "amount_vnd": 800_000_000,
                "maturity_date": "2026-06-30",
                "rate": "5.0%",
            },
            {
                "type": "credit_card",
                "name": "Bank A Platinum",
                "limit_vnd": 150_000_000,
            },
        ],
    },
    {
        "id": "C003",
        "name": "Phạm Quốc Huy",
        "segment": "SME Owner",
        "city": "Đà Nẵng",
        "rm_owner": "Hoàng Lan",
        "preferred_channel": "email",
        "relationship_since": "2018-03-20",
        "tags": ["sme", "han_muc_tin_dung", "tiet_kiem_lon"],
        "profile_summary": "Chủ doanh nghiệp nhỏ, thường tái tục tiền gửi để cân đối dòng tiền.",
        "risk_flags": ["KYC hợp lệ", "Cần cập nhật báo cáo tài chính Q2"],
        "products": [
            {
                "type": "working_capital",
                "name": "Hạn mức bổ sung vốn lưu động",
                "limit_vnd": 3_000_000_000,
                "review_date": "2026-07-15",
            },
            {
                "type": "term_deposit",
                "name": "Tiền gửi doanh nghiệp 6 tháng",
                "amount_vnd": 2_300_000_000,
                "maturity_date": "2026-07-04",
                "rate": "4.9%",
            },
        ],
    },
    {
        "id": "C004",
        "name": "Đỗ Hoàng Nam",
        "segment": "Payroll",
        "city": "Hà Nội",
        "rm_owner": "Trần Minh",
        "preferred_channel": "phone",
        "relationship_since": "2025-01-08",
        "tags": ["luong", "vay_tieu_dung"],
        "profile_summary": "Khách nhận lương qua Bank A, có nhu cầu vay tiêu dùng nhỏ.",
        "risk_flags": ["KYC hợp lệ"],
        "products": [
            {
                "type": "salary_account",
                "name": "Tài khoản lương Bank A",
                "average_balance_vnd": 65_000_000,
            }
        ],
    },
]

INTERACTIONS = [
    {
        "id": "I001",
        "customer_id": "C001",
        "date": "2026-06-20",
        "channel": "call",
        "outcome": "interested",
        "note": "Anh An hỏi về bảo vệ tài chính cho gia đình khi khoản vay mua nhà còn dư nợ lớn.",
    },
    {
        "id": "I002",
        "customer_id": "C001",
        "date": "2026-06-12",
        "channel": "email",
        "outcome": "opened",
        "note": "Mở email tư vấn gia hạn tiết kiệm, chưa phản hồi.",
    },
    {
        "id": "I003",
        "customer_id": "C002",
        "date": "2026-06-21",
        "channel": "branch",
        "outcome": "positive",
        "note": "Chị Mai muốn được gọi trước ngày đáo hạn để so sánh lãi suất.",
    },
    {
        "id": "I004",
        "customer_id": "C003",
        "date": "2026-06-18",
        "channel": "call",
        "outcome": "needs_follow_up",
        "note": "Anh Huy cần tư vấn cách chia kỳ hạn tiền gửi để tối ưu dòng tiền công ty.",
    },
    {
        "id": "I005",
        "customer_id": "C004",
        "date": "2026-06-09",
        "channel": "chat",
        "outcome": "neutral",
        "note": "Khách hỏi điều kiện vay tiêu dùng cho CBNV nhận lương qua Bank A.",
    },
]

OPPORTUNITIES = [
    {
        "id": "O001",
        "customer_id": "C001",
        "product_code": "INS-CREDIT-LIFE",
        "name": "Bảo hiểm nhân thọ liên kết tín dụng",
        "stage": "qualified",
        "probability": 0.40,
        "next_step": "Gọi tư vấn gói bảo vệ dư nợ vay mua nhà.",
        "reason": "Có khoản vay mua nhà 2 tỷ và đã hỏi về bảo vệ tài chính gia đình.",
    },
    {
        "id": "O002",
        "customer_id": "C002",
        "product_code": "TD-ROLLOVER-PLUS",
        "name": "Gia hạn tiết kiệm kèm ưu đãi lãi suất",
        "stage": "proposal",
        "probability": 0.62,
        "next_step": "Gọi trước ngày 30/06 để chốt kỳ hạn mới.",
        "reason": "Khách yêu cầu được gọi so sánh lãi suất trước ngày đáo hạn.",
    },
    {
        "id": "O003",
        "customer_id": "C003",
        "product_code": "SME-CASHFLOW",
        "name": "Tư vấn chia kỳ hạn tiền gửi doanh nghiệp",
        "stage": "discovery",
        "probability": 0.55,
        "next_step": "Gửi phương án chia 3 kỳ hạn và nhắc bổ sung báo cáo tài chính Q2.",
        "reason": "Khách cần tối ưu dòng tiền và có hạn mức vốn lưu động sắp review.",
    },
]

CAMPAIGNS = [
    {
        "id": "CMP001",
        "name": "Gia hạn tiết kiệm hè 2026",
        "eligible_tags": ["tiet_kiem", "tiet_kiem_lon"],
        "offer": "Cộng thêm 0.2%/năm cho kỳ hạn từ 6 tháng khi tái tục trong 7 ngày.",
    },
    {
        "id": "CMP002",
        "name": "Bảo hiểm liên kết tín dụng",
        "eligible_tags": ["vay_mua_nha", "bao_hiem"],
        "offer": "Tư vấn gói bảo vệ dư nợ vay và quyền lợi bảo vệ gia đình.",
    },
    {
        "id": "CMP003",
        "name": "Thẻ tín dụng Priority",
        "eligible_tags": ["the_tin_dung", "luong"],
        "offer": "Miễn phí thường niên năm đầu, hoàn tiền cho chi tiêu thiết yếu.",
    },
]

PRODUCTS = [
    {
        "code": "TD-ROLLOVER-PLUS",
        "name": "Gia hạn tiết kiệm kèm ưu đãi lãi suất",
        "category": "deposit",
        "suitability": "Khách có tiền gửi đáo hạn trong 7 ngày, ưu tiên khách có số dư từ 500 triệu VND.",
    },
    {
        "code": "INS-CREDIT-LIFE",
        "name": "Bảo hiểm nhân thọ liên kết tín dụng",
        "category": "insurance",
        "suitability": "Khách có khoản vay mua nhà hoặc vay dài hạn, cần bảo vệ tài chính gia đình.",
    },
    {
        "code": "SME-CASHFLOW",
        "name": "Tư vấn chia kỳ hạn tiền gửi doanh nghiệp",
        "category": "sme",
        "suitability": "Chủ doanh nghiệp cần duy trì thanh khoản và tối ưu lợi suất.",
    },
]
