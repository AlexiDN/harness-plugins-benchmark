from dataclasses import dataclass


@dataclass
class Settings:
    port: int = 8000
    debug: bool = False
    timeout: int = 30


def load_settings(raw, errors=None):
    if errors is None:
        errors = []

    s = Settings()

    for field, caster in (("port", int), ("timeout", int)):
        if field in raw:
            try:
                setattr(s, field, caster(raw[field]))
            except ValueError:
                errors.append(f"{field}: invalid value {raw[field]!r}")

    if "debug" in raw:
        s.debug = raw["debug"].lower() == "true"

    return s
