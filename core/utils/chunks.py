import itertools
from typing import Iterable, Iterator, TypeVar

T = TypeVar("T")


def chunks(lst, n):
    """Возвращает последовательные чанки размера n из списка."""
    for i in range(0, len(lst), n):
        yield lst[i : i + n]  # noqa: E203


def chunked(iterable: Iterable[T], chunk_size: int) -> Iterator[tuple[T]]:
    if chunk_size < 1:
        raise ValueError("Размер чанка должен быть больше 0")

    iterator = iter(iterable)
    while True:
        data = tuple(itertools.islice(iterator, chunk_size))
        if not data:
            return []
        yield data
