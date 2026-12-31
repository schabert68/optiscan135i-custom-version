"""What the film of a preview looks like (optiscan/film/filmkind.py)."""
import unittest

try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from optiscan.film import filmkind


@unittest.skipIf(np is None, "numpy")
class FilmKindTests(unittest.TestCase):
    def picture(self, base, colour, seed=1):
        """A frame of density 0..2 over a film whose clear place lets `base` through; `colour`: how far the colours part."""
        rng = np.random.default_rng(seed)
        grey = np.kron(rng.uniform(0, 1.8, (40, 40)), np.ones((10, 8)))[..., None]
        part = np.kron(rng.uniform(-colour, colour, (40, 40, 3)), np.ones((10, 8, 1)))
        return np.clip(np.float32(base) * 10 ** -(np.maximum(grey + part, 0)), 0, 65535)

    def test_the_three_kinds(self):
        for base, colour, want in (((40000, 15600, 10000), 0.08, "colour"), ((50000, 46000, 42000), 0.25, "positive"), ((30000, 29700, 33000), 0.0, "bw")):
            for seed in range(6):
                self.assertEqual(filmkind.frame(self.picture(base, colour, seed)), want, seed)

    def test_nothing_is_said_of_the_dark_or_of_too_little(self):
        self.assertIsNone(filmkind.frame(self.picture((600, 500, 400), 0.2)))
        self.assertIsNone(filmkind.frame(np.zeros((400, 320, 3))))
        self.assertIsNone(filmkind.frame(np.full((3, 3, 3), 9000)))

    def test_open_light_beside_a_negative_is_no_slide(self):
        end = self.picture((40000, 15600, 10000), 0.2)
        end[:60] = 60000
        self.assertNotEqual(filmkind.frame(end), "positive")

    def test_most_of_the_frames_must_agree(self):
        width = 3840
        kinds = {"slide": ((50000, 46000, 42000), 0.25), "colour": ((40000, 15600, 10000), 0.08)}
        def preview(*names):
            return np.concatenate([np.repeat(self.picture(*kinds[n], seed=i), 12, axis=1) for i, n in enumerate(names)]).astype(np.uint16).ravel()
        windows = [(i * 400, i * 400 + 400, 0, width) for i in range(3)]
        self.assertEqual(filmkind.of(preview("slide", "slide", "colour"), windows, width), "positive")
        self.assertIsNone(filmkind.of(preview("slide", "colour", "colour"), windows[:2], width))
        self.assertIsNone(filmkind.of(preview("slide"), [], width))


if __name__ == "__main__":
    unittest.main()
