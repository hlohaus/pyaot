# Serving launcher for the compiled API entry: exactly ONE uvicorn
# worker. Providers are network-bound, so extra workers only
# multiply the import cost and memory (each worker is a fresh
# interpreter process re-importing g4f + the slim stack); one
# worker + async concurrency is the measured best configuration.
# Not run by the offline smoke tests (construction only there).
import uvicorn

from g4f.api import create_app

WORKERS = 1


def main() -> None:
    uvicorn.run(create_app(), host="0.0.0.0", port=1337, workers=WORKERS)


if __name__ == "__main__":
    main()
