"""The street tree as it stood in the town before the bake-off: a tall gum drawn small, thin and grey."""
import bpy

import gum


def build(seed=1):
    return [bpy.data.objects.new("Red gum, first design", gum.Gum(seed, 6.0).mesh("Red gum, first design", gum.slots(False)))]
