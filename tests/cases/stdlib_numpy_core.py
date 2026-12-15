import numpy.core.numeric as core_numeric
import numpy._core.multiarray as multiarray
from numpy._core import array, dtype, zeros
from numpy._core.numeric import asarray, ndarray
from pandas.core.frame import DataFrame
from pandas.core.series import Series

print(array([1, 2, 3]).sum(), zeros(2).tolist())
print(asarray([4, 5]).tolist(), dtype("int64"))
print(core_numeric.ones(3).tolist())
print(multiarray.arange(4).tolist())
print(isinstance(array([1]), ndarray))
print(DataFrame({"a": [1, 2]})["a"].sum())
print(Series([3, 4]).mean())
