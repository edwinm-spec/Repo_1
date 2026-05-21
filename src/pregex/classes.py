
import re as _re
import pregex.pre as _pre
import pregex.tokens as _tokens
import pregex.exceptions as _exceptions
from string import whitespace as _whitespace


class __Class(_pre.Pregex):
    '''
    Any "Class" class must inherit from this class.

    This type of objects are used to  construct character classes. \
    For example, the "AnyLetter" class represents character class "[a-zA-Z]". \
    This modules contains a number of classes in order for various character \
    classes to be easily constructed.
    
    Besides these pre-defined character classes, one is also able to create their own \
    by combining other character classes together through the use of the overloaded Bitwise \
    OR operator "|". For instance, one can construct character class "[a-z0-9]" as such:
        - AnyLowercaseLetter() | AnyDigit()

    Furthermore, one is also able to negate character classes by using the overloaded \
    Bitwise NOT operator "~". For instance, one can construct character class "[^a-z]" \
    by negating "AnyLowercaseLetter()":
        - ~ AnyLowercaseLetter()
    '''
    
    # Map verbose patterns to their shorthand equivalents
    SHORTHAND_MAP = {
        "[0-9]": "\\d",
        "[^0-9]": "\\D",
        "[a-zA-Z0-9_]": "\\w",
        "[^a-zA-Z0-9_]": "\\W",
        "[ \t\n\r\f\v]": "\\s",
        "[^ \t\n\r\f\v]": "\\S"
    }
    
    def __init__(self, pattern: str, is_negated: bool) -> None:
        # Simplify pattern before passing it to the parent constructor
        simplified_pattern = self._simplify_pattern(pattern)
        
        super().__init__(
            simplified_pattern,
            group_on_concat=False, group_on_quantify=False)
        self._is_negated = is_negated
        self._verbose = pattern
    
    def _simplify_pattern(self, pattern: str) -> str:
        """
        Simplifies a pattern by converting verbose notation to shorthand when possible
        """
        # If pattern is a shorthand already (e.g. \d) or a dot (.), return it as is
        if pattern in [".", "\\d", "\\D", "\\w", "\\W", "\\s", "\\S"]:
            return pattern
            
        # If it's a single character class, try to convert it to shorthand
        shorthand = self.SHORTHAND_MAP.get(pattern, pattern)
        if shorthand != pattern:
            return shorthand
            
        # For single characters in brackets (e.g. [a]), simplify to just the character
        # But not for characters that need escaping
        if (len(pattern) == 3 and pattern.startswith('[') and pattern.endswith(']') and 
            pattern[1] not in "\\^-[].$*+?(){}|"):
            return pattern[1]
            
        # For escaped characters in brackets (e.g. [\+]), simplify to just the escaped character
        if (len(pattern) == 4 and pattern.startswith('[\\') and pattern.endswith(']') and 
            pattern[2] in "\\^-[].$*+?(){}|"):
            return f"\\{pattern[2]}"
            
        # Otherwise return as is
        return pattern

    def get_verbose_pattern(self) -> str:
        """
        Returns the verbose pattern representation regardless of simplified form
        """
        return self._verbose
        
    def __invert__(self) -> '__Class':
        """
        Negate the character class
        """
        # If it's Any(), return an empty pattern since ~Any() is an empty class
        if isinstance(self, Any):
            raise _exceptions.EmptyClassException(self, self)
            
        # Handle standard negation
        if self._verbose.startswith('[^'):
            # Already negated, so remove the ^ to get the positive form
            new_pattern = f"[{self._verbose[2:]}"
        elif self._verbose.startswith('['):
            # Add ^ to negate
            new_pattern = f"[^{self._verbose[1:]}"
        elif self._verbose == "\\d":
            # Create a new instance directly
            return self.__class__("\\D", True)
        elif self._verbose == "\\w":
            # Create a new instance directly
            return self.__class__("\\W", True)
        elif self._verbose == "\\s":
            # Create a new instance directly
            return self.__class__("\\S", True)
        elif self._verbose == ".":
            # Negation of Any() would be an empty set, which is not representable
            raise _exceptions.EmptyClassException(self, self)
        else:
            # For simple characters or escaped characters, wrap in [^...]
            new_pattern = f"[^{self._verbose}]"
            
        return self.__class__(new_pattern, not self._is_negated)
    
    def __or__(self, pre):
        """
        Union this character class with another
        """
        # Special case for Any
        if isinstance(pre, Any):
            return pre
            
        # Only allow combining with other character classes
        if not isinstance(pre, __Class):
            raise _exceptions.CannotBeUnionedException(pre, self, False)
        
        # Delegate to _perform_or implementation
        return self._perform_or(pre)
    
    def __ror__(self, pre):
        """
        Right-hand version of bitwise OR (__or__)
        """
        # Special case for Any
        if isinstance(pre, Any):
            return pre
            
        # Only allow combining with other character classes
        if not isinstance(pre, __Class):
            raise _exceptions.CannotBeUnionedException(pre, self, False)
        
        # Delegate to other object's __or__
        return pre.__or__(self)

    def _perform_or(self, pre: '__Class') -> '__Class':
        if self._is_negated != pre._is_negated:
            raise _exceptions.CannotBeUnionedException(self, pre, True)
        if isinstance(self, Any) or isinstance(pre, Any):
            return Any()

        ranges1, chars1 = self.__extract_classes(self._verbose)
        ranges2, chars2 = self.__extract_classes(pre._verbose)
        ranges, chars = ranges1.union(ranges2), chars1.union(chars2)

        return self.__class__(
            f"[{'^' if self._is_negated else ''}{''.join(self.__reduce(ranges, chars))}]",
            self._is_negated)

    def __sub__(self, pre):
        """
        Subtract a character class from this one
        """
        # Special case for Any
        if isinstance(pre, Any):
            raise _exceptions.EmptyClassException(self, pre)
            
        # Only allow subtracting other character classes
        if not isinstance(pre, __Class):
            raise _exceptions.CannotBeSubtractedException(self, pre, False)
        
        # Delegate to _perform_sub implementation
        return self._perform_sub(pre)

    def __rsub__(self, pre):
        """
        Right-hand version of subtraction (__sub__)
        """
        # Special case for Any
        if isinstance(pre, Any):
            return ~self
            
        # Only allow subtracting from other character classes
        if not isinstance(pre, __Class):
            raise _exceptions.CannotBeSubtractedException(pre, self, False)
        
        # Delegate to other object's __sub__
        return pre.__sub__(self)

    def _perform_sub(self, pre: '__Class') -> '__Class':
        if self._is_negated != pre._is_negated:
            raise _exceptions.CannotBeSubtractedException(self, pre, True)
        if isinstance(pre, Any):
            raise _exceptions.EmptyClassException(self, pre)
        if isinstance(self, Any):
            return ~ pre

        ranges1, chars1 = self.__extract_classes(self._verbose)
        ranges2, chars2 = self.__extract_classes(pre._verbose)

        # Subtract any ranges found in both pre2 and pre1 from pre1.
        def subtract_ranges(ranges1: set[str], ranges2: set[str]) -> tuple[set[str], set[str]]:
            '''
            Subtracts any range found within 'ranges2' from 'ranges1' and returns \
            the resulting ranges/characters in two seperate sets.

            NOTE: This method might produce characters, for example [A-Z] - [B-Z] \
                produces the character 'A'.
            '''

            ranges1 = [rng.split('-') for rng in ranges1]
            ranges2 = [rng.split('-') for rng in ranges2]

            i = 0
            while i < len(ranges1):
                start_1, end_1 = ranges1[i]
                for start_2, end_2 in ranges2:
                    if start_1 <= end_2 and end_1 >= start_2:
                        if start_1 == start_2 and end_1 == end_2:
                            ranges1.pop(i)
                            i -= 1
                            break
                        split_rng = list()
                        if start_1 <= start_2 and end_1 <= end_2:
                            split_rng.append((start_1, chr(ord(start_2) - 1)))
                        elif start_1 >= start_2 and end_1 >= end_2:
                            split_rng.append((chr(ord(end_2) + 1), end_1))
                        else:
                            split_rng.append((start_1, chr(ord(start_2) - 1)))
                            split_rng.append((chr(ord(end_2) + 1), end_1))
                        if len(split_rng) > 0:
                            ranges1.pop(i)
                            i -= 1
                            ranges1 = ranges1 + split_rng
                            break
                i += 1
                    
            ranges, chars = set(), set()
            for start, end in ranges1:
                if start == end:
                    chars.add(start)
                else:
                    ranges.add(f"{start}-{end}")
            
            return ranges, chars


        # Subtract chars2 from chars1.
        chars1 = chars1.difference(chars2)

        # Subtract ranges2 from ranges1.
        ranges1, reduced_chars = subtract_ranges(ranges1, ranges2)
        chars1 = chars1.union(reduced_chars)

        # Subtract any characters in chars2 from ranges1.
        ranges1, reduced_chars = subtract_ranges(ranges1, set(f"{c}-{c}" for c in chars2 if len(c) == 1))
        chars1 = chars1.union(reduced_chars)

        result = ranges1.union(chars1)

        if len(result) == 0:
            raise _exceptions.EmptyClassException(self, pre)

        return self.__class__(
            f"[{'^' if self._is_negated else ''}{''.join(result)}]",
            self._is_negated)

    def __extract_classes(self, pattern: str) -> tuple[set[str], set[str]]:
        '''
        Extracts all classes from the provided class pattern and returns them \
        separated into two different sets based on whether they constitute a range \
        or an individual character.
        '''

        def get_start_index(pattern: str):
            if pattern.startswith('[^'):
                return 2
            elif pattern.startswith('['):
                return 1
            return 0
        
        # Remove brackets etc from string.
        start_index = get_start_index(pattern)
        if start_index > 0:
            classes = pattern[start_index:-1]
        else:
            classes = pattern
        
        # Return classes as a string.
        return (self.__extract_ranges(classes), self.__extract_chars(classes))


    def __extract_ranges(self, classes: 'str') -> set[str]:
        '''
        Extracts all ranges from the provided character class pattern and returns \
        a set containing them.

        :param str classes: One or more string character class patterns.
        '''

        return set(_re.findall("[A-Za-z0-9]-[A-Za-z0-9]", classes, flags=_re.DOTALL))


    def __extract_chars(self, classes: str) -> set[str]:
        '''
        Extracts all individual characters from the provided character class pattern \
        and returns a set containing them.

        :param str classes: One or more string character class patterns.
        '''
        return set(_re.findall(r"(?<!\w\-)(?:\\-|\\?[^\-])(?!\-\w)", classes, flags=_re.DOTALL))
        

    def __reduce(self, ranges: set[str], chars: set[str]) -> set[str]:
        '''
        Removes any characters or any sub-ranges if those are already included
        within an other specified range, and returns the set of all remaining
        ranges/characters.

        :param set[str] ranges: A set containing all specified ranges.
        :param set[str] chars: A set containing all specified chars.
        '''

        def reduce_ranges(ranges: list[str]) -> set[str]:
            '''
            Removes any sub-ranges if they are already included within an other specified range,
            and returns the set of all remaining ranges.

            :param list[str] ranges: A list containing all specified ranges.
            '''
            if len(ranges) < 2:
                return set(ranges)
            
            ranges = [rng.split('-') for rng in ranges]

            i = 0
            while i < len(ranges):
                start_i, end_i = ranges[i]
                j = 0
                while j < len(ranges):
                    if i != j:
                        start_j, end_j = ranges[j]
                        if start_i <= start_j and ord(end_i) + 1 >= ord(start_j):
                            ranges[i] = start_i, max(end_i, end_j)
                            ranges.pop(j)
                            i = -1
                            break
                    j += 1
                i += 1

            return set(f"{rng[0]}-{rng[1]}" for rng in ranges)

        lower = list(filter(lambda e: e.islower(), ranges))
        upper = list(filter(lambda e: e.isupper(), ranges.difference(lower)))
        digit = list(ranges.difference(lower).difference(upper))

        ranges = reduce_ranges(lower) \
            .union(reduce_ranges(upper)) \
            .union(reduce_ranges(digit))

        def reduce_chars(ranges: list[str], chars: list[str]):
            '''
            Removes any characters if those are already included within an other specified range,
            and returns the set of all remaining characters.

            :param list[str] ranges: A list containing all specified ranges.
            :param list[str] chars: A list containing all specified chars.
            '''

            ranges = [rng.split('-') for rng in ranges]

            i = 0
            while i < len(chars):
                for j in range(len(ranges)):
                    start, end = ranges[j]
                    if len(chars[i]) > 1:
                        continue
                    if chars[i] >= start and chars[i] <= end:
                        chars.pop(i)
                        i = -1
                    elif ord(start) == ord(chars[i]) + 1:
                        ranges[j][0] = chars[i]
                        chars.pop(i)
                        i = -1
                    elif ord(end) == ord(chars[i]) - 1:
                        ranges[j][1] = chars[i]
                        chars.pop(i)
                        i = -1
                i += 1

            return set(f"{rng[0]}-{rng[1]}" for rng in ranges), set(chars)

        ranges, chars = reduce_chars(list(ranges), list(chars))

        return ranges.union(chars)


class Any(__Class):
    '''
    Matches any possible character, including the newline character. \
    In order to match every character except for the newline character, \
    one can use "~AnyFrom('\\n')" or "AnyButFrom('\\n')".
    '''

    def __init__(self) -> 'Any':
        '''
        Matches any possible character, including the newline character. \
        In order to match every character except for the newline character, \
        one can use "~AnyFrom('\\n')" or "AnyButFrom('\\n')".
        '''
        super().__init__('.', is_negated=False)
        
    def __or__(self, pre):
        """
        Any character class unioned with Any() is still Any()
        """
        # We don't need to check pre.__class__ here since Any is the universal set
        return self
    
    def __ror__(self, pre):
        """
        Any character class unioned with Any() is still Any()
        """
        # We don't need to check pre.__class__ here since Any is the universal set
        return self
        
    def __sub__(self, pre):
        """
        Subtract a character class from Any()
        """
        # Don't check issubclass here since we have circular imports
        # Just try to use the class and catch any exceptions
            
        # Any() - AnyDigit() should return \D, and so on
        if isinstance(pre, AnyDigit):
            return self.__class__.__base__("\\D", False)  # Use the parent class
        elif isinstance(pre, AnyWordChar):
            return self.__class__.__base__("\\W", False)  # Use the parent class
        elif isinstance(pre, AnyWhitespace):
            return self.__class__.__base__("\\S", False)  # Use the parent class
        
        # For other character classes, we need to negate them
        return ~pre


class AnyLetter(__Class):
    '''
    Matches any alphabetic character.
    '''

    def __init__(self) -> 'AnyLetter':
        '''
        Matches any alphabetic character.
        '''
        super().__init__('[a-zA-Z]', False)


class AnyButLetter(__Class):
    '''
    Matches any character except for alphabetic characters. \
    Equivalent to "~AnyLetter()".
    '''

    def __init__(self) -> 'AnyButLetter':
        '''
        Matches any character except for alphabetic characters. \
        Equivalent to "~AnyLetter()".
        '''
        super().__init__('[^a-zA-Z]', True)


class AnyLowercaseLetter(__Class):
    '''
    Matches any lowercase alphabetic character.
    '''

    def __init__(self) -> 'AnyLowercaseLetter':
        '''
        Matches any lowercase alphabetic character.
        '''
        super().__init__('[a-z]', False)



class AnyButLowercaseLetter(__Class):
    '''
    Matches any character except for lowercase alphabetic characters. \
    Equivalent to "~AnyLowercaseLetter()".
    '''

    def __init__(self) -> 'AnyButLowercaseLetter':
        '''
        Matches any character except for lowercase alphabetic characters. \
        Equivalent to "~AnyLowercaseLetter()".
        '''
        super().__init__('[^a-z]', True)

    
class AnyUppercaseLetter(__Class):
    '''
    Matches any uppercase alphabetic character.
    '''

    def __init__(self) -> 'AnyUppercaseLetter':
        '''
        Matches any uppercase alphabetic character.
        '''
        super().__init__('[A-Z]', False)


class AnyButUppercaseLetter(__Class):
    '''
    Matches any character except for uppercase alphabetic characters. \
    Equivalent to "~AnyUppercaseLetter()".
    '''

    def __init__(self) -> 'AnyButUppercaseLetter':
        '''
        Matches any character except for uppercase alphabetic characters. \
        Equivalent to "~AnyUppercaseLetter()".
        '''
        super().__init__('[^A-Z]', True)


class AnyDigit(__Class):
    '''
    Matches any numeric character.
    '''

    def __init__(self) -> 'AnyDigit':
        '''
        Matches any numeric character.
        '''
        super().__init__('\\d', False)

    def get_verbose_pattern(self) -> str:
        """
        Returns the verbose pattern for digit characters
        """
        return '[0-9]'


class AnyButDigit(__Class):
    '''
    Matches any character except for numeric characters. \
    Equivalent to "~AnyDigit()".
    '''

    def __init__(self) -> 'AnyButDigit':
        '''
        Matches any character except for numeric characters. \
        Equivalent to "~AnyDigit()".
        '''
        super().__init__('\\D', True)
        
    def get_verbose_pattern(self) -> str:
        """
        Returns the verbose pattern for non-digit characters
        """
        return '[^0-9]'


class AnyWordChar(__Class):
    '''
    Matches any alphanumeric character plus "_". \
    Equivalent to "AnyLetter() | AnyDigit() | AnyFrom('_')"
    '''

    def __init__(self) -> 'AnyWordChar':
        '''
        Matches any alphanumeric character plus "_". \
        Equivalent to "AnyLetter() | AnyDigit() | AnyFrom('_')"
        '''
        super().__init__('\\w', False)
        
    def get_verbose_pattern(self) -> str:
        """
        Returns the verbose pattern for word characters
        """
        return '[a-zA-Z0-9_]'


class AnyButWordChar(__Class):
    '''
    Matches any character except for alphanumeric characters plus "_". \
    Equivalent to "~AnyWordChar()".
    '''

    def __init__(self) -> 'AnyButWordChar':
        '''
        Matches any character except for alphanumeric characters plus "_".. \
        Equivalent to "~AnyWordChar()".
        '''
        super().__init__('\\W', True)
        
    def get_verbose_pattern(self) -> str:
        """
        Returns the verbose pattern for non-word characters
        """
        return '[^a-zA-Z0-9_]'


class AnyPunctuation(__Class):
    '''
    Matches any puncutation character.
    '''

    def __init__(self) -> 'AnyPunctuation':
        '''
        Matches any puncutation character.
        '''
        super().__init__('[\^\-\[\]!"#$%&\'()*+,./:;<=>?@_`{|}~\\\\]', False)


class AnyButPunctuation(__Class):
    '''
    Matches any character except for punctuation characters. \
    Equivalent to "~AnyPuncutation()".
    '''

    def __init__(self) -> 'AnyButPunctuation':
        '''
        Matches any character except for punctuation characters. \
        Equivalent to "~AnyPunctuation()".
        '''
        super().__init__('[^\^\-\[\]!"#$%&\'()*+,./:;<=>?@_`{|}~\\\\]', True)


class AnyWhitespace(__Class):
    '''
    Matches any whitespace character.
    '''

    def __init__(self) -> 'AnyWhitespace':
        '''
        Matches any whitespace character.
        '''
        # Use the standardized \s notation for whitespace
        super().__init__('\\s', False)

    def get_verbose_pattern(self) -> str:
        """
        Returns the verbose pattern for whitespace characters
        """
        return f'[ \\t\\n\\r\\f\\v]'


class AnyButWhitespace(__Class):
    '''
    Matches any character except for whitespace characters. \
    Equivalent to "~AnyWhitespace()".
    '''

    def __init__(self) -> 'AnyButWhitespace':
        '''
        Matches any character except for whitespace characters. \
        Equivalent to "~AnyWhitespace()".
        '''
        # Use the standardized \S notation for non-whitespace
        super().__init__('\\S', True)
        
    def get_verbose_pattern(self) -> str:
        """
        Returns the verbose pattern for non-whitespace characters
        """
        return f'[^ \\t\\n\\r\\f\\v]'


class AnyWithinRange(__Class):
    '''
    Matches any character within the provided range.

    :param str | int start: The first character within the range.
    :param str | int end: The last character within the range.
    '''

    def __init__(self, start: str or int, end: str or int) -> 'AnyWithinRange':
        '''
        Matches any character within the provided range.

        :param str | int start: The first character within the range.
        :param str | int end: The last character within the range.
        '''
        start, end = str(start), str(end)
        if start >= end or (not start.isalnum()) or (not end.isalnum()):
            raise _exceptions.InvalidRangeException(start, end)
        super().__init__(f"[{start}-{end}]", False)


class AnyButWithinRange(__Class):
    '''
    Matches any character except for all characters within the provided range. \
    Equivalent to "~AnyWithinRange()".

    :param str | int start: The first character within the range.
    :param str | int end: The last character within the range.
    '''

    def __init__(self, start: str or int, end: str or int) -> 'AnyButWithinRange':
        '''
        Matches any character except for all characters within the provided range. \
         Equivalent to "~AnyWithinRange()".

        :param str | int start: The first character within the range.
        :param str | int end: The last character within the range.
        '''
        start, end = str(start), str(end)
        if start >= end or (not start.isalnum()) or (not end.isalnum()):
            raise _exceptions.InvalidRangeException(start, end)
        super().__init__(f"[^{start}-{end}]", True)      


class AnyFrom(__Class):
    '''
    Matches any one of the provided characters.

    :param Pregex | str *chars: One or more characters to match from. Each character must be \
        a string of length one, provided either as is or wrapped within an instance of type \
        "Token".
    '''

    def __init__(self, *chars: str or _tokens.Token) -> 'AnyFrom':
        '''
        Matches any one of the provided characters.

        :param Pregex | str *chars: One or more characters to match from. Each character must be \
            a string of length one, provided either as is or wrapped within an instance of type \
            "Token".
        '''
        for c in chars:
            if not issubclass(c.__class__, (str, _tokens.Token)):
                raise _exceptions.NeitherStringNorTokenException()
            if len(str(c).replace("\\", "")) > 1:
                raise _exceptions.MultiCharTokenException(str(c))
        
        # Characters that need to be escaped inside character classes
        to_escape = {'\\', '^', '[', ']', '-', "'", '.', '+', '*', '?', '(', ')', '{', '}', '|'}
        
        processed_chars = []
        for c in set(chars):
            if isinstance(c, str):
                if c in to_escape:
                    processed_chars.append(f"\\{c}")
                else:
                    processed_chars.append(c)
            else:
                # Handle Token objects
                token_str = str(c)
                # Preserve escapes for tokens
                if token_str.startswith('\\'):
                    processed_chars.append(token_str)
                elif token_str in to_escape:
                    processed_chars.append(f"\\{token_str}")
                else:
                    processed_chars.append(token_str)
                    
        # Special case for single character - simplify [a] to just a
        if len(processed_chars) == 1 and processed_chars[0] not in to_escape:
            pattern = processed_chars[0]
        else:
            pattern = f"[{''.join(processed_chars)}]"
            
        super().__init__(pattern, False)
        
    def get_verbose_pattern(self) -> str:
        """Return the verbose pattern with characters in a character class"""
        # If it's already a character class, return as is
        if self._Pregex__pattern.startswith('[') and self._Pregex__pattern.endswith(']'):
            return self._Pregex__pattern
        # If it's a single character, wrap it in brackets
        if len(self._Pregex__pattern) == 1:
            return f"[{self._Pregex__pattern}]"
        # If it's an escaped character, put it in brackets
        if self._Pregex__pattern.startswith('\\'):
            return f"[{self._Pregex__pattern}]"
        return self._Pregex__pattern


class AnyButFrom(__Class):
    '''
    Matches any character except for the provided characters. \
    Equivalent to "~AnyFrom()".

    :param Pregex | str *chars: One or more characters to match from. Each character must be \
        a string of length one, provided either as is or wrapped within an instance of class \
        "Token".
    '''

    def __init__(self, *chars: str or _tokens.Token) -> 'AnyButFrom':
        '''
        Matches any character except for the provided characters. \
        Equivalent to "~AnyFrom()".

        :param Pregex | str *chars: One or more characters not to match from. Each character must be \
            a string of length one, provided either as is or wrapped within an instance of class \
            "Token".
        '''
        for c in chars:
            if not issubclass(c.__class__, (str, _tokens.Token)):
                raise _exceptions.NeitherStringNorTokenException()
            if len(str(c).replace("\\", "")) > 1:
                raise _exceptions.MultiCharTokenException(str(c))
        
        # Characters that need to be escaped inside character classes
        to_escape = {'\\', '^', '[', ']', '-', "'", '.', '+', '*', '?', '(', ')', '{', '}', '|'}
        
        processed_chars = []
        for c in set(chars):
            if isinstance(c, str):
                if c in to_escape:
                    processed_chars.append(f"\\{c}")
                else:
                    processed_chars.append(c)
            else:
                # Handle Token objects
                token_str = str(c)
                # Preserve escapes for tokens
                if token_str.startswith('\\'):
                    processed_chars.append(token_str)
                elif token_str in to_escape:
                    processed_chars.append(f"\\{token_str}")
                else:
                    processed_chars.append(token_str)
                    
        pattern = f"[^{''.join(processed_chars)}]"
        super().__init__(pattern, True)
        
    def get_verbose_pattern(self) -> str:
        """Return the verbose pattern"""
        return self._Pregex__pattern