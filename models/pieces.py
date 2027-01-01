"""The separate closed pieces of a model, and what is inside them. Used by check.py and bake.py."""
import copy
import itertools
import re
from collections import Counter

import bpy
import bmesh  # only there once bpy is
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from moves import BONES


def shells(mesh):
    """The separate closed pieces of a mesh."""
    todo = set(mesh.faces)
    while todo:
        stack, piece = [todo.pop()], []
        while stack:
            face = stack.pop()
            piece.append(face)
            for edge in face.edges:
                for other in edge.link_faces:
                    if other in todo:
                        todo.remove(other)
                        stack.append(other)
        yield piece


class Piece:
    def __init__(self, name, faces, mark, bones=()):
        index, self.points, self.faces, self.origin = {}, [], [], [f[mark] for f in faces]
        for f in faces:
            for v in f.verts:
                if v not in index:
                    index[v] = len(self.points)
                    self.points.append(v.co.copy())
            self.faces.append([index[v] for v in f.verts])
        self.name = name
        # For a skin: which bones each point follows, as moves.py writes it.
        self.nine = [[x for layer in bones for x in v[layer]] for v in index] if bones else None
        self.low = Vector(min(p[i] for p in self.points) for i in range(3))
        self.high = Vector(max(p[i] for p in self.points) for i in range(3))
        sides = Counter(frozenset(p) for f in self.faces for p in zip(f, f[1:] + f[:1]))
        self.closed = all(n == 2 for n in sides.values())
        self.tree = BVHTree.FromPolygons(self.points, self.faces)

    def moved(self, matrix, points=None):
        """The same piece somewhere else, or with its points there."""
        p = copy.copy(self)
        p.points = [matrix @ v for v in self.points] if points is None else [Vector(v) for v in points]
        p.low, p.high = (Vector(f(v[i] for v in p.points) for i in range(3)) for f in (min, max))
        p.tree = BVHTree.FromPolygons(p.points, p.faces)
        p.__dict__.pop("outline", None)
        return p

    def near(self, o):
        return all(self.low[i] <= o.high[i] and o.low[i] <= self.high[i] for i in range(3))

    def mesh(self):
        m = bpy.data.meshes.new("m")
        m.from_pydata(self.points, [], self.faces)
        return m

    def holds(self, p):
        """Whether a point is inside: how many walls a ray goes through."""
        votes = 0
        for way in (Vector((0.577, 0.211, 0.789)), Vector((-0.311, 0.871, 0.379)), Vector((0.131, -0.427, -0.895))):
            at, hits = p, 0
            while hits < 64:
                spot, _, _, _ = self.tree.ray_cast(at, way)
                if spot is None:
                    break
                hits, at = hits + 1, spot + way * 1e-5
            votes += hits % 2
        return votes >= 2

    def contains(self, p):
        return all(self.low[i] < p[i] < self.high[i] for i in range(3)) and self.holds(p)


def pieces_of(o):
    """The pieces of an object, where they are in the model."""
    b = bmesh.new()
    b.from_mesh(o.data)
    b.transform(o.matrix_world)
    # Welding makes some faces again, with other numbers: each one carries the number it had in the object.
    mark = b.faces.layers.int.new("origin")
    for i, face in enumerate(b.faces):
        face[mark] = i
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=3e-5)
    name = re.sub(r"(_\d+)?(\.\d+)?$", "", o.name)
    bones = [layer for layer in (b.verts.layers.float_vector.get(n) for n in BONES) if layer]
    result = [Piece(name, faces, mark, bones) for faces in shells(b)]
    b.free()
    return result


WAYS = [Vector(w).normalized() for w in itertools.product((-1, 0, 1), repeat=3) if any(w)]


def drop_hidden(objects):
    """Deletes the faces that are wholly inside another piece: nobody sees them, and they would take room in the texture."""
    for o in objects:
        if o.data.users > 1:
            o.data = o.data.copy()  # copies of a part share one mesh, and each has its own surroundings
    pieces = [(o, p) for o in objects for p in pieces_of(o)]
    doomed, points, kept, total = {}, [], [], 0
    for owner, p in pieces:
        around = [q for _, q in pieces if q is not p and q.closed and p.near(q)]
        start = len(points)
        points += p.points
        for face, index in zip(p.faces, p.origin):
            total += 1
            corners = [p.points[i] for i in face]
            middle = sum(corners, Vector()) / len(corners)
            spots = [middle] + [c.lerp(middle, 0.02) for c in corners] + [a.lerp(b, 0.5).lerp(middle, 0.02) for a, b in zip(corners, corners[1:] + corners[:1])]
            if any(all(q.contains(s) for s in spots) for q in around):
                doomed[owner, index] = middle
            else:
                kept.append([start + i for i in face])
    # Whoever can see the sky from there can be seen: those stay, whatever the walls said.
    left = BVHTree.FromPolygons(points, kept)
    gone = {key for key, middle in doomed.items() if all(left.ray_cast(middle, way)[0] for way in WAYS)}
    for o in {owner for owner, _ in gone}:
        b = bmesh.new()
        b.from_mesh(o.data)
        b.faces.ensure_lookup_table()
        bmesh.ops.delete(b, geom=[b.faces[i] for owner, i in gone if owner is o], context="FACES")
        b.to_mesh(o.data)
        b.free()
    return len(gone) / max(1, total)
