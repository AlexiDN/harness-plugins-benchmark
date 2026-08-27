from dataclasses import dataclass


@dataclass
class Settings:
    port: int = 8000
    debug: bool = False
    timeout: int = 30


def load_settings(raw, errors=None):
    raise NotImplementedError
