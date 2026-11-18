"""Select documentation inputs from a feature workspace or adjacent checkouts."""

import os
import subprocess
from pathlib import Path


class Checkouts:
    def __init__(self, owner):
        self.owner = Path(owner).resolve()
        result = subprocess.run(
            ["git", "-C", str(self.owner), "rev-parse", "--path-format=absolute",
             "--git-common-dir"],
            check=True, capture_output=True, text=True,
        )
        primary = Path(result.stdout.strip()).parent
        self.permanent = primary.parent
        self.feature = None
        if self.permanent.name == "repos":
            workspaces = self.permanent.parent / "workspaces"
            for context in (Path.cwd().resolve(), self.owner):
                try:
                    relative = context.relative_to(workspaces)
                except ValueError:
                    continue
                if relative.parts:
                    self.feature = workspaces / relative.parts[0]
                    break
        else:
            self.feature = self.owner.parent

    def select(self, name, marker, override=None):
        if override:
            selected = Path(override).expanduser().absolute()
        elif self.feature and os.path.lexists(self.feature / name):
            selected = self.feature / name
        else:
            selected = self.permanent / name
        if not (selected / marker).is_file():
            raise ValueError(f"Invalid {name} checkout: {selected} (missing {marker})")
        selected = selected.resolve()
        print(f"Documentation {name}: {selected}", flush=True)
        return selected
