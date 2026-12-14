from optparse import OptionParser, OptionGroup

parser = OptionParser(usage="usage: %prog [options] arg",
                      version="%prog 1.0", prog="tool")
parser.add_option("-v", "--verbose", action="store_true",
                  dest="verbose", default=False, help="be loud")
parser.add_option("-o", "--output", dest="output",
                  metavar="FILE", help="write to FILE")
parser.add_option("-n", "--count", type="int", default=1)
parser.add_option("--mode", type="choice", choices=["a", "b"],
                  default="a")
parser.add_option("--tag", action="append", dest="tags",
                  default=[])
group = OptionGroup(parser, "Extra")
group.add_option("--level", type="float", default=0.5)
parser.add_option_group(group)
opts, args = parser.parse_args(
    ["-v", "-oout.txt", "--count=3", "--tag=x", "--tag", "y",
     "--level", "2.5", "pos"])
print(opts.verbose, opts.output, opts.count, opts.mode,
      opts.tags, opts.level, args)
print(parser.format_help())
opts2, args2 = parser.parse_args(["--verb", "--", "-v"])
print(opts2.verbose, args2)
try:
    parser.parse_args(["--mode", "z"])
except SystemExit as err:
    print("exit", err.args[0])
