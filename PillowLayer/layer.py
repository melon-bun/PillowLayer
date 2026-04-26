import hashlib
from PIL import Image


class Layer:
    """A layer in an image compositing system.

    Each layer holds a PIL Image with a unique identifier (SHA256 hash of
    image bytes), a human-readable name, and a top-left position within a
    composite canvas.

    All fields are exposed as read-only properties.
    """

    __slots__ = ("_image", "_name", "_uuid", "_position", "_mode")

    def __init__(
        self,
        image: Image.Image,
        name: str,
        position: tuple[int, int] = (0, 0),
    ) -> None:
        if image.mode not in ("RGB", "RGBA"):
            raise ValueError(
                f"Unsupported image mode '{image.mode}'. "
                "Must be 'RGB' or 'RGBA'."
            )

        self._image = image
        self._name = name
        self._uuid = hashlib.sha256(image.tobytes()).hexdigest()
        self._position = position
        self._mode = image.mode

    @property
    def image(self) -> Image.Image:
        return self._image

    @property
    def name(self) -> str:
        return self._name

    @property
    def uuid(self) -> str:
        return self._uuid

    @property
    def position(self) -> tuple[int, int]:
        return self._position

    @property
    def mode(self) -> str:
        return self._mode

    def __repr__(self) -> str:
        return (
            f"Layer(name={self._name!r}, uuid={self._uuid[:8]}..., "
            f"mode={self._mode}, position={self._position})"
        )
