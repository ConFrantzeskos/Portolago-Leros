"""Small lossless fixtures for the layer check. Run with python3.12 -B test_check.py."""
import contextlib
import hashlib
import io
from pathlib import Path
import tempfile
import unittest

import numpy as np
from PIL import Image
from check import HERE, PLATE, layer


class Guard(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.d = Path(d.name)
        self.a = np.zeros((360,640,4),np.uint8)
        self.a[170:187,300:310,3] = 255
        self.mask = self.a[:,:,3].copy()
        self.b = np.asarray(Image.open(HERE/"plate.jpg")).copy()
        self.b[170:187,300:310] = 0

    def run_check(self, protect=None, signature=PLATE):
        def fixture(array, name):
            f = self.d / (name+".png")
            Image.fromarray(array).save(f)
            return f
        with contextlib.redirect_stdout(io.StringIO()):
            layer(HERE/"plate.jpg", fixture(self.b,"test"), fixture(self.a,"ink"),
                  fixture(self.mask,"allowed"), signature,
                  fixture(protect,"front") if protect is not None else None)

    def test_local(self):
        self.run_check()

    def test_one_level_on_one_pixel(self):
        self.b[0,0,2] ^= 1
        with self.assertRaisesRegex(ValueError, "outside"):
            self.run_check()

    def test_behind_foreground(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            self.run_check(self.mask)

    def test_layer_cannot_grant_itself_an_exception(self):
        self.a[0,0,3] = 1
        with self.assertRaisesRegex(ValueError, "holdout"):
            self.run_check()

    def test_global(self):
        self.mask.fill(255)
        with self.assertRaisesRegex(ValueError, "local"):
            self.run_check()

    def test_resized(self):
        self.a=self.a[:-1]
        with self.assertRaisesRegex(ValueError, "size"):
            self.run_check()

    def test_wrong_source(self):
        with self.assertRaisesRegex(ValueError, "reference"):
            self.run_check(signature=hashlib.sha256(b"new source").hexdigest())


if __name__ == "__main__":
    unittest.main()
