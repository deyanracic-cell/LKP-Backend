from enum import Enum


class TypeChangeEnum(str, Enum):
    """Enumeration of price change types for applications.

    Values align with external API contract and serialize as strings.
    """

    increase = "increase"
    decrease = "decrease"
