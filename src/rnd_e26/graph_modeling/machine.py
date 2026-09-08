


from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .base_graph.node import Node
from .item import Item

# Directory containing the machine JSON data files.
_DATA_DIR = Path(__file__).resolve().parent.parent / "minecraft_data" / "ic2_machines"


class Recipe:
    """A single machine recipe (input → outputs).

    Attributes:
        input: The input Item required.
        outputs: List of output Items produced.
    """

    def __init__(self, inputs: list[Item], outputs: list[Item]) -> None:
        self.input = inputs
        self.outputs = outputs

    def __repr__(self) -> str:
        return f"Recipe({self.input} -> {self.outputs})"


class Machine(Node):
    """An IndustrialCraft 2 machine modeled as a graph Node.

    In addition to the base ``Node`` attributes (``id``, ``label``), a
    Machine carries all the data loaded from its JSON specification.

    Each factory classmethod auto-generates a unique id (e.g.
    ``"macerator_1"``, ``"macerator_2"``) unless an explicit *id* is
    provided.

    Attributes:
        recipes: List of ``Recipe`` objects.
        inventory: Dict describing available slots.
        raw: The full raw JSON dict (for any fields not surfaced above).
    """

    # Per-type instance counter for generating unique ids.
    _counters: dict[str, int] = {}

    def __init__(self, data: dict[str, Any], id: str | None = None) -> None:
        base_id = data["id"]

        if id is None:
            # Auto-generate a unique id: macerator_1, macerator_2, …
            Machine._counters[base_id] = Machine._counters.get(base_id, 0) + 1
            id = f"{base_id}_{Machine._counters[base_id]}"

        super().__init__(id=id, label=data["name"])

        self.inventory: dict[str, Any] = data.get("inventory", {})

        # Parse recipes
        self.recipes: list[Recipe] = []
        for r in data.get("primary_recipes", []):
            inps = [Item(r["input"]["item"], r["input"]["amount"])]
            outs = [Item(o["item"], o["amount"]) for o in r["output"]]
            self.recipes.append(Recipe(inps, outs))

        # Keep the full raw dict for any extra / machine-specific fields.
        self.raw: dict[str, Any] = data

    def __repr__(self) -> str:
        return f"Machine(id={self.id!r}, label={self.label!r})"

    # ------------------------------------------------------------------
    # Generic loader
    # ------------------------------------------------------------------

    @classmethod
    def _load(cls, filename: str, id: str | None = None) -> Machine:
        """Load a Machine from a JSON file in the data directory."""
        path = _DATA_DIR / filename
        with open(path) as f:
            return cls(json.load(f), id=id)

    # ------------------------------------------------------------------
    # Factory classmethods – one per machine JSON file
    # ------------------------------------------------------------------

    @classmethod
    def macerator(cls, id: str | None = None) -> Machine:
        """Create a Macerator machine."""
        return cls._load("ic2_machines_macerator.json", id)

    @classmethod
    def electric_furnace(cls, id: str | None = None) -> Machine:
        """Create an Electric Furnace machine."""
        return cls._load("ic2_machines_electric_furnace.json", id)

    @classmethod
    def compressor(cls, id: str | None = None) -> Machine:
        """Create a Compressor machine."""
        return cls._load("ic2_machines_compressor.json", id)

    @classmethod
    def extractor(cls, id: str | None = None) -> Machine:
        """Create an Extractor machine."""
        return cls._load("ic2_machines_extractor.json", id)

    @classmethod
    def induction_furnace(cls, id: str | None = None) -> Machine:
        """Create an Induction Furnace machine."""
        return cls._load("ic2_machines_induction_furnace.json", id)

    @classmethod
    def mass_fabricator(cls, id: str | None = None) -> Machine:
        """Create a Mass Fabricator machine."""
        return cls._load("ic2_machines_mass_fabricator.json", id)

    @classmethod
    def recycler(cls, id: str | None = None) -> Machine:
        """Create a Recycler machine."""
        return cls._load("ic2_machines_recycler.json", id)