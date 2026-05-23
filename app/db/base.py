from sqlalchemy.orm import DeclarativeBase
import importlib


class Base(DeclarativeBase):
    pass


importlib.import_module("app.models")
