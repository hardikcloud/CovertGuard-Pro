"""Tests for image steganography module."""

import pytest
from src.stego_image import ImageStego, hide_in_image, extract_from_image


class TestImageStego:
    def test_embed_extract_roundtrip(self, sample_image, sample_message, tmp_path):
        output = str(tmp_path / "stego_image.png")
        hide_in_image(sample_image, sample_message, output)
        extracted = extract_from_image(output)
        assert extracted == sample_message

    def test_embed_extract_jpg(self, sample_message, tmp_path):
        from PIL import Image
        import numpy as np

        img = Image.fromarray(
            np.random.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        )
        input_path = str(tmp_path / "test.png")
        output_path = str(tmp_path / "stego.png")
        img.save(input_path, "PNG")

        hide_in_image(input_path, sample_message, output_path)
        extracted = extract_from_image(output_path)
        assert extracted == sample_message

    def test_data_too_large(self, sample_image, tmp_path):
        output = str(tmp_path / "stego.png")
        huge_data = b"x" * 1000000
        with pytest.raises(ValueError):
            hide_in_image(sample_image, huge_data, output)

    def test_stego_class_direct(self, sample_image, sample_message, tmp_path):
        stego = ImageStego(sample_image)
        output = str(tmp_path / "stego_direct.png")
        stego.embed(sample_message, output)
        extracted = extract_from_image(output)
        assert extracted == sample_message
