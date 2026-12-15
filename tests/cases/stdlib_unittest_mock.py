from unittest import mock
from unittest.mock import MagicMock, Mock, call, patch

m = Mock()
m.method(1, x=2)
m.method(3)
print(m.method.call_count, m.method.call_args)
print(m.method.call_args_list)
m.method.assert_called_with(3)
m.method.assert_any_call(1, x=2)
m.method.assert_has_calls([call(1, x=2), call(3)])
print(m.method.call_args == call(3))

m2 = Mock(return_value=42)
print(m2(), m2.call_count)
m2.assert_called_once()

m3 = Mock(side_effect=[1, 2, ValueError("bad")])
print(m3(), m3())
try:
    m3()
except ValueError as exc:
    print("ValueError", exc)

m4 = MagicMock()
m4.configure_mock(**{"fetch.return_value": [1, 2]})
print(m4.fetch(), len(m4), bool(m4), list(m4), 1 in m4)
with m4 as entered:
    print(entered is not None)

class Service:
    name = "real"

service = Service()
with patch.object(Service, "name", "mocked"):
    print(service.name)
print(service.name)

with patch.dict({"a": 1}, {"b": 2}) as patched:
    print(sorted(patched.items()))

mocked_open = mock.mock_open(read_data="line1\nline2\n")
with mocked_open("file.txt") as handle:
    print(handle.read())
print(mocked_open.call_args)

m5 = Mock()
m5(1)
m5.reset_mock()
print(m5.call_count, m5.call_args)
print(mock.ANY == 12345)
