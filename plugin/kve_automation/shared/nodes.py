"""The nodes of materials: making them, reaching their sockets and links, and the values of the sockets. The stubs
(fake-bpy-module) leave out some of what Blender takes, which the protocols here name."""

from collections.abc import Iterable, Iterator
from typing import Literal, Protocol, cast

from bpy.types import Material, Node, NodeLink, NodeSocket, NodeTree, NodeTreeInterfaceSocket, ShaderNodeGroup

from .data import must

type Color = tuple[float, float, float]  # red, green, blue


class Numbers(Protocol):
    """The value of a colour or vector socket."""

    def __len__(self) -> int: ...
    def __iter__(self) -> Iterator[float]: ...


class ValueSocket(Protocol):
    """A socket whose value is a number, a colour or a vector."""

    default_value: float | Numbers


class Interface(Protocol):
    """The inputs and outputs of a node group."""

    def new_socket(
        self, name: str, *, in_out: Literal["INPUT", "OUTPUT"], socket_type: str
    ) -> NodeTreeInterfaceSocket: ...


def tree_of(mat: Material) -> NodeTree:
    return must(mat.node_tree)


def new_node[N: Node](tree: NodeTree, kind: type[N]) -> N:
    return cast(N, tree.nodes.new(kind.__name__))


def input_of(node: Node, key: str | int) -> NodeSocket:
    return node.inputs[key]


def output_of(node: Node, key: str | int) -> NodeSocket:
    return node.outputs[key]


def links_of(socket: NodeSocket) -> list[NodeLink]:
    return list(must(socket.links))


def get_default(socket: NodeSocket) -> float | Numbers:
    return cast(ValueSocket, socket).default_value


def set_default(socket: NodeSocket, value: float | Color | tuple[float, float, float, float]) -> None:
    """Sets a socket's value: a number, or a colour or a vector, with a colour socket's alpha as the fourth float."""
    cast(ValueSocket, socket).default_value = value


def rgb(values: Iterable[float]) -> Color:
    """Three floats as a colour. More or fewer raise a ValueError."""
    red, green, blue = values
    return red, green, blue


def all_trees(tree: NodeTree | None, seen: list[NodeTree] | None = None) -> list[NodeTree]:
    seen = [] if seen is None else seen
    if tree and tree not in seen:
        seen.append(tree)
        for node in tree.nodes:
            if isinstance(node, ShaderNodeGroup):
                all_trees(node.node_tree, seen)
    return seen
