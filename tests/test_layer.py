import hashlib
from PIL import Image
import pytest


def test_layer_creation():
    from layer_system import Layer

    img = Image.new("RGB", (100, 100), color="red")
    layer = Layer(img, "test", (10, 20))
    assert layer.name == "test"
    assert layer.position == (10, 20)
    assert layer.mode == "RGB"
    assert layer.image.size == (100, 100)


def test_layer_uuid_from_image():
    from layer_system import Layer

    img = Image.new("RGB", (100, 100), color="red")
    layer = Layer(img, "test", (0, 0))
    expected_uuid = hashlib.sha256(img.tobytes()).hexdigest()
    assert layer.uuid == expected_uuid


def test_layer_uuid_same_for_same_image():
    from layer_system import Layer

    img1 = Image.new("RGB", (100, 100), color="red")
    img2 = Image.new("RGB", (100, 100), color="red")
    layer1 = Layer(img1, "test1", (0, 0))
    layer2 = Layer(img2, "test2", (0, 0))
    assert layer1.uuid == layer2.uuid


def test_layer_uuid_different_for_different_image():
    from layer_system import Layer

    img1 = Image.new("RGB", (100, 100), color="red")
    img2 = Image.new("RGB", (100, 100), color="blue")
    layer1 = Layer(img1, "test1", (0, 0))
    layer2 = Layer(img2, "test2", (0, 0))
    assert layer1.uuid != layer2.uuid


def test_layer_mode_rgba():
    from layer_system import Layer

    img = Image.new("RGBA", (50, 50), color=(255, 0, 0, 128))
    layer = Layer(img, "rgba_layer", (5, 5))
    assert layer.mode == "RGBA"


def test_layer_invalid_mode():
    from layer_system import Layer

    img = Image.new("L", (10, 10), color=128)
    with pytest.raises(ValueError, match="Unsupported image mode"):
        Layer(img, "grayscale")


def test_layer_default_position():
    from layer_system import Layer

    img = Image.new("RGB", (10, 10), color="red")
    layer = Layer(img, "default_pos")
    assert layer.position == (0, 0)


def test_layer_properties_read_only():
    from layer_system import Layer

    img = Image.new("RGB", (10, 10), color="red")
    layer = Layer(img, "test")

    with pytest.raises(AttributeError):
        layer.name = "new_name"

    with pytest.raises(AttributeError):
        layer.uuid = "fake"

    with pytest.raises(AttributeError):
        layer.position = (5, 5)

    with pytest.raises(AttributeError):
        layer.mode = "RGBA"

    with pytest.raises(AttributeError):
        layer.image = Image.new("RGB", (1, 1), color="blue")
