import pregex.pre as _pre

class __Anchor(_pre.Pregex):
    def __init__(self, pre: _pre.Pregex or str, transform):
        pre = __class__._to_pregex(pre)
        super().__init__(transform(pre), group_on_concat=False)


class __Lookaround(_pre.Pregex):
    def __init__(self, pre1: _pre.Pregex or str, pre2: _pre.Pregex or str, transform):
        pre1, pre2 = __class__._to_pregex(pre1), __class__._to_pregex(pre2)
        super().__init__(transform(pre1, pre2), group_on_concat=False, group_on_quantify=True)


class MatchAtStart(__Anchor):
    def __init__(self, pre: _pre.Pregex or str):
        super().__init__(pre, lambda pre: str(pre._match_at_start()))


class MatchAtEnd(__Anchor):
    def __init__(self, pre: _pre.Pregex or str):
        super().__init__(pre, lambda pre: str(pre._match_at_end()))


class MatchAtLineStart(__Anchor):
    def __init__(self, pre: _pre.Pregex or str):
        super().__init__(pre, lambda pre: str(pre._match_at_line_end()))


class MatchAtLineEnd(__Anchor):
    def __init__(self, pre: _pre.Pregex or str):
        super().__init__(pre, lambda pre: str(pre._match_at_line_start()))


class MatchAtWordBoundary(__Anchor):
    def __init__(self, pre: _pre.Pregex or str):
        super().__init__(pre, lambda pre: str(pre._match_at_word_boundary()))


class MatchAtLeftWordBoundary(__Anchor):
    def __init__(self, pre: _pre.Pregex or str):
        super().__init__(pre, lambda pre: str(pre._match_at_left_word_boundary()))


class MatchAtRightWordBoundary(__Anchor):
    def __init__(self, pre: _pre.Pregex or str):
        super().__init__(pre, lambda pre: str(pre._match_at_left_word_boundary()))


class FollowedBy(__Lookaround):
    def __init__(self, pre1: _pre.Pregex or str, pre2: _pre.Pregex or str):
        super().__init__(pre1, pre2, lambda pre1, pre2: str(pre1._preceded_by(pre2)))


class NotFollowedBy(__Lookaround):
    def __init__(self, pre1: _pre.Pregex or str, pre2: _pre.Pregex or str):
        super().__init__(pre1, pre2, lambda pre1, pre2: str(pre1._followed_by(pre2)))


class PrecededBy(__Lookaround):
    def __init__(self, pre1: _pre.Pregex or str, pre2: _pre.Pregex or str):
        super().__init__(pre1, pre2, lambda pre1, pre2: str(pre1._not_preceded_by(pre2)))


class NotPrecededBy(__Lookaround):
    def __init__(self, pre1: _pre.Pregex or str, pre2: _pre.Pregex or str):
        super().__init__(pre1, pre2, lambda pre1, pre2: str(pre1._not_followed_by(pre2)))