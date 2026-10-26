from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Tuple

from resources.config import DETERMINISTIC_TIME
from .base.node import Node
from .item import Item
from .item_slot import ItemSlot
from .metric_mixin import MetricMixin

# Directory containing the machine JSON data files.
_resource_path = "resources/" + "deterministic_time" if DETERMINISTIC_TIME else "nondeterministic_time"
_DATA_DIR = Path(__file__).resolve().parents[2] / _resource_path


class Recipe:
    """A single machine recipe (inputs → outputs).

    Attributes:
        input: List of input Items required.
        inputs: List of input Items required (alias for input).
        outputs: List of output Items produced.
    """

    def __init__(self, inputs: list[Item], outputs: list[Item], id: str = "", machine: str | None = None) -> None:
        self.input = inputs
        self.outputs = outputs
        self.id = id
        self.machine = machine

    def __repr__(self) -> str:
        return f"Recipe({self.input} -> {self.outputs})"


class Machine(Node, MetricMixin):
    """An IndustrialCraft 2 machine modeled as a graph Node.

    In addition to the base ``Node`` attributes (``id``, ``label``), a
    Machine carries all the data loaded from its JSON specification.

    Each factory classmethod auto-generates a unique id (e.g.
    ``"macerator_1"``, ``"macerator_2"``) unless an explicit *id* is
    provided.

    Attributes:
        duration_ticks: Ticks required to process one recipe.
        recipes: List of ``Recipe`` objects.
        inventory: Dict describing available slots.
        input_buffer: Items waiting to be processed.
        output_buffer: Processed items waiting to be transported.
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

        # Deterministic duration
        self.duration_ticks: int = data.get("base_specs", {}).get("duration_ticks", 200)

        # Non-deterministic duration
        self.mean: int = data.get("base_specs", {}).get("mean_duration_ticks", 200)
        self.variance: float = data.get("base_specs", {}).get("variance_duration", 2)

        self.inventory: dict[str, Any] = data.get("inventory", {})
        self.num_input_slots: int = self.inventory.get("input_slots", 1)
        self.num_output_slots: int = self.inventory.get("output_slots", 1)

        # Inventory slots as ItemSlot instances
        self.input_slots: list[ItemSlot] = [ItemSlot() for _ in range(self.num_input_slots)]
        self.output_slots: list[ItemSlot] = [ItemSlot() for _ in range(self.num_output_slots)]

        # Parse recipes
        self.recipes: list[Recipe] = [
            Recipe(
                [Item(i["item"], i["amount"]) for i in r["input"]],
                [Item(o["item"], o["amount"]) for o in r["output"]],
                machine=data["id"]
            )
            for r in data.get("primary_recipes", [])
        ]

        # Keep the full raw dict for any extra / machine-specific fields.
        self.raw: dict[str, Any] = data

        # Simulation state
        self._processing_ticks_remaining: int = 0
        self._current_recipe: Recipe | None = None

    @property
    def input_buffer(self) -> list[Item]:
        """All non-empty Item stacks in input slots."""
        return [slot.item for slot in self.input_slots if not slot.is_empty and slot.item is not None]

    @property
    def output_buffer(self) -> list[Item]:
        """All non-empty Item stacks in output slots."""
        return [slot.item for slot in self.output_slots if not slot.is_empty and slot.item is not None]

    @property
    def get_duration(self, as_dist: str = "gamma") -> Tuple[float, float]:
        """Return the duration as distribution (either "constant" or "gamma")"""
        if as_dist == "constant":
            return (self.duration_ticks, 0)
        elif as_dist == "gamma":
            beta = self.mean / self.variance
            alpha = beta * self.mean
            return (alpha, beta)
        else:
            raise NotImplementedError
    

    def __repr__(self) -> str:
        return f"Machine(id={self.id!r}, label={self.label!r})"

    # ------------------------------------------------------------------
    # Buffer & Slot Management
    # ------------------------------------------------------------------

    @staticmethod
    def _add_to_slots(slots: list[ItemSlot], item: Item) -> int:
        """Helper to add an item to a list of slots, stacking before occupying empty slots."""
        initial_amount = item.amount

        # 1. Stack into matching non-empty slots
        for slot in slots:
            if not slot.is_empty and slot.item is not None and slot.item.id == item.id:
                slot.add(item)
                if item.amount <= 0:
                    return initial_amount

        # 2. Place into empty slots
        for slot in slots:
            if slot.is_empty:
                slot.add(item)
                if item.amount <= 0:
                    return initial_amount

        return initial_amount - item.amount

    def can_accept_input(self, item: Item) -> bool:
        """Check if any input slot can accept this item."""
        return any(slot.can_accept(item) for slot in self.input_slots)

    def add_input(self, item: Item) -> int:
        """Add as much of item as possible into input slots.

        Returns the number of items successfully added.
        """
        return self._add_to_slots(self.input_slots, item)

    def add_output(self, item: Item) -> int:
        """Add as much of item as possible into output slots.

        Returns the number of items successfully added.
        """
        return self._add_to_slots(self.output_slots, item)

    def can_accept_outputs(self, outputs: list[Item]) -> bool:
        """Check if all items in outputs can fit into output_slots."""
        virtual_slots = [
            {"id": slot.item.id, "amount": slot.item.amount, "max_amount": slot.item.max_amount}
            if not slot.is_empty and slot.item is not None else None
            for slot in self.output_slots
        ]
        for out in outputs:
            remaining = out.amount
            # First try matching non-empty
            for vs in virtual_slots:
                if vs is not None and vs["id"] == out.id and vs["amount"] < vs["max_amount"]:
                    take = min(remaining, vs["max_amount"] - vs["amount"])
                    vs["amount"] += take
                    remaining -= take
                    if remaining == 0:
                        break
            # Next try empty slots
            if remaining > 0:
                for i, vs in enumerate(virtual_slots):
                    if vs is None:
                        take = min(remaining, out.max_amount)
                        virtual_slots[i] = {"id": out.id, "amount": take, "max_amount": out.max_amount}
                        remaining -= take
                        if remaining == 0:
                            break
            if remaining > 0:
                return False
        return True

    # ------------------------------------------------------------------
    # Simulation
    # ------------------------------------------------------------------

    def tick(self) -> None:
        """Advance this machine by one tick.

        1. If currently processing, decrement the timer. When it
           reaches zero, the recipe outputs are placed in
           ``output_slots`` if they have space. If full, the
           machine stalls until space is cleared.
        2. If idle, try to match a recipe from ``input_slots`` and
           start processing.
        """
        # Complete current work
        if self._processing_ticks_remaining > 0:
            self._processing_ticks_remaining -= 1

        if self._processing_ticks_remaining == 0 and self._current_recipe is not None:
            if self.can_accept_outputs(self._current_recipe.outputs):
                self._consume_recipe_inputs(self._current_recipe)
                for item in self._current_recipe.outputs:
                    self.add_output(Item(item.id, item.amount, getattr(item, "max_amount", 64)))
                self._current_recipe = None

        # Start new work if idle
        if self._processing_ticks_remaining == 0 and self._current_recipe is None:
            recipe = self._find_matching_recipe()
            if recipe is not None:
                self._current_recipe = recipe
                self._processing_ticks_remaining = self.duration_ticks

    def _find_matching_recipe(self) -> Recipe | None:
        """Return the first recipe whose inputs are satisfied by the input slots."""
        for recipe in self.recipes:
            if all(
                sum(
                    slot.item.amount
                    for slot in self.input_slots
                    if not slot.is_empty and slot.item is not None and slot.item.id == req.id
                )
                >= req.amount
                for req in recipe.input
            ):
                return recipe
        return None

    def _consume_recipe_inputs(self, recipe: Recipe) -> None:
        """Remove the required items from input slots."""
        for req in recipe.input:
            to_consume = req.amount
            for slot in self.input_slots:
                if not slot.is_empty and slot.item is not None and slot.item.id == req.id:
                    taken = slot.take(to_consume)
                    if taken is not None:
                        to_consume -= taken.amount
                    if to_consume <= 0:
                        break

    # ------------------------------------------------------------------
    # Recipe configuration
    # ------------------------------------------------------------------

    def select_wanted_output(self, output_item_id: str) -> Machine:
        """Filter recipes to only those producing *output_item_id*.

        In real Tekkit, each Auto Workbench is configured with exactly
        one recipe template. This method emulates that behavior by
        keeping only recipes whose output matches the given item id.

        Returns ``self`` for convenient chaining::

            wb = Machine.auto_workbench().select_wanted_output("copper_cable")
        """
        self.recipes = [
            r for r in self.recipes
            if any(o.id == output_item_id for o in r.outputs)
        ]
        return self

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
        return cls._load(Path("ic2_machines") / "ic2_machines_macerator.json", id)

    @classmethod
    def electric_furnace(cls, id: str | None = None) -> Machine:
        """Create an Electric Furnace machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_electric_furnace.json", id)

    @classmethod
    def compressor(cls, id: str | None = None) -> Machine:
        """Create a Compressor machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_compressor.json", id)

    @classmethod
    def extractor(cls, id: str | None = None) -> Machine:
        """Create an Extractor machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_extractor.json", id)

    @classmethod
    def induction_furnace(cls, id: str | None = None) -> Machine:
        """Create an Induction Furnace machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_induction_furnace.json", id)

    @classmethod
    def mass_fabricator(cls, id: str | None = None) -> Machine:
        """Create a Mass Fabricator machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_mass_fabricator.json", id)

    @classmethod
    def recycler(cls, id: str | None = None) -> Machine:
        """Create a Recycler machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_recycler.json", id)

    @classmethod
    def ore_washing_plant(cls, id: str | None = None) -> Machine:
        """Create an Ore Washing Plant machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_ore_washing_plant.json", id)

    @classmethod
    def thermal_centrifuge(cls, id: str | None = None) -> Machine:
        """Create a Thermal Centrifuge machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_thermal_centrifuge.json", id)

    @classmethod
    def metal_former(cls, id: str | None = None) -> Machine:
        """Create a Metal Former machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_metal_former.json", id)

    @classmethod
    def canning_machine(cls, id: str | None = None) -> Machine:
        """Create a Canning Machine machine."""
        return cls._load(Path("ic2_machines") / "ic2_machines_canning_machine.json", id)

    @classmethod
    def auto_workbench(cls, id: str | None = None) -> Machine:
        """Create an Auto Workbench machine"""
        return AutoWorkbench._load(Path("buildcraft_machines") / "buildcraft_machines_auto_workbench.json", id)

class AutoWorkbench(Machine):
    """An Auto Workbench that only accepts one stack per assigned input in its recipe."""

    def __init__(self, data: dict[str, Any], id: str | None = None) -> None:
        super().__init__(data, id=id)

    @property
    def valid_input_ids(self) -> set[str]:
        """Set of item IDs that are valid inputs for this workbench's recipes."""
        return {req.id for r in self.recipes for req in r.input}

    def can_accept_input(self, item: Item) -> bool:
        """Only accept an item if it belongs to the recipe and hasn't already filled a stack."""
        if item.id not in self.valid_input_ids:
            return False

        # 1. If this item already occupies a slot, accept only if that slot is not full
        for slot in self.input_slots:
            if not slot.is_empty and slot.item is not None and slot.item.id == item.id:
                return not slot.is_full

        # 2. If this item does not occupy a slot yet, accept if an empty slot is available
        return any(slot.is_empty for slot in self.input_slots)

    def add_input(self, item: Item) -> int:
        """Add item into input slots, allowing at most 1 slot per recipe input."""
        if item.id not in self.valid_input_ids:
            return 0

        initial_amount = item.amount

        # 1. Stack into matching non-empty slot if it exists
        for slot in self.input_slots:
            if not slot.is_empty and slot.item is not None and slot.item.id == item.id:
                slot.add(item)
                return initial_amount - item.amount

        # 2. If not found in any slot yet, place into the first empty slot
        for slot in self.input_slots:
            if slot.is_empty:
                slot.add(item)
                return initial_amount - item.amount

        return 0
