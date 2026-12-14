import pkg
import pkg.debug


def banner():
    return "v-" + str(pkg.version.utils.current) + " " + str(pkg.debug.flag)
