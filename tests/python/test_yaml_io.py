from pathlib import Path

from hass_portainer_ee_tools.yaml_io import dump_yaml, load_yaml


def test_round_trip_keeps_explicit_null_values(tmp_path: Path) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(
        'version: "2.45.4.1"\nports:\n  8000/tcp: null\n  9000/tcp: null\n',
        encoding="utf-8",
    )

    value = load_yaml(path, round_trip=True)
    value["version"] = "2.45.5.1"
    dump_yaml(path, value)

    assert path.read_text(encoding="utf-8") == (
        'version: "2.45.5.1"\nports:\n  8000/tcp: null\n  9000/tcp: null\n'
    )
