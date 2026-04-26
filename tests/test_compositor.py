from PIL import Image
import pytest


def test_compute_overlap_no_overlap():
    from layer_system.compositor import Compositor

    comp = Compositor()
    overlap = comp._compute_overlap(
        bg_pos=(0, 0), bg_size=(100, 100),
        layer_pos=(200, 200), layer_size=(50, 50)
    )
    assert overlap is None


def test_compute_overlap_partial():
    from layer_system.compositor import Compositor

    comp = Compositor()
    overlap = comp._compute_overlap(
        bg_pos=(0, 0), bg_size=(100, 100),
        layer_pos=(80, 80), layer_size=(50, 50)
    )
    assert overlap == (80, 80, 100, 100)


def test_compute_overlap_complete():
    from layer_system.compositor import Compositor

    comp = Compositor()
    overlap = comp._compute_overlap(
        bg_pos=(0, 0), bg_size=(100, 100),
        layer_pos=(20, 20), layer_size=(50, 50)
    )
    assert overlap == (20, 20, 70, 70)


def test_rgba_over_rgba_alpha_composite():
    from layer_system.compositor import Compositor

    comp = Compositor()
    bg = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    layer_img = Image.new("RGBA", (50, 50), (0, 0, 255, 128))
    result = comp.composite(bg, layer_img, (25, 25))
    assert result.mode == "RGBA"
    assert result.size == (100, 100)


def test_rgb_over_rgb_paste():
    from layer_system.compositor import Compositor

    comp = Compositor()
    bg = Image.new("RGB", (100, 100), (255, 0, 0))
    layer_img = Image.new("RGB", (50, 50), (0, 0, 255))
    result = comp.composite(bg, layer_img, (25, 25))
    assert result.mode == "RGB"
    assert result.size == (100, 100)


def test_rgba_over_rgb_convert():
    """RGBA bg + RGB layer: RGB should be converted to RGBA for alpha_composite"""
    from layer_system.compositor import Compositor

    comp = Compositor()
    bg = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    layer_img = Image.new("RGB", (50, 50), (0, 0, 255))
    result = comp.composite(bg, layer_img, (25, 25))
    assert result.mode == "RGBA"
    assert result.size == (100, 100)


def test_alpha_composite_positional_correctness():
    """Verify that alpha_composite places the layer at the correct position."""
    from layer_system.compositor import Compositor

    comp = Compositor()
    bg = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    layer_img = Image.new("RGBA", (20, 20), (0, 0, 255, 255))
    result = comp.composite(bg, layer_img, (50, 50))

    # Pixel within the layer region should be blue (fully opaque layer wins).
    assert result.getpixel((55, 55)) == (0, 0, 255, 255)
    # Pixel outside the layer region should remain red.
    assert result.getpixel((5, 5)) == (255, 0, 0, 255)


def test_paste_positional_correctness():
    """Verify that paste mode places the layer at the correct position."""
    from layer_system.compositor import Compositor

    comp = Compositor()
    bg = Image.new("RGB", (100, 100), (255, 0, 0))
    layer_img = Image.new("RGB", (20, 20), (0, 0, 255))
    result = comp.composite(bg, layer_img, (50, 50))

    # Pixel within the layer region.
    assert result.getpixel((55, 55)) == (0, 0, 255)
    # Pixel outside the layer region.
    assert result.getpixel((5, 5)) == (255, 0, 0)
