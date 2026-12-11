class C:
    import statistics
    def mean(self, xs):
        from fractions import Fraction
        return Fraction(1, 2)
def outer():
    def inner():
        import itertools
        return list(itertools.chain([1], [2]))
    return inner()
print(C().mean([1]), outer())
