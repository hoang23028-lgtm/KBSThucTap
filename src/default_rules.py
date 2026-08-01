"""Bộ luật chuyên gia mặc định, đối chiếu ACM/IEEE và dữ liệu nội bộ."""

RULESET_VERSION = "2026.08"


def _rule(
    name: str,
    description: str,
    conditions: list[dict],
    target_major: str,
    weight: float,
    rule_family: str,
    *,
    active: bool = True,
    priority: int = 0,
) -> dict:
    return {
        "name": name,
        "description": description,
        "conditions": conditions,
        "logic": "AND",
        "action_type": "boost",
        "target_major": target_major,
        "weight": weight,
        "rule_family": rule_family,
        "ruleset_version": RULESET_VERSION,
        "priority": priority,
        "active": active,
    }


def default_rules() -> list[dict]:
    """Trả về tập luật đã được kiểm chứng theo tri thức miền và dữ liệu."""
    return [
        _rule(
            "DS - Nền tảng toán",
            "Đại số tuyến tính >= 82 VÀ Giải tích >= 82 → tăng Khoa học Dữ liệu",
            [
                {"course": "Linear Algebra", "operator": ">=", "value": 82},
                {"course": "Calculus", "operator": ">=", "value": 82},
            ],
            "DATA SCIENCE",
            0.16,
            "DS_MATH",
        ),
        _rule(
            "DS - Toán và thống kê",
            "Thống kê >= 80 VÀ Đại số tuyến tính >= 82 VÀ Giải tích >= 82 → tăng Khoa học Dữ liệu",
            [
                {"course": "Basic Statistics", "operator": ">=", "value": 80},
                {"course": "Linear Algebra", "operator": ">=", "value": 82},
                {"course": "Calculus", "operator": ">=", "value": 82},
            ],
            "DATA SCIENCE",
            0.10,
            "DS_MATH",
        ),
        _rule(
            "DS - Toán rất cao",
            "Đại số tuyến tính >= 82 VÀ Giải tích >= 90 → tăng mạnh Khoa học Dữ liệu",
            [
                {"course": "Linear Algebra", "operator": ">=", "value": 82},
                {"course": "Calculus", "operator": ">=", "value": 90},
            ],
            "DATA SCIENCE",
            0.08,
            "DS_MATH",
        ),
        _rule(
            "IS - AI và thuật toán",
            "AI >= 88 VÀ Thiết kế và phân tích thuật toán >= 82 → tăng Hệ thống Thông minh",
            [
                {"course": "Artificial Intelligence", "operator": ">=", "value": 88},
                {
                    "course": "Algorithm Design and Analysis",
                    "operator": ">=",
                    "value": 82,
                },
            ],
            "INTELLIGENT SYSTEM",
            0.14,
            "IS_AI",
        ),
        _rule(
            "IS - AI, thuật toán và thống kê",
            "AI >= 88 VÀ Thiết kế thuật toán >= 82 VÀ Thống kê >= 80 → tăng mạnh Hệ thống Thông minh",
            [
                {"course": "Artificial Intelligence", "operator": ">=", "value": 88},
                {
                    "course": "Algorithm Design and Analysis",
                    "operator": ">=",
                    "value": 82,
                },
                {"course": "Basic Statistics", "operator": ">=", "value": 80},
            ],
            "INTELLIGENT SYSTEM",
            0.10,
            "IS_AI",
        ),
        _rule(
            "NET - Mạng cao",
            "Mạng máy tính >= 88 → tăng Công nghệ Mạng",
            [{"course": "Computer Networks", "operator": ">=", "value": 88}],
            "NETWORK TECHNOLOGY",
            0.14,
            "NET_CORE",
        ),
        _rule(
            "NET - Mạng rất cao",
            "Mạng máy tính >= 90 → tăng mạnh Công nghệ Mạng",
            [{"course": "Computer Networks", "operator": ">=", "value": 90}],
            "NETWORK TECHNOLOGY",
            0.08,
            "NET_CORE",
        ),
        _rule(
            "NET - Mạng mạnh, CSDL thấp",
            "Mạng máy tính >= 88 VÀ CSDL < 80 → phân biệt Công nghệ Mạng với IoT/CSDL",
            [
                {"course": "Computer Networks", "operator": ">=", "value": 88},
                {"course": "Database Technology", "operator": "<", "value": 80},
            ],
            "NETWORK TECHNOLOGY",
            0.10,
            "NET_CORE",
            priority=10,
        ),
        _rule(
            "DB - CSDL và lập trình hướng đối tượng",
            "CSDL >= 88 VÀ OOP >= 75 → tăng Công nghệ CSDL",
            [
                {"course": "Database Technology", "operator": ">=", "value": 88},
                {
                    "course": "Object Oriented Programming",
                    "operator": ">=",
                    "value": 75,
                },
            ],
            "DATABASE TECHNOLOGY",
            0.14,
            "DB_CORE",
        ),
        _rule(
            "DB - CSDL chuyên sâu",
            "CSDL >= 90 VÀ OOP >= 80 → tăng mạnh Công nghệ CSDL",
            [
                {"course": "Database Technology", "operator": ">=", "value": 90},
                {
                    "course": "Object Oriented Programming",
                    "operator": ">=",
                    "value": 80,
                },
            ],
            "DATABASE TECHNOLOGY",
            0.10,
            "DB_CORE",
        ),
        _rule(
            "DB - CSDL mạnh, Mạng thấp",
            "CSDL >= 90 VÀ Mạng máy tính < 82 → phân biệt Công nghệ CSDL với IoT/Mạng",
            [
                {"course": "Database Technology", "operator": ">=", "value": 90},
                {"course": "Computer Networks", "operator": "<", "value": 82},
            ],
            "DATABASE TECHNOLOGY",
            0.10,
            "DB_CORE",
            priority=10,
        ),
        _rule(
            "IoT - Kết nối và dữ liệu",
            "Mạng máy tính >= 82 VÀ CSDL >= 82 → tăng Internet vạn vật",
            [
                {"course": "Computer Networks", "operator": ">=", "value": 82},
                {"course": "Database Technology", "operator": ">=", "value": 82},
            ],
            "INTERNET OF THINGS",
            0.12,
            "IOT_CORE",
        ),
        _rule(
            "IoT - Kết nối và dữ liệu mạnh",
            "Mạng máy tính >= 85 VÀ CSDL >= 85 → tăng mạnh Internet vạn vật",
            [
                {"course": "Computer Networks", "operator": ">=", "value": 85},
                {"course": "Database Technology", "operator": ">=", "value": 85},
            ],
            "INTERNET OF THINGS",
            0.10,
            "IOT_CORE",
        ),
        _rule(
            "GAME - Nền tảng lập trình",
            "Thuật toán và Lập trình >= 85 VÀ OOP >= 75 → ứng viên Công nghệ Game",
            [
                {
                    "course": "Algorithm and Programming",
                    "operator": ">=",
                    "value": 85,
                },
                {
                    "course": "Object Oriented Programming",
                    "operator": ">=",
                    "value": 75,
                },
            ],
            "GAME TECHNOLOGY",
            0.06,
            "GAME_CORE",
            # Chưa có môn Đồ họa/Toán cho game/Vật lý; precision nội bộ còn thấp.
            active=False,
        ),
        _rule(
            "IoT - Lập trình, dữ liệu và kết nối",
            "Lập trình >= 70 VÀ CSDL >= 80 VÀ Mạng máy tính >= 82 → tăng Internet vạn vật",
            [
                {
                    "course": "Algorithm and Programming",
                    "operator": ">=",
                    "value": 70,
                },
                {"course": "Database Technology", "operator": ">=", "value": 80},
                {"course": "Computer Networks", "operator": ">=", "value": 82},
            ],
            "INTERNET OF THINGS",
            0.10,
            "IOT_CORE",
            priority=10,
        ),
        _rule(
            "SE - Nền tảng phát triển phần mềm",
            "Lập trình >= 84 VÀ OOP >= 84 VÀ Thiết kế chương trình >= 72 → tăng Kỹ thuật Phần mềm",
            [
                {
                    "course": "Algorithm and Programming",
                    "operator": ">=",
                    "value": 84,
                },
                {
                    "course": "Object Oriented Programming",
                    "operator": ">=",
                    "value": 84,
                },
                {"course": "Program Design Methods", "operator": ">=", "value": 72},
            ],
            "SOFTWARE ENGINEERING",
            0.16,
            "SE_CORE",
        ),
        _rule(
            "SE - Lập trình chuyên sâu",
            "Lập trình >= 88 VÀ Cấu trúc dữ liệu >= 80 VÀ OOP >= 85 → tăng mạnh Kỹ thuật Phần mềm",
            [
                {
                    "course": "Algorithm and Programming",
                    "operator": ">=",
                    "value": 88,
                },
                {"course": "Data Structures", "operator": ">=", "value": 80},
                {
                    "course": "Object Oriented Programming",
                    "operator": ">=",
                    "value": 85,
                },
            ],
            "SOFTWARE ENGINEERING",
            0.10,
            "SE_CORE",
        ),
    ]
