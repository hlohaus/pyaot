import io
import token
import tokenize

src = "x = 1  # hi\n\ndef f(a):\n    return f'v={a!r}' + 's'\n"
for tok in tokenize.generate_tokens(io.StringIO(src).readline):
    print(tok.type, token.tok_name[tok.type],
          tok.string.replace(chr(10), '<NL>'),
          tok.start, tok.end)
toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
print(tokenize.untokenize(toks) == src)
print(toks[0].exact_type, token.EXACT_TOKEN_TYPES["=="])
for tok in tokenize.tokenize(io.BytesIO(b"x = 1\n").readline):
    print(tok.type, repr(tok.string))
print(token.ISTERMINAL(token.NAME), token.ISNONTERMINAL(300))
