from typing import Dict, List, Union, Iterator, Optional, Tuple
import typing

Cookies = Dict[str, str]
Names = List[str]
U = Union[str, int]
It = Iterator[U]
Pair = Tuple[str, int]
Opt = Optional[str]
Builtin = dict[str, int]
print(Cookies, Names, U, It, Pair, Opt, Builtin)
print(typing.Dict[str, str], Dict)
