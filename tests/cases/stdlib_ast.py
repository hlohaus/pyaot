import ast

src = (
    "import os\n"
    "\n"
    "class C(Base):\n"
    "    def m(self, x=1):\n"
    "        return [i * i for i in range(x) if i % 2]\n"
    "\n"
    "def f(a, *args, k=2, **kw):\n"
    "    total = a + k\n"
    "    return f'total={total!r:>4}'\n"
)
tree = ast.parse(src)
print(ast.dump(tree))
print(ast.dump(ast.parse("x = 1 + 2"), include_attributes=True))
print([type(n).__name__ for n in ast.walk(tree)][:12])
print(ast.literal_eval("{'a': [1, 2.5, (3,)], 'b': -4}"))
print(ast.literal_eval("[1, 'two', None, True]"))
print(ast.get_docstring(ast.parse('"""Doc.\n\n    Body.\n    """\nx = 1')))
print(ast.get_source_segment(src, tree.body[2].body[1]))
print(ast.unparse(ast.parse("x=1+2*3\ny=[i for i in range(3)]")))
print(ast.unparse(tree))


class Names(ast.NodeVisitor):
    def __init__(self):
        self.names = []

    def visit_Name(self, node):
        self.names.append(node.id)
        self.generic_visit(node)


visitor = Names()
visitor.visit(tree)
print(visitor.names)


class Rename(ast.NodeTransformer):
    def visit_Name(self, node):
        if node.id == "total":
            node.id = "sum_"
        return node


print(ast.dump(Rename().visit(ast.parse("total = total + 1"))))
match_tree = ast.parse(
    "match x:\n"
    "    case [1, *rest]:\n"
    "        pass\n"
    "    case {'k': v} if v:\n"
    "        pass\n"
    "    case _:\n"
        "        pass\n")
print(ast.dump(match_tree))
print(ast.dump(ast.parse("async def f():\n    await g()\n")))
print(ast.dump(ast.parse("x: list[int] = []")))
try:
    ast.parse("def broken(:\n")
except SyntaxError as err:
    print("SyntaxError", err.lineno)
node = ast.parse("x + 1", mode="eval")
print(ast.dump(node))
print(isinstance(tree, ast.Module), isinstance(tree.body[1], ast.ClassDef))
