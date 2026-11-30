from dataclasses import dataclass

from fastapi import APIRouter


@dataclass(frozen=True)
class Module:
    """Descriptor of a pluggable module.

    name: package name under app.modules and the prefix of every table it owns ('<name>__<table>').
    router: the module's router from '<module>/routers/api.py', the only place where its URLs and tags are set.
    depends_on: modules whose 'service' / 'schemas' this module may import. Checked by tests/test_architecture.py.
    """

    name: str
    router: APIRouter
    depends_on: tuple[str, ...] = ()
