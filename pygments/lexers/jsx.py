"""
    pygments.lexers.jsx
    ~~~~~~~~~~~~~~~~~~~

    Lexers for JSX (React) and TSX (TypeScript flavor).

    :copyright: Copyright 2006-present by the Pygments team, see AUTHORS.
    :license: BSD, see LICENSE for details.
"""

import re

from pygments.lexer import bygroups, default, include, inherit
from pygments.lexers.javascript import JavascriptLexer, TypeScriptLexer
from pygments.token import Name, Operator, Punctuation, String, Text, \
    Whitespace

__all__ = ['JsxLexer', 'TsxLexer']

_JSX_RULES = {
    "jsx": [
        (r"</?>", Punctuation),  # JSXFragment <>|</>
        (r"(<)(\w+)(\.?)", bygroups(Punctuation, Name.Tag, Punctuation), "tag"),
        (
            r"(</)(\w+)(>)",
            bygroups(Punctuation, Name.Tag, Punctuation),
        ),
        (
            r"(</)(\w+)",
            bygroups(Punctuation, Name.Tag),
            "fragment",
        ),  # Same for React.Context
    ],
    "tag": [
        (r"\s+", Whitespace),
        (r"([\w-]+)(\s*)(=)(\s*)", bygroups(Name.Attribute, Whitespace, Operator, Whitespace), "attr"),
        (r"[{}]+", Punctuation),
        (r"[\w\.]+", Name.Attribute),
        (r"(/?)(\s*)(>)", bygroups(Punctuation, Text, Punctuation), "#pop"),
    ],
    "fragment": [
        (r"(.)(\w+)", bygroups(Punctuation, Name.Attribute)),
        (r"(>)", bygroups(Punctuation), "#pop"),
    ],
    "attr": [
        (r"\{", Punctuation, "expression"),
        (r'".*?"', String, "#pop"),
        (r"'.*?'", String, "#pop"),
        default("#pop"),
    ],
    "expression": [
        (r"\{", Punctuation, "#push"),
        (r"\}", Punctuation, "#pop"),
        include("root"),
    ],
}


class JsxLexer(JavascriptLexer):
    """For JavaScript Syntax Extension (JSX).
    """

    name = "JSX"
    aliases = ["jsx", "react"]
    filenames = ["*.jsx", "*.react"]
    mimetypes = ["text/jsx", "text/typescript-jsx"]
    url = "https://facebook.github.io/jsx/"
    version_added = '2.17'

    flags = re.MULTILINE | re.DOTALL

    # Use same tokens as `JavascriptLexer`, but with tags and attributes support
    tokens = {
        "root": [
            include("jsx"),
            inherit,
            (r"'", Text),
        ],
    **_JSX_RULES}


class TsxLexer(TypeScriptLexer):
    """For TypeScript with embedded JSX
    """

    name = "TSX"
    aliases = ["tsx"]
    filenames = ["*.tsx"]
    mimetypes = ["text/typescript-tsx"]
    url = "https://www.typescriptlang.org/docs/handbook/jsx.html"
    version_added = '2.19'

    flags = re.MULTILINE | re.DOTALL

    # In type arguments, a ``>`` ends an argument list unless it is part of an
    # arrow; lists can be nested two levels deep.
    _type_args = r"(?:[^<>=]|=>|=(?!>))*"
    for _ in range(2):
        _type_args = rf"(?:[^<>=]|=>|=(?!>)|<{_type_args}>)*"

    # Use same tokens as `TypescriptLexer`, but with tags and attributes support
    tokens = {
        "root": [
            # A ``<`` right after a name opens type arguments, not a tag, if
            # the matching ``>`` is followed by what can follow a type.  Text
            # can touch a tag too, as in ``one<br/>two`` or ``a<b>c</b>``:
            # leave out tags that close themselves, have attributes, or have a
            # lowercase name other than a predefined type.  Predefined types:
            # https://www.typescriptlang.org/docs/handbook/2/everyday-types.html
            (
                (r"(?<=[\w$])<(?=\w)"
                 r"(?!(?!(?:any|bigint|boolean|never|null|number|object|string|"
                 r"symbol|undefined|unknown|void)>)[a-z][\w.-]*>"
                 r"|[\w.-]+\s+[\w-]+=[\"'{]"
                 r"|[^<>]*/>)"
                 rf"(?={_type_args}>"
                 r"[ \t]*(?:[](){}\[.,;:=|&?>`]|$|(?:as|extends|implements|is|satisfies)\b))"),
                Operator,
                "slashstartsregex",
            ),
            # Type parameters of an arrow function in a .tsx file need a comma or
            # a constraint, which no tag has there: ``<T,>(x: T) => x``
            (r"<(?=\w+(?:\s*,|\s+extends\b))", Operator, "slashstartsregex"),
            include("jsx"),
            inherit,
            (r"'", Text),
        ],
    **_JSX_RULES}
