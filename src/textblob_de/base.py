"""Extensions to the abstract base classes in ``textblob.base``."""

from abc import ABCMeta, abstractmethod

# Provide all base classes for ``textblob_de``.
from textblob.base import (
    CONTINUOUS,
    DISCRETE,
    BaseNPExtractor,
    BaseParser,
    BaseSentimentAnalyzer,
    BaseTagger,
    BaseTokenizer,
)
from textblob.blob import BaseBlob

__all__ = [
    "CONTINUOUS",
    "DISCRETE",
    "BaseBlob",
    "BaseLemmatizer",
    "BaseNPExtractor",
    "BaseParser",
    "BaseSentimentAnalyzer",
    "BaseTagger",
    "BaseTokenizer",
]


class BaseLemmatizer(metaclass=ABCMeta):
    """Abstract base class from which all Lemmatizer classes inherit.
    Descendant classes must implement a ``lemmatize(text)`` method that returns
    a list of ``(lemma, tag)`` tuples.

    .. versionadded:: 0.2.3 (``textblob_de``)

    """

    @abstractmethod
    def lemmatize(self, text: str) -> list[tuple[str, str]]:
        """Return a list of (lemma, tag) tuples."""
