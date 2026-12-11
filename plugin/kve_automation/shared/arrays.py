"""Blender's data as numpy arrays: one property of every vertex, face or pixel at once."""

from typing import Protocol, cast, overload

import numpy as np
from bpy.types import Image
from numpy.typing import NDArray

type Floats = NDArray[np.float32 | np.float64]
type Bools = NDArray[np.bool_]
type Scalar = np.float32 | np.float64 | np.int32 | np.bool_  # what the arrays hold. To mypy, np.generic is an Any


class Table(Protocol):
    """Vertices, faces, UVs: a list that gives one property of all its items at once."""

    def __len__(self) -> int: ...
    def foreach_get(self, attr: str, seq: NDArray[Scalar]) -> None: ...
    def foreach_set(self, attr: str, seq: NDArray[Scalar]) -> None: ...


class ImagePixels(Protocol):
    def __len__(self) -> int: ...
    def foreach_get(self, values: NDArray[np.float32]) -> None: ...
    def foreach_set(self, values: NDArray[np.float32]) -> None: ...


@overload
def read(collection: Table, prop: str, width: int = 1) -> NDArray[np.float32]: ...
@overload
def read[S: Scalar](collection: Table, prop: str, width: int = 1, *, dtype: type[S]) -> NDArray[S]: ...
def read[S: Scalar](
    collection: Table, prop: str, width: int = 1, dtype: type[S] | type[np.float32] = np.float32
) -> NDArray[S | np.float32]:
    """Copy one property of every item (vertices, faces, UVs...) into a numpy array."""
    values = np.empty(len(collection) * width, dtype=dtype)
    collection.foreach_get(prop, values)
    return values.reshape(-1, width) if width > 1 else values


def write(collection: Table, prop: str, values: NDArray[Scalar]) -> None:
    """The opposite of read()."""
    collection.foreach_set(prop, values.ravel())


def get_pixels(image: Image) -> NDArray[np.float32]:
    pixels = cast(ImagePixels, image.pixels)
    values = np.empty(len(pixels), dtype=np.float32)
    pixels.foreach_get(values)
    return values


def set_pixels(image: Image, values: NDArray[np.float32]) -> None:
    """The opposite of get_pixels()."""
    cast(ImagePixels, image.pixels).foreach_set(values)
