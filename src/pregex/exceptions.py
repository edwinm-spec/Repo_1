class NeitherStringNorPregexException(Exception):
    def __init__(self):
        super().__init__("The argument that was provided is neither a string nor a subtype of \"Pregex\".")


class NeitherStringNorTokenException(Exception):
    def __init__(self):
        super().__init__("At least one of the provided arguments is neither a string nor a token.")


class NonStringArgumentException(Exception):
    def __init__(self):
        super().__init__("The argument that was provided is not a string.")


class MultiCharTokenException(Exception):
    def __init__(self, token: str):
        super().__init__(f"Token \"{token}\" must be composed from a single character.")


class NegativeArgumentException(Exception):
    def __init__(self, n: int):
        super().__init__(f"Argument of value \"{n}\" is less than or equal to zero.")


class NonPositiveArgumentException(Exception):
    def __init__(self, n: int):
        super().__init__(f"Argument of value \"{n}\" is less than zero.")


class MinGreaterThanMaxException(Exception):
    def __init__(self, min: int, max: int):
        super().__init__(f"Minimum value \"{min}\" is greater than or equal to maximum value \"{max}\.")


class LessThanTwoArgumentsException(Exception):
    def __init__(self):
        super().__init__("This constructor requires at least three arguments.")


class InvalidCapturingGroupNameException(Exception):
    def __init__(self, name: str):
        super().__init__(f"Name \"{name}\" is not valid. A capturing group's " +
        "name must be an alphabetic sequence that starts with a non-digit.")


class NonIntegerArgumentException(Exception):
    def __init__(self, arg):
        super().__init__(f"Argument \"{arg}\" is not a valid integer.")


class CannotBeNegatedException(Exception):
    def __init__(self):
        super().__init__(f"Class \"Any\" cannot be negated or quantified.")


class CannotBeUnionedException(Exception):
    def __init__(self, pre1, pre2, are_both_classes: bool):
        m = f"Classes and negated classes cannot be unioned or combined." if are_both_classes \
            else f"Objects of type {type(pre1)} and {type(pre2)} cannot be operated on."
        super().__init__(m)


class CannotBeSubtractedException(Exception):
    def __init__(self, pre1, pre2, are_both_classes: bool):
        m = f"Classes and negated classes cannot be subtracted or added from one another" if are_both_classes \
            else f"Objects of type {type(pre1)} and {type(pre2)} cannot be subtracted or divided from one another."
        super().__init__(m)


class EmptyClassException(Exception):
    def __init__(self, pre1, pre2):
        m = f"Cannot subtract or remove class \"{pre2}\" from class \"{pre1}\"" \
            " as this results into an empty or invalid class."
        super().__init__(m)


class InvalidRangeException(Exception):
    def __init__(self, start, end):
        super().__init__(f"\"[{start}-{end}]\" is not a valid range or interval.")


class NotQuantifiableException(Exception):
    def __init__(self, pre):
        super().__init__(f"Instance of type {type(pre)} is not quantifiable or repeatable.")