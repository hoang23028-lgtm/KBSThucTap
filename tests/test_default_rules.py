from src.default_rules import default_rules


def test_game_rules_are_disabled():
    game_rules = [
        rule for rule in default_rules() if rule["target_major"] == "GAME TECHNOLOGY"
    ]

    assert game_rules
    assert all(not rule["active"] for rule in game_rules)


def test_iot_and_software_rules_have_validated_conditions():
    rules = default_rules()
    iot = next(
        rule
        for rule in rules
        if rule["name"] == "IoT - Lập trình, dữ liệu và kết nối"
    )
    software = next(
        rule
        for rule in rules
        if rule["name"] == "SE - Nền tảng phát triển phần mềm"
    )

    assert iot["conditions"] == [
        {"course": "Algorithm and Programming", "operator": ">=", "value": 70},
        {"course": "Database Technology", "operator": ">=", "value": 80},
        {"course": "Computer Networks", "operator": ">=", "value": 82},
    ]
    assert software["conditions"] == [
        {"course": "Algorithm and Programming", "operator": ">=", "value": 84},
        {"course": "Object Oriented Programming", "operator": ">=", "value": 84},
        {"course": "Program Design Methods", "operator": ">=", "value": 72},
    ]
