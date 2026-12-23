import sys

from .data import audit, fetch

if sys.argv[1:] == ["fetch"]:
    fetch()
elif sys.argv[1:] == ["audit"]:
    audit()
else:
    from pathlib import Path

    from .study import measured, offline
    from .synthetic import replay
    from .verify import verify

    Path("outputs").mkdir(exist_ok=True)
    match sys.argv[1:]:
        case ["study", "--external"]:
            from .external import screen

            screen()
        case ["study", "--lab"]:
            from .lab import study as lab_study

            lab_study()
        case ["study", "--kinetics"]:
            from .kinetics_study import compare

            compare()
        case ["verify"]:
            verify()
        case ["study", "--measured"]:
            measured()
        case ["study", "--offline"]:
            offline()
            replay().to_csv("outputs/synthetic-replay.csv", index=False)
        case ["report"] | ["reproduce"]:
            if sys.argv[1] == "reproduce":
                verify()
                offline()
                replay().to_csv("outputs/synthetic-replay.csv", index=False)
            from .brief import export

            export()
        case _:
            raise SystemExit(
                "Use fetch, audit, verify, study --offline, study --measured, study --external, study --lab, study --kinetics, report or reproduce. study --lab needs completed files in data/lab/incoming."
            )
