import argparse
from database.initialize_db import initialize

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--init-db", action="store_true")
    args = parser.parse_args()
    if args.init_db:
        print(f"Database ready: {initialize()}")
    else:
        parser.print_help()
