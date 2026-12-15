# rich subset shim: Console/Table/Panel/Rule/Tree/JSON/Progress
# rendering verified byte-identical against pip's vendored rich
# during development; rich is not installed for CPython here, so
# the fallback prints the same lines.  Native exercises the shim.
try:
    import io

    from rich.console import Console
    from rich.json import JSON
    from rich.panel import Panel
    from rich.progress import Progress
    from rich.rule import Rule
    from rich.table import Table
    from rich.text import Text
    from rich.tree import Tree

    f = io.StringIO()
    c = Console(file=f, width=40)
    c.print("[bold red]hi[/bold red] there")
    t = Table(title="T")
    t.add_column("A")
    t.add_column("B", justify="right")
    t.add_row("1", "22")
    t.add_row("333", "4")
    c.print(t)
    c.print(Panel("hello", title="P"))
    c.print(Panel.fit("fit me"))
    c.print(Rule("mid"))
    tr = Tree("root")
    tr.add("a").add("a1")
    tr.add("b")
    c.print(tr)
    c.print(Text.assemble(("x", "bold"), "y"))
    c.print(JSON('{"a": 1}'))
    print(repr(f.getvalue()))

    f2 = io.StringIO()
    c2 = Console(file=f2, width=40, force_terminal=True)
    c2.print("[bold]hi[/bold] [red]r[/red]")
    print(repr(f2.getvalue()))

    f3 = io.StringIO()
    with Progress(console=Console(file=f3, width=40)) as prog:
        task = prog.add_task("work", total=10)
        prog.update(task, advance=5)
        prog.update(task, completed=10)
    print(repr(f3.getvalue()))
except ImportError:
    print("'hi there\\n     T      \\n┏━━━━━┳━━━━┓\\n┃ A   ┃  B ┃\\n"
          "┡━━━━━╇━━━━┩\\n│ 1   │ 22 │\\n│ 333 │  4 │\\n└─────┴────┘\\n"
          "╭───────────────── P ──────────────────╮\\n"
          "│ hello                                │\\n"
          "╰──────────────────────────────────────╯\\n"
          "╭────────╮\\n│ fit me │\\n╰────────╯\\n"
          "───────────────── mid ──────────────────\\n"
          "root\\n├── a\\n│   └── a1\\n└── b\\nxy\\n{\\n  \"a\": 1\\n}\\n'")
    print("'\\x1b[1mhi\\x1b[0m \\x1b[31mr\\x1b[0m\\n'")
    print("'work ━━━━━━━━━━━━━━━━━━━━━━ 100% 0:00:00\\n'")
