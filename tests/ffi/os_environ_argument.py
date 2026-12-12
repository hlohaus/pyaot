import os


def read_env(env: dict):
    return env.get("PYAOT_TEST_ENV_ARGUMENT", "missing")


print(read_env(os.environ))
