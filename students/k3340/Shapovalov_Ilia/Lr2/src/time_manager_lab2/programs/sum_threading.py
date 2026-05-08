from time_manager_lab2.domain.models import Approach
from time_manager_lab2.presentation.cli import run_single_sum


def main() -> None:
    run_single_sum(Approach.threading)


if __name__ == "__main__":
    main()
