#!/bin/sh
# Builds the plan twice: once for the browser version, once for Blender.
cd "$(dirname "$0")/.." && node model/scene.mjs | head -3 && FOR=blender node model/scene.mjs | sed -n 3p
