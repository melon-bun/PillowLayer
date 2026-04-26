import os
import shutil
from PIL import Image
from layer_system import LayerManager

TEST_IMAGES = os.path.join(os.path.dirname(__file__), "..", "test_images")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")


def setup_module():
    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    os.makedirs(OUTPUT_DIR)


def test_add():
    """Test basic add_layer with real images."""
    manager = LayerManager()
    img1 = Image.open(os.path.join(TEST_IMAGES, "image1_rgb.png"))
    img2 = Image.open(os.path.join(TEST_IMAGES, "image2_rgba.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_add")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(img1, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_add_bg.png"))

    manager.add_layer(img2, "logo", position=(50, 50))
    manager.render().save(os.path.join(out_dir, "step2_add_logo.png"))


def test_remove():
    """Test remove_layer."""
    manager = LayerManager()
    img1 = Image.open(os.path.join(TEST_IMAGES, "image1_rgb.png"))
    img2 = Image.open(os.path.join(TEST_IMAGES, "image2_rgba.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_remove")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(img1, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_add_bg.png"))

    manager.add_layer(img2, "logo", position=(50, 50))
    manager.render().save(os.path.join(out_dir, "step2_add_logo.png"))

    manager.remove_layer("logo")
    manager.render().save(os.path.join(out_dir, "step3_remove_logo.png"))


def test_insert_bottom():
    """Test insert_layer at index=0."""
    manager = LayerManager()
    img1 = Image.open(os.path.join(TEST_IMAGES, "image1_rgb.png"))
    img2 = Image.open(os.path.join(TEST_IMAGES, "image2_rgba.png"))
    img3 = Image.open(os.path.join(TEST_IMAGES, "image3.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_insert_bottom")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(img1, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_add_bg.png"))

    manager.add_layer(img2, "logo", position=(50, 50))
    manager.render().save(os.path.join(out_dir, "step2_add_logo.png"))

    manager.insert_layer(img3, "wm", position=(0, 0), index=0)
    manager.render().save(os.path.join(out_dir, "step3_insert_wm_bottom.png"))


def test_insert_middle():
    """Test insert_layer at middle position."""
    manager = LayerManager()
    img1 = Image.open(os.path.join(TEST_IMAGES, "image1_rgb.png"))
    img2 = Image.open(os.path.join(TEST_IMAGES, "image2_rgba.png"))
    img3 = Image.open(os.path.join(TEST_IMAGES, "image3.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_insert_middle")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(img1, "layer0", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_add_layer0.png"))

    manager.add_layer(img2, "layer1", position=(20, 20))
    manager.render().save(os.path.join(out_dir, "step2_add_layer1.png"))

    manager.insert_layer(img3, "layer2", position=(10, 10), index=1)
    manager.render().save(os.path.join(out_dir, "step3_insert_layer2_middle.png"))


def test_render_rgba_rgb():
    """RGBA background + RGB layer conversion."""
    manager = LayerManager()
    bg = Image.open(os.path.join(TEST_IMAGES, "image2_rgba.png"))
    layer = Image.open(os.path.join(TEST_IMAGES, "image1_rgb.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_render_rgba_rgb")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(bg, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_rgba_bg.png"))

    manager.add_layer(layer, "rgb_top", position=(20, 20))
    manager.render().save(os.path.join(out_dir, "step2_rgb_over_rgba.png"))


def test_render_rgba_rgba_partial_overlap():
    """RGBA + RGBA with partial overlap (tests cropping)."""
    manager = LayerManager()
    bg = Image.open(os.path.join(TEST_IMAGES, "image2_rgba.png"))
    layer = Image.open(os.path.join(TEST_IMAGES, "image3.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_render_rgba_rgba")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(bg, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_rgba_bg.png"))

    # Position partially out of bounds
    manager.add_layer(layer, "partial", position=(400, 200))
    manager.render().save(os.path.join(out_dir, "step2_partial_overlap.png"))


def test_image3_with_others():
    """image3 as background with image1 and image2 layered on top."""
    manager = LayerManager()
    img3 = Image.open(os.path.join(TEST_IMAGES, "image3.png"))
    img1 = Image.open(os.path.join(TEST_IMAGES, "image1_rgb.png"))
    img2 = Image.open(os.path.join(TEST_IMAGES, "image2_rgba.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_image3_with_others")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(img3, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_add_bg.png"))

    manager.add_layer(img1, "overlay_rgb", position=(50, 50))
    manager.render().save(os.path.join(out_dir, "step2_add_rgb.png"))

    manager.add_layer(img2, "overlay_rgba", position=(200, 100))
    manager.render().save(os.path.join(out_dir, "step3_add_rgba.png"))


def test_image3_over_rgba():
    """image3 as overlay on image2 (RGBA) background."""
    manager = LayerManager()
    img2 = Image.open(os.path.join(TEST_IMAGES, "image2_rgba.png"))
    img3 = Image.open(os.path.join(TEST_IMAGES, "image3.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_image3_over_rgba")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(img2, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_rgba_bg.png"))

    manager.add_layer(img3, "overlay", position=(30, 30))
    manager.render().save(os.path.join(out_dir, "step2_image3_over_rgba.png"))


def test_image3_over_rgb():
    """image3 as overlay on image1 (RGB) background."""
    manager = LayerManager()
    img1 = Image.open(os.path.join(TEST_IMAGES, "image1_rgb.png"))
    img3 = Image.open(os.path.join(TEST_IMAGES, "image3.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_image3_over_rgb")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(img1, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_rgb_bg.png"))

    manager.add_layer(img3, "overlay", position=(20, 20))
    manager.render().save(os.path.join(out_dir, "step2_image3_over_rgb.png"))


def test_image3_outside_bg():
    """image3 as overlay positioned completely outside the background."""
    manager = LayerManager()
    img1 = Image.open(os.path.join(TEST_IMAGES, "image1_rgb.png"))
    img3 = Image.open(os.path.join(TEST_IMAGES, "image3.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_image3_outside_bg")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(img1, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_bg.png"))

    # Position image3 so it has no overlap with the background at all
    img1_w, img1_h = img1.size
    manager.add_layer(img3, "outside", position=(img1_w + 10, img1_h + 10))
    manager.render().save(os.path.join(out_dir, "step2_no_overlap.png"))


def test_image3_self_overlay():
    """image3 as both background and overlay with offset position."""
    manager = LayerManager()
    img3 = Image.open(os.path.join(TEST_IMAGES, "image3.png"))

    out_dir = os.path.join(OUTPUT_DIR, "test_image3_self_overlay")
    os.makedirs(out_dir, exist_ok=True)

    manager.add_layer(img3, "bg", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_bg.png"))

    manager.add_layer(img3, "overlay", position=(80, 60))
    manager.render().save(os.path.join(out_dir, "step2_self_overlay.png"))


def test_six_layers():
    """Add 6 layers randomly picked from image1-3 with offset positions."""
    import random
    random.seed(42)

    manager = LayerManager()
    img1 = Image.open(os.path.join(TEST_IMAGES, "image1_rgb.png"))
    img2 = Image.open(os.path.join(TEST_IMAGES, "image2_rgba.png"))
    img3 = Image.open(os.path.join(TEST_IMAGES, "image3.png"))
    images = [("img1", img1), ("img2", img2), ("img3", img3)]

    out_dir = os.path.join(OUTPUT_DIR, "test_six_layers")
    os.makedirs(out_dir, exist_ok=True)

    # First layer determines canvas size (image3 is largest, pick it first)
    manager.add_layer(img3, "layer0", position=(0, 0))
    manager.render().save(os.path.join(out_dir, "step1_layer0.png"))

    for i in range(1, 6):
        name, img = random.choice(images)
        x = random.randint(0, 200)
        y = random.randint(0, 150)
        manager.add_layer(img, f"layer{i}_{name}", position=(x, y))
        manager.render().save(os.path.join(out_dir, f"step{i+1}_layer{i}_{name}.png"))
