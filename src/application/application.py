from textual import on
from textual.reactive import Reactive
from textual.app import App, ComposeResult
from textual.containers import HorizontalGroup, VerticalGroup
from textual.widgets import Button, Header, Footer, Input, Label, Static, Select

from line_proposers.naive_proposer.naive_proposer import NaiveProposer
from line_proposers.optimization_metrics import OptimizationMetrics
from rnd_e26.graph_modeling.item import Item

PLACEHOLDER_OPTIONS = (
    ("Coal", Item.coal()),
    ("Industrial Diamond", Item.industrial_diamond()),
    ("Advanced Alloy", Item.advanced_alloy()),
    ("Blaze Powder", Item.blaze_powder()),
    ("HV Solar Array", Item.hv_solar_array()),
)

class Application(App):
    """Application"""

    CSS_PATH = "style.tcss"
    BINDINGS = [
        ("g", "run", "Run"),
        ("r", "reset", "Reset"),
        ("q", "quit", "Quit")
    ]
    TITLE = "Configuration Runner"
    SUB_TITLE = "Search, configure, and run"

    def on_mount(self) -> None:
        self.theme = "nord"
        self.input_item: Item | None = None
        self.output_item: Item | None = None

        # Configuratoin metrics
        self.throughput: float = 0.1

    def compose(self) -> ComposeResult:
        """Compose the application."""

        # Header and footer
        yield Header()
        yield Footer()

        # Dropdown for picking input and output items
        yield ItemPickers()

        # Actions and configuration
        with HorizontalGroup():
            yield Actions()
            yield Configuration()

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def action_quit(self) -> None:
        self.exit()

    def action_run(self) -> None:
        if self.output_item is None:
            #TODO: Add feedback if no item is selected
            return

        naiveProposer = NaiveProposer()
        system = naiveProposer(
            self.output_item,
            OptimizationMetrics(throughput=self.throughput_threshold)
        )
        system.illustrate(layout="hierachical")

    def action_reset(self) -> None:
        self.input_item = None
        self.output_item = None
        self.throughput = 0.1
        self.query_one(Input).clear()
        # self.query_one(Select).value(Select.NULL) #TODO: Clear items

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    @on(Select.Changed)
    def on_item_selected(self, event: Select.Changed) -> None:
        selected_item = event.value if isinstance(event.value, Item) else None
        if event.select.name == "input_item":
            self.input_item = selected_item
        elif event.select.name == "output_item":
            self.output_item = selected_item

    @on(Button.Pressed)
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button pressed."""
        if event.button.id == "run":
            self.action_run()
        elif event.button.id == "reset":
            self.action_reset()
        elif event.button.id == "quit":
            self.action_quit()

    @on(Input.Changed)
    def on_input_changed(self, event: Input.Changed) -> None:
        input = float(event.value)
        if event.input.name == "throughput":
            self.throughput = input


class Actions(VerticalGroup):
    """Action group."""

    BORDER_TITLE = "Actions"

    def compose(self) -> ComposeResult:
        yield Button(
            "Run",
            id="run",
            variant="success",
            compact=True,
            flat=True
        )

        yield Button(
            "Reset",
            id="reset",
            compact=True,
            flat=True
        )

        yield Button(
            "Quit",
            id="quit",
            variant="error",
            compact=True,
            flat=True
        )

class ItemPickers(HorizontalGroup):
    """Item picker group."""

    BORDER_TITLE = "Items"

    def compose(self) -> ComposeResult:
        with VerticalGroup(classes="picker"):
            yield Label("Input item")
            yield Select(
                PLACEHOLDER_OPTIONS,
                allow_blank=True,
                type_to_search=True,
                name="input_item",
                compact=True
            )

        with VerticalGroup(classes="picker"):
            yield Label("Output item")
            yield Select(
                PLACEHOLDER_OPTIONS,
                allow_blank=True,
                type_to_search=True,
                name="output_item",
                compact=True
            )

class Configuration(VerticalGroup):
    """Configuration"""

    BORDER_TITLE = "Configuration"

    def compose(self) -> ComposeResult:
        with VerticalGroup(classes="picker"):
            yield Label("Throughput")
            yield Input(
                name="throughput_threshold",
                placeholder="Default (0.1)",
                type="number",
                compact=True
            )