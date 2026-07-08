from pathlib import Path

import rtoml


ROOT = Path(__file__).resolve().parents[1]


def test_plugin_metadata_is_valid():
    config = rtoml.load(ROOT / 'plugin.toml')

    assert config['plugin']['summary'] == 'MongoDB 数据访问插件'
    assert config['plugin']['author'] == 'yzbf'
    assert config['plugin']['tags'] == ['storage']
    assert config['plugin']['database'] == ['mysql', 'postgresql']
    assert config['app']['router'] == ['v1']


def test_required_plugin_files_exist():
    assert (ROOT / 'plugin.toml').is_file()
    assert (ROOT / 'README.md').is_file()
    assert (ROOT / '__init__.py').is_file()
    assert (ROOT / '.env.example').is_file()
    assert (ROOT / 'requirements.txt').is_file()
