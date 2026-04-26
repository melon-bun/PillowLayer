from typing import Optional, Tuple

from PIL import Image


class Compositor:
    """Handles rendering logic for compositing layers onto a canvas.

    Supports two modes:
      - paste:  used when the background is RGB (regardless of layer mode)
      - alpha_composite: used when the background is RGBA (converts RGB layers
        to RGBA first)
    """

    def _compute_overlap(
        self,
        bg_pos: Tuple[int, int],
        bg_size: Tuple[int, int],
        layer_pos: Tuple[int, int],
        layer_size: Tuple[int, int],
    ) -> Optional[Tuple[int, int, int, int]]:
        """Compute the overlapping region between background and layer.

        Returns (left, top, right, bottom) in absolute canvas coordinates,
        or None if there is no overlap.
        """
        bg_x, bg_y = bg_pos
        bg_w, bg_h = bg_size
        lx, ly = layer_pos
        lw, lh = layer_size

        left = max(bg_x, lx)
        top = max(bg_y, ly)
        right = min(bg_x + bg_w, lx + lw)
        bottom = min(bg_y + bg_h, ly + lh)

        if right <= left or bottom <= top:
            return None

        return (left, top, right, bottom)

    @staticmethod
    def _crop_to_overlap(
        image: Image.Image,
        overlap: Tuple[int, int, int, int],
        layer_pos: Tuple[int, int],
    ) -> Image.Image:
        """Crop *image* to the overlap region expressed in image-local coords.

        The *overlap* tuple is in absolute canvas coordinates.  Converting to
        image-local coordinates is done by subtracting *layer_pos*.
        """
        lx, ly = layer_pos
        left, top, right, bottom = overlap
        # Convert absolute canvas coords → image-local pixel coords
        local_left = left - lx
        local_top = top - ly
        local_right = right - lx
        local_bottom = bottom - ly
        return image.crop((local_left, local_top, local_right, local_bottom))

    @staticmethod
    def _pad_to_target(
        cropped: Image.Image,
        target_size: Tuple[int, int],
        position: Tuple[int, int] = (0, 0),
    ) -> Image.Image:
        """Pad *cropped* image to *target_size* with a transparent background.

        The cropped region is placed at *position* on the new canvas so that
        when it is alpha-composited onto the target canvas the visual result
        matches the overlap region.
        """
        canvas = Image.new("RGBA", target_size, (0, 0, 0, 0))
        canvas.paste(cropped, position)
        return canvas

    def composite(
        self,
        canvas: Image.Image,
        layer_image: Image.Image,
        layer_position: Tuple[int, int],
    ) -> Image.Image:
        """Composite *layer_image* onto *canvas* at *layer_position*.

        Returns a new image (the original images are never modified).

        The compositing method is chosen based on the modes of the two images
        according to the following rules:

            bg RGB  + layer RGB  → paste
            bg RGB  + layer RGBA → paste
            bg RGBA + layer RGB  → convert layer to RGBA then alpha_composite
            bg RGBA + layer RGBA → alpha_composite
        """
        bg_mode = canvas.mode
        layer_mode = layer_image.mode

        # Step 1: Determine overlap.  No overlap → short-circuit return a copy.
        overlap = self._compute_overlap(
            bg_pos=(0, 0),
            bg_size=canvas.size,
            layer_pos=layer_position,
            layer_size=layer_image.size,
        )

        if overlap is None:
            return canvas.copy()

        # Step 2: Determine compositing method.
        use_alpha_composite = bg_mode == "RGBA"

        # Step 3: Prepare the layer image as needed.
        if use_alpha_composite and layer_mode == "RGB":
            # Convert RGB layer to RGBA (fully opaque).
            layer_for_composite = Image.new("RGBA", layer_image.size, (0, 0, 0, 255))
            layer_for_composite.paste(layer_image, (0, 0))
        else:
            layer_for_composite = layer_image

        # Step 4: Crop layer to overlap region.
        cropped = self._crop_to_overlap(
            layer_for_composite, overlap, layer_position
        )

        # Step 5: Pad cropped region to match the background size.
        overlap_pos = (overlap[0], overlap[1])
        padded = self._pad_to_target(cropped, canvas.size, overlap_pos)

        # Step 6: Composite.
        if use_alpha_composite:
            if canvas.mode != "RGBA":
                bg = canvas.convert("RGBA")
            else:
                bg = canvas

            if padded.mode != "RGBA":
                padded = padded.convert("RGBA")

            result = Image.alpha_composite(bg, padded)
            return result
        else:
            # Simple paste mode (background is RGB).
            result = canvas.copy()
            if layer_for_composite.mode == "RGBA":
                result.paste(layer_for_composite, layer_position, layer_for_composite)
            else:
                result.paste(layer_for_composite, layer_position)
            return result
