from typing import Optional

from PIL import Image

from .layer import Layer
from .compositor import Compositor


class LayerManager:
    """Manages a collection of layers for image compositing.

    Provides CRUD operations for layers and renders them onto a canvas in
    order.
    """

    def __init__(self) -> None:
        self._layers: dict[str, Layer] = {}
        self._layer_order: list[str] = []
        self._canvas_size: Optional[tuple[int, int]] = None
        self._compositor = Compositor()

    @property
    def canvas_size(self) -> Optional[tuple[int, int]]:
        """Return the canvas size, or None if not yet set."""
        return self._canvas_size

    def add_layer(
        self,
        image: Image.Image,
        name: str,
        position: tuple[int, int] = (0, 0),
    ) -> Layer:
        """Create a Layer and append it to the end of the render order.

        If *canvas_size* is None it is set to *image.size* (the first layer
        determines the canvas).

        Raises ValueError if a layer with *name* already exists.
        """
        if name in self._layers:
            raise ValueError(f"Layer with name '{name}' already exists.")

        layer = Layer(image, name, position)
        self._layers[name] = layer
        self._layer_order.append(name)

        if self._canvas_size is None:
            self._canvas_size = image.size

        return layer

    def insert_layer(
        self,
        image: Image.Image,
        name: str,
        position: tuple[int, int] = (0, 0),
        index: Optional[int] = None,
    ) -> Layer:
        """Create a Layer and insert it at *index* in the render order.

        *index* is clamped: negative values are treated as 0 (bottom /
        first-rendered); values beyond the current length append.

        Passing ``index=None`` behaves like :meth:`add_layer` (append).

        Raises ValueError if a layer with *name* already exists.
        """
        if name in self._layers:
            raise ValueError(f"Layer with name '{name}' already exists.")

        layer = Layer(image, name, position)
        self._layers[name] = layer

        if index is None or index >= len(self._layer_order):
            self._layer_order.append(name)
        else:
            actual_index = max(0, index)
            self._layer_order.insert(actual_index, name)

        if self._canvas_size is None:
            self._canvas_size = image.size

        return layer

    def remove_layer(self, name: str) -> None:
        """Remove a layer by *name*.

        Raises KeyError if the layer does not exist.
        """
        if name not in self._layers:
            raise KeyError(f"Layer '{name}' not found.")

        del self._layers[name]
        self._layer_order.remove(name)

    def get_layer(self, name: str) -> Layer:
        """Return the layer identified by *name*.

        Raises KeyError if not found.
        """
        if name not in self._layers:
            raise KeyError(f"Layer '{name}' not found.")

        return self._layers[name]

    def list_layers(self) -> list[Layer]:
        """Return layers in render order (bottom / first-rendered first)."""
        return [self._layers[name] for name in self._layer_order]

    def render(self) -> Image.Image:
        """Composite all layers onto a canvas and return the result.

        Raises RuntimeError if no layers exist.
        """
        if not self._layers:
            raise RuntimeError("Cannot render empty LayerManager.")

        if self._canvas_size is None:
            raise RuntimeError("Canvas size not set.")

        first_layer = self._layers[self._layer_order[0]]
        canvas_mode = first_layer.mode

        if canvas_mode == "RGBA":
            canvas = Image.new(canvas_mode, self._canvas_size, (0, 0, 0, 0))
        else:
            canvas = Image.new(canvas_mode, self._canvas_size, (0, 0, 0))

        for name in self._layer_order:
            layer = self._layers[name]
            canvas = self._compositor.composite(canvas, layer.image, layer.position)

        return canvas
