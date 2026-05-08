from time_manager_lab2.domain.models import Approach
from time_manager_lab2.presentation.cli import run_single_parse


def main() -> None:
    run_single_parse(Approach.multiprocessing)


if __name__ == "__main__":
    main()
