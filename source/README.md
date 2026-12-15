# Recreate the Rev A geometry

Use a copy of this project to keep the original exports. The model is in source/model.py with source/parameters.json. The reference grid retains the earlier 3.75-inch proportions and the generator multiplies it by 5.5/3.75 at export. Hardware dimensions with mm in the key stay in absolute mm. The delivered models are already sized for 5.5 inches. Do not apply another scale factor.

The Python build used CPython 3.12, CadQuery 2.7.0, cadquery-ocp 7.8.1.1.post1, ezdxf 1.4.5 and NumPy 2.3.5. Use a clean virtual environment. Run from the repository root.

```sh
python3 -m pip install -r source/requirements.txt
python3 -B source/model.py
python3 -B source/check.py
```

The model command accepts optional space-separated part IDs, for example 10 13 14 15. It creates STEP/STL files and the numbered JSON geometry reports. The check command needs every numbered report. It re-imports solids, constructs the three reference assemblies and fit kit, tests nominal motion and records validation/motion.json. Each STL uses its own print coordinates. To place one, apply the specified print_to_local matrix, then the assembly placement rotations about X and Z in degrees, then translation in millimetres. Closed-display part 12 and motor parts 50–51 are placed in check.py.

## Recreate the views and printed material

Use the regular and bold DM Sans, DM Mono regular, Barlow Condensed bold and Bebas Neue regular fonts. ART_FONTS points to the common font root, with the file names and subdirectories listed in graphics.py. The supplied PDFs embed font subsets. Blender 4.3.2 with CPU Cycles was used. The render script reads the actual individual STL files. The STEP assemblies do not include paint or artwork. ART_TEMP selects the temporary artwork directory.

```sh
python3 -B source/graphics.py
SAMPLES=64 blender -b -P source/render.py -- hero
SAMPLES=32 SCALE=90 blender -b -P source/render.py -- floor shell works box doors open console
python3 -B source/guide.py
```

Rev A includes manually placed details and printed annotations intended for these dimensions. A change to proportions, hardware or process requires checking all matching locations, figures, probes, wiring, caption values and decals and issuing a new revision. These commands regenerate design outputs. They do not update the archived release manifest or certify a changed build.
