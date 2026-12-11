"""Тесты командной строки: вход, выход и коды возврата."""

import io
import json

import main

SOURCE = "port := 8080;\ncfg := ([ port : @{port} ]);\n"


def run(tmp_path, text, capsys):
    """Запустить конвертер и вернуть код возврата и путь вывода."""
    output = tmp_path / "out.json"
    code = main.main(["--output", str(output)], io.StringIO(text))
    capsys.readouterr()
    return code, output


def test_writes_json_file(tmp_path, capsys):
    """Результат записывается в файл, заданный ключом."""
    code, output = run(tmp_path, SOURCE, capsys)
    assert code == main.EXIT_OK
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data == {"port": 8080, "cfg": {"port": 8080}}


def test_prints_json(tmp_path, capsys):
    """Результат также печатается на экран."""
    output = tmp_path / "out.json"
    main.main(["--output", str(output)], io.StringIO(SOURCE))
    assert '"port": 8080' in capsys.readouterr().out


def test_creates_directory(tmp_path, capsys):
    """Недостающий каталог создаётся."""
    output = tmp_path / "sub" / "dir" / "out.json"
    code = main.main(["--output", str(output)], io.StringIO(SOURCE))
    capsys.readouterr()
    assert code == main.EXIT_OK
    assert output.exists()


def test_syntax_error_code(tmp_path, capsys):
    """Ошибка во входном тексте: код возврата 1 и сообщение."""
    code, output = run(tmp_path, "a := ;", capsys)
    assert code == main.EXIT_ERROR
    assert not output.exists()


def test_error_message_in_stderr(tmp_path, capsys):
    """Сообщение об ошибке идёт в поток ошибок."""
    output = tmp_path / "out.json"
    main.main(["--output", str(output)], io.StringIO("a := @{b};"))
    assert "не объявлена" in capsys.readouterr().err


def test_examples_convert(tmp_path, capsys):
    """Все примеры из каталога examples преобразуются."""
    import pathlib

    folder = pathlib.Path(__file__).resolve().parent.parent
    for source in sorted((folder / "examples").glob("*.conf")):
        text = source.read_text(encoding="utf-8")
        code, _ = run(tmp_path, text, capsys)
        assert code == main.EXIT_OK, source.name
