# core_schema builders / to_json / from_json / sentinels are
# real in both; SchemaValidator construction differs (Rust
# engine in CPython, stub standalone), so that part prints the
# same line either way.
import pydantic_core
from pydantic_core import (
    PydanticUndefined,
    SchemaValidator,
    Some,
    core_schema,
    from_json,
    to_json,
    to_jsonable_python,
)

print("int schema", core_schema.int_schema(gt=0))
print("str schema", core_schema.str_schema())
print("list schema",
      core_schema.list_schema(core_schema.int_schema()))
print("dict schema", core_schema.dict_schema(
    core_schema.str_schema(), core_schema.int_schema()))
print("typed dict field",
      core_schema.typed_dict_field(core_schema.int_schema()))
print("with default", core_schema.with_default_schema(
    core_schema.int_schema(), default=3))
print("nullable", core_schema.nullable_schema(
    core_schema.str_schema()))
print("union", core_schema.union_schema(
    [core_schema.int_schema(), core_schema.str_schema()]))
print("arguments parameter",
      core_schema.arguments_parameter(
          "x", core_schema.int_schema()))
print("undefined", PydanticUndefined, bool(PydanticUndefined),
      PydanticUndefined is pydantic_core.PydanticUndefined)
print("some", Some(3), Some(3) == Some(3), Some(3) == Some(4))
print("to_json", to_json({"a": 1}))
print("from_json", from_json(b'{"a": 1}'))
print("jsonable", to_jsonable_python({"a": [1, 2]}))
if pydantic_core.__version__ == "0+pyaot":
    try:
        SchemaValidator(core_schema.int_schema())
        print("validator no error")
    except NotImplementedError as e:
        print("validator stub", "pyaot:" in str(e))
else:
    print("validator stub True")
