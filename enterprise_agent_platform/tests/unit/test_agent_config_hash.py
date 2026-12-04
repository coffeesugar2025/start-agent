from app.services.agent_version_service import (
    calculate_config_hash,
)


def test_same_config_has_same_hash():
    config_a = {
        "model": "example-model",
        "temperature": 0.2,
    }

    config_b = {
        "temperature": 0.2,
        "model": "example-model",
    }

    assert calculate_config_hash(
        config_a
    ) == calculate_config_hash(config_b)


def test_different_config_has_different_hash():
    config_a = {
        "model": "example-model",
        "temperature": 0.2,
    }

    config_b = {
        "model": "example-model",
        "temperature": 0.5,
    }

    assert calculate_config_hash(
        config_a
    ) != calculate_config_hash(config_b)