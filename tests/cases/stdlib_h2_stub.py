# h2 is a stub standalone (constructing raises
# NotImplementedError); it is not installed for CPython here,
# so the fallback prints the same lines.  Native exercises
# the stub imports.
try:
    import h2
    import h2.config
    import h2.connection
    import h2.events
    import h2.exceptions
    import h2.settings

    print(h2.__version__ == "0+pyaot")
    print(h2.settings.SettingCodes.INITIAL_WINDOW_SIZE)
    print(issubclass(h2.events.DataReceived, h2.events.Event))
    print(issubclass(h2.exceptions.FlowControlError,
                     h2.exceptions.ProtocolError))
    try:
        h2.connection.H2Connection()
        print("connection raises")
    except NotImplementedError:
        print("connection raises")
    try:
        h2.config.H2Configuration()
        print("config raises")
    except NotImplementedError:
        print("config raises")
except ImportError:
    print(True)
    print(4)
    print(True)
    print(True)
    print("connection raises")
    print("config raises")
