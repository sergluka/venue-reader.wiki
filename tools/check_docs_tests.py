"""Run Rust documentation checks against explicitly selected source checkouts."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from checkout_paths import Checkouts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("test", "clippy", "fmt"), default="test", nargs="?")
    parser.add_argument("--server", default=os.environ.get("VENUE_READER_DOC_SERVER"))
    parser.add_argument("--wiki", default=os.environ.get("VENUE_READER_DOC_WIKI"))
    arguments, cargo_arguments = parser.parse_known_args()
    if "--manifest-path" in cargo_arguments or any(
        argument.startswith("--manifest-path=") for argument in cargo_arguments
    ):
        parser.error("the runner selects the Cargo manifest")
    try:
        checkouts = Checkouts(Path(__file__).resolve().parents[1])
        wiki = checkouts.select("venue-reader.wiki", "tests/Cargo.toml", arguments.wiki)
        server = checkouts.select("venue-reader", "Cargo.toml", arguments.server)
        tests = wiki / "tests"
        manifest = (tests / "Cargo.toml").read_text()
        dependency = '{ path = "../../venue-reader" }'
        source = 'path = "documentation.rs"'
        if manifest.count(dependency) != 1 or manifest.count(source) != 1:
            raise ValueError("Unexpected documentation test manifest; update the runner")
        manifest = manifest.replace(dependency, "{ path = " + json.dumps(str(server)) + " }")
        manifest = manifest.replace(source, "path = " + json.dumps(str(tests / "documentation.rs")))
        environment = dict(os.environ)
        environment["VENUE_READER_DOC_WIKI"] = str(wiki)
        environment["VENUE_READER_DOC_SERVER"] = str(server)
        environment.setdefault("CARGO_TARGET_DIR", str(tests / "target"))
        with tempfile.TemporaryDirectory(prefix="venue-reader-doc-tests-") as temporary:
            temporary = Path(temporary)
            (temporary / "Cargo.toml").write_text(manifest)
            shutil.copyfile(tests / "Cargo.lock", temporary / "Cargo.lock")
            command = ["cargo", arguments.command, "--manifest-path", str(temporary / "Cargo.toml")]
            if arguments.command == "fmt":
                if "--check" not in cargo_arguments:
                    command.append("--check")
            else:
                if "--locked" not in cargo_arguments:
                    command.append("--locked")
                if arguments.command == "clippy":
                    if "--all-targets" not in cargo_arguments:
                        command.append("--all-targets")
                    if "--" not in cargo_arguments:
                        cargo_arguments.extend(["--", "-D", "warnings"])
            command.extend(cargo_arguments)
            return subprocess.run(command, cwd=wiki, env=environment, check=False).returncode
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"ERROR: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
