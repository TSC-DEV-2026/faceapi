"""Exceções da Face API."""


class FaceApiError(Exception):
    """Erro base da aplicação."""


class ConfigError(FaceApiError):
    """Configuração inválida."""
