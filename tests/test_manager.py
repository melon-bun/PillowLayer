from PIL import Image
import pytest


def test_add_layer():
    from layer_system import LayerManager

    manager = LayerManager()
    img = Image.new("RGB", (100, 100), color="red")
    layer = manager.add_layer(img, "bg", position=(0, 0))
    assert layer.name == "bg"
    assert manager.canvas_size == (100, 100)


def test_add_layer_sets_canvas_size():
    from layer_system import LayerManager

    manager = LayerManager()
    img1 = Image.new("RGB", (100, 100), color="red")
    manager.add_layer(img1, "layer1", position=(0, 0))
    assert manager.canvas_size == (100, 100)


def test_add_layer_duplicate_name():
    from layer_system import LayerManager

    manager = LayerManager()
    img1 = Image.new("RGB", (100, 100), color="red")
    img2 = Image.new("RGB", (50, 50), color="blue")
    manager.add_layer(img1, "bg", position=(0, 0))
    with pytest.raises(ValueError):
        manager.add_layer(img2, "bg", position=(0, 0))


def test_insert_layer_bottom():
    from layer_system import LayerManager

    manager = LayerManager()
    img1 = Image.new("RGB", (100, 100), color="red")
    img2 = Image.new("RGB", (50, 50), color="blue")
    manager.add_layer(img1, "bg", position=(0, 0))
    manager.add_layer(img2, "top", position=(0, 0))
    img3 = Image.new("RGB", (30, 30), color="green")
    manager.insert_layer(img3, "bottom", position=(0, 0), index=0)
    layers = manager.list_layers()
    assert layers[0].name == "bottom"
    assert layers[1].name == "bg"
    assert layers[2].name == "top"


def test_insert_layer_none_append():
    from layer_system import LayerManager

    manager = LayerManager()
    img1 = Image.new("RGB", (100, 100), color="red")
    manager.add_layer(img1, "bg", position=(0, 0))
    img2 = Image.new("RGB", (50, 50), color="blue")
    manager.insert_layer(img2, "top", position=(0, 0), index=None)
    layers = manager.list_layers()
    assert layers[0].name == "bg"
    assert layers[1].name == "top"


def test_remove_layer():
    from layer_system import LayerManager

    manager = LayerManager()
    img1 = Image.new("RGB", (100, 100), color="red")
    img2 = Image.new("RGB", (50, 50), color="blue")
    manager.add_layer(img1, "bg", position=(0, 0))
    manager.add_layer(img2, "top", position=(0, 0))
    manager.remove_layer("bg")
    layers = manager.list_layers()
    assert len(layers) == 1
    assert layers[0].name == "top"


def test_remove_layer_not_found():
    from layer_system import LayerManager

    manager = LayerManager()
    img = Image.new("RGB", (100, 100), color="red")
    manager.add_layer(img, "bg", position=(0, 0))
    with pytest.raises(KeyError):
        manager.remove_layer("not_exist")


def test_get_layer():
    from layer_system import LayerManager

    manager = LayerManager()
    img = Image.new("RGB", (100, 100), color="red")
    manager.add_layer(img, "bg", position=(0, 0))
    layer = manager.get_layer("bg")
    assert layer.name == "bg"


def test_get_layer_not_found():
    from layer_system import LayerManager

    manager = LayerManager()
    with pytest.raises(KeyError):
        manager.get_layer("not_exist")


def test_render_empty_raises():
    from layer_system import LayerManager

    manager = LayerManager()
    with pytest.raises(RuntimeError):
        manager.render()


def test_render_rgb_rgb():
    from layer_system import LayerManager

    manager = LayerManager()
    bg = Image.new("RGB", (100, 100), (255, 0, 0))
    top = Image.new("RGB", (50, 50), (0, 0, 255))
    manager.add_layer(bg, "bg", position=(0, 0))
    manager.add_layer(top, "top", position=(25, 25))
    result = manager.render()
    assert result.mode == "RGB"
    assert result.size == (100, 100)


def test_render_rgba_rgba():
    from layer_system import LayerManager

    manager = LayerManager()
    bg = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    top = Image.new("RGBA", (50, 50), (0, 0, 255, 128))
    manager.add_layer(bg, "bg", position=(0, 0))
    manager.add_layer(top, "top", position=(25, 25))
    result = manager.render()
    assert result.mode == "RGBA"
    assert result.size == (100, 100)
