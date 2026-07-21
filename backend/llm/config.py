import os
from dotenv import load_dotenv

load_dotenv()


def get_coverage_target():
    return int(os.getenv("COVERAGE_TARGET_PERCENT", 80))


def get_max_iterations():
    return int(os.getenv("MAX_ITERATIONS", 5))

if __name__ == "__main__":

    print(get_coverage_target())
    print(get_max_iterations())