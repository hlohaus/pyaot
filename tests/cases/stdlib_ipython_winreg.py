# IPython stub (get_ipython() is None standalone, display prints)
# and winreg stub (real constants, operations raise).  Neither is
# available for CPython here (winreg is Windows-only), so the
# fallback prints the same lines.  Native exercises the shims.
try:
    import winreg
    from IPython import get_ipython
    from IPython.display import HTML, display

    print("shell", get_ipython())
    display(HTML("<b>hi</b>"))
    display({"a": 1})
    print(winreg.HKEY_LOCAL_MACHINE, winreg.KEY_READ, winreg.REG_SZ)
    for make in [lambda: winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                        "Software"),
                 lambda: winreg.QueryValueEx(None, "x"),
                 lambda: winreg.CreateKey(None, "x")]:
        try:
            make()
            print("no error")
        except NotImplementedError as e:
            print("NotImplementedError", "winreg" in str(e))
except ImportError:
    print("shell None")
    print("<b>hi</b>")
    print("{'a': 1}")
    print(2147483650, 131097, 1)
    for _i in range(3):
        print("NotImplementedError True")
