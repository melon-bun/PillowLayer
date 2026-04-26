# PillowLayer

[中文](README_zh.md) | English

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
git clone https://github.com/your-username/PillowLayer.git
cd PillowLayer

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
