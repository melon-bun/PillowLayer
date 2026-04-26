# layer-system

A lightweight Python library for managing image layers and compositing them into a final render. Built on [Pillow](https://python-pillow.org/).

## Features

- **Layer CRUD** — add, remove, query, and insert layers at arbitrary positions
- **Smart Compositing** — automatically chooses between `paste` and `alpha_composite` based on image modes (RGB/RGBA)
- **Overlap Handling** — computes overlapping regions and handles partial/out-of-bounds layers
- **Content-based Identity** — each layer gets a SHA256 UUID derived from its image data
- **Pure Pillow** — works with `PIL.Image` objects, no extra dependencies beyond Pillow

## Installation

```bash
# Clone the repo
git clone https://github.com/your-username/layer-system.git
cd layer-system

# Install with pip
pip install .

# Or for development
pip install -e ".[dev]"
```

## Quick Start

```python
from PIL import Image
from layer_system import LayerManager

manager = LayerManager()

# Add layers
bg = Image.open("background.png")
manager.add_layer(bg, "background", position=(0, 0))

logo = Image.open("logo.png")
manager.add_layer(logo, "logo", position=(100, 100))

# Insert a layer at the bottom
watermark = Image.open("watermark.png")
manager.insert_layer(watermark, "watermark", position=(0, 0), index=0)

# Render the final image
result = manager.render()
result.save("output.png")
```

## API

### Layer

Represents a single layer. Created automatically by `LayerManager`.

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Layer name (unique within a manager) |
| `image` | `PIL.Image` | The image data |
| `uuid` | `str` | SHA256 hash of image bytes |
| `position` | `tuple[int, int]` | Top-left corner (x, y) |
| `mode` | `str` | `"RGB"` or `"RGBA"` |

### LayerManager

Manages a stack of layers and renders the final composited image.

```python
manager = LayerManager()
```

#### add_layer(image, name, position=(0, 0)) -> Layer

Append a layer to the top of the stack. The first layer determines the output canvas size.

```python
manager.add_layer(img, "bg", position=(0, 0))
```

#### insert_layer(image, name, position=(0, 0), index=None) -> Layer

Insert a layer at a specific position. `index=0` inserts at the bottom. `index=None` is the same as `add_layer`.

```python
manager.insert_layer(img, "bottom", position=(0, 0), index=0)
```

#### remove_layer(name) -> None

Remove a layer by name. Raises `KeyError` if not found.

```python
manager.remove_layer("logo")
```

#### get_layer(name) -> Layer

Get a layer by name. Raises `KeyError` if not found.

```python
layer = manager.get_layer("bg")
```

#### list_layers() -> list[Layer]

Return all layers in render order (bottom → top).

```python
for layer in manager.list_layers():
    print(layer.name)
```

#### render() -> PIL.Image

Composite all layers and return the final image. Raises `RuntimeError` if the manager is empty.

```python
result = manager.render()
result.save("output.png")
```

## Compositing Logic

The system automatically selects the right Pillow method based on image modes:

| Background | Layer | Method |
|------------|-------|--------|
| RGB | RGB | `paste(layer, pos)` |
| RGB | RGBA | `paste(layer, pos, layer)` (layer as mask) |
| RGBA | RGB | `alpha_composite` (with auto RGBA conversion) |
| RGBA | RGBA | `alpha_composite` (with overlap cropping + padding) |

Layers positioned partially or entirely outside the canvas are automatically handled — only the overlapping region is composited.

## License

MIT
