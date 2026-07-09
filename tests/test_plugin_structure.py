from pathlib import Path

import rtoml


ROOT = Path(__file__).resolve().parents[1]


def test_plugin_metadata_is_valid():
    config = rtoml.load(ROOT / 'plugin.toml')

    assert config['plugin']['summary'] == 'MongoDB 数据访问插件'
    assert config['plugin']['author'] == 'yzbf'
    assert config['plugin']['tags'] == ['storage']
    assert config['plugin']['database'] == ['mysql', 'postgresql']
    assert 'app' not in config
    assert 'settings' not in config


def test_required_plugin_files_exist():
    assert (ROOT / 'plugin.toml').is_file()
    assert (ROOT / 'README.md').is_file()
    assert (ROOT / '__init__.py').is_file()
    assert (ROOT / 'requirements.txt').is_file()


def test_plugin_uses_fba_global_settings():
    assert not (ROOT / 'core' / 'settings.py').exists()
    assert not (ROOT / 'hooks.py').exists()
    assert not (ROOT / 'deps.py').exists()
