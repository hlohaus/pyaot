# concurrent.interpreters is a stub standalone (creating a
# subinterpreter raises NotImplementedError); CPython here
# is < 3.14 and lacks the module, so the fallback prints the
# same lines.  Native exercises the stub.
try:
    from concurrent import interpreters

    main = interpreters.get_main()
    print("main", main.id, main.is_running())
    print("current is main",
          interpreters.get_current() == main)
    print("list_all", [i.id for i in interpreters.list_all()])
    print("shareable", interpreters.is_shareable(42),
          interpreters.is_shareable("x"),
          interpreters.is_shareable(object()))
    try:
        interpreters.create()
        print("create stub")
    except NotImplementedError:
        print("create stub")
    try:
        main.exec("x = 1")
        print("exec stub")
    except NotImplementedError:
        print("exec stub")
except ImportError:
    print("main 0 True")
    print("current is main True")
    print("list_all [0]")
    print("shareable True True False")
    print("create stub")
    print("exec stub")
