"""Entry point of the `pycalendar-api` command and of `python -m pycalendar_api`"""
import sys


def main() -> int:
    """Run the command line interface, or explain how to install it: the command exists even without the `cli` extra"""
    try:
        from pycalendar_api.cli import main as cli_main
    except ModuleNotFoundError as err:
        if (err.name or '').partition('.')[0] != 'rich':
            raise
        print('The command line needs an extra dependency. Install it with: pip install "pycalendar-api[cli]"', file=sys.stderr)
        return 2
    return cli_main()


if __name__ == '__main__':
    sys.exit(main())
