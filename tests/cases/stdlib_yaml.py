"""yaml.safe_load() of configuration files, against PyYAML."""
import io
import yaml

TEXTS = [
    'models:\n  - name: "my-gpt4"\n    providers:\n      - provider: "OpenaiAccount"\n        model: "gpt-4o"\n        condition: "balance > 0 or error_count < 3"\n      - provider: PollinationsAI   # fallback\n        model: openai-large\n  - name: fast\n    providers:\n    - {provider: Gemini, model: gemini-pro}\nmodel_aliases: {gpt-4: my-gpt4, "x": \'y\'}\nclaude_code:\n  fable: a\n',
    'a: |\n  one\n    two\n\n  three\nb: >-\n  folded\n  text\n\n  para\n    more\n  end\nc: |+\n  keep\n\nd: 1\n',
    '- - 1\n  - 2\n- a: 1\n  b: [x, y,\n      z]\n-\n  - q\n- ~\n',
    'base: &b {x: 1, y: 2}\nother:\n  <<: *b\n  y: 3\nlist: &l\n- 1\n- 2\nagain: *l\n',
    'text: this is\n  a longer\n  plain text\n\n  with break\nquoted: "a\\tb \\u00e4 \\\n  joined\n  line"\nsingle: \'it\'\'s\n  fine\'\n',
    'nums: [0, 1, -5, +3, 0o7, 017, 0b101, 0xFF, 1_000, 1.5, 1., .5, 1e3, 1.0e+3, 1.5e-3, .inf, -.INF, 190:20:30, 1.2.3, 08, 1:99]\nwords: [yes, No, ON, off, y, n, null, Null, "", \'\', none, true, "true"]\n',
    'url: http://x.y/z?a=b#c\ntime: a:b\nneg: -x\nq: "a: b"\n',
    '---\na: 1\n...\n',
    'a: b: c\n',
    'a: "x\n',
    'a:\n\tb: 1\n',
    '# only a comment\n',
    '\n',
    'a: [1, 2\nb: 3\n',
    'a: @x\n',
    'a: |2\n    x\n   y\nb: z\n',
    'a: {b: , c, "d":1, e: {}}\nb: [a: 1, b, {c: d}]\n\n',
]


def main() -> None:
    for text in TEXTS:
        try:
            print(yaml.safe_load(text))
        except yaml.YAMLError as error:
            print("YAMLError", isinstance(error, yaml.MarkedYAMLError))
    print(yaml.safe_load(io.StringIO("a: [1, 2]")), yaml.safe_load(b"b: \xc3\xa4"), yaml.load("c: 1", Loader=yaml.SafeLoader))
    data = yaml.safe_load(TEXTS[0])
    for entry in data.get("models") or []:
        for provider in entry["providers"]:
            print(entry["name"], provider["provider"], provider.get("model"), provider.get("condition"))


main()
