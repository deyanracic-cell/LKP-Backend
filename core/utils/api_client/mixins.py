"""Миксины для HTTP клиентов с общими утилитами."""


class TextUtilsMixin:
    """Миксин для предоставления утилит для обработки текста для HTTP клиентов."""

    @staticmethod
    def _decode_utf8_escapes(text: str) -> str:
        """Декодирует escape-последовательности UTF-8 в строке."""
        try:
            if isinstance(text, str) and "\\x" in text:
                return text.encode("latin1").decode("unicode_escape").encode("latin1").decode("utf-8")
            return text
        except (UnicodeDecodeError, UnicodeEncodeError):
            return text
