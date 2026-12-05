from lib.chapter12.seci import Knowledge, SeciMode, next_mode, seci_mode


def test_暗黙知から暗黙知は共同化() -> None:
    assert seci_mode(Knowledge.TACIT, Knowledge.TACIT) is SeciMode.SOCIALIZATION


def test_暗黙知から形式知は表出化() -> None:
    assert seci_mode(Knowledge.TACIT, Knowledge.EXPLICIT) is SeciMode.EXTERNALIZATION


def test_形式知から形式知は連結化() -> None:
    assert seci_mode(Knowledge.EXPLICIT, Knowledge.EXPLICIT) is SeciMode.COMBINATION


def test_形式知から暗黙知は内面化() -> None:
    assert seci_mode(Knowledge.EXPLICIT, Knowledge.TACIT) is SeciMode.INTERNALIZATION


def test_次の段階は変換の先の知識から始まる() -> None:
    mode = SeciMode.SOCIALIZATION
    order = [mode]
    for _ in range(4):
        mode = next_mode(mode)
        order.append(mode)
    assert order == [
        SeciMode.SOCIALIZATION,
        SeciMode.EXTERNALIZATION,
        SeciMode.COMBINATION,
        SeciMode.INTERNALIZATION,
        SeciMode.SOCIALIZATION,
    ]
