"""Hidden e2e check for the rename-class task.

Run against a project checkout with PYTHONPATH pointing at its src/, e.g.:
    PYTHONPATH=project/src pytest tasks/rename-class/tests
"""
import importlib

import pytest


def test_old_module_is_gone():
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("openstoreplugin.models.application_config")


def test_new_class_importable_from_new_location():
    module = importlib.import_module("openstoreplugin.models.config")
    assert hasattr(module, "AppConfig"), "AppConfig must live in models/config.py"


def test_old_class_name_is_gone_from_new_module():
    module = importlib.import_module("openstoreplugin.models.config")
    assert not hasattr(module, "ApplicationConfiguration")


def test_fields_unchanged():
    from openstoreplugin.models.config import AppConfig

    fields = set(AppConfig.model_fields.keys())
    assert {"version", "authentik_config", "docker_configs", "extra"} <= fields


def test_controller_plugin_uses_new_class():
    from openstoreplugin.controller_plugin import ControllerPlugin
    from openstoreplugin.models.config import AppConfig

    assert ControllerPlugin.__init__.__annotations__["application_config"] is AppConfig


def test_controller_hooks_type_hint_updated():
    import inspect

    from openstoreplugin.models.controller_hooks import ControllerHooks

    src = inspect.getsource(ControllerHooks.save_config)
    assert "AppConfig" in src
    assert "ApplicationConfiguration" not in src


def test_package_still_imports_cleanly():
    importlib.import_module("openstoreplugin")
    importlib.import_module("openstoreplugin.models")
