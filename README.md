# TARDIS • 5.5-inch playset • Revision A

A blue police box with two working inward-opening doors becomes the entrance to a larger console room. The box can face in or out. Set it on its own and install the back panel for display. A hand crank drives the time rotor. A separate motor option and two lights use an Arduino UNO R4 Minima.

This is a tabletop fan build with an original console and wall pattern. The 139.7 mm figure height sets the scale. The control room mixes design eras. This is a digital prototype awaiting its first shop test.

## First print

1. Read [the workshop guide](drawings/TARDIS-55A-Workshop-Guide.pdf). Its page 3 lists quantities. Check a figure at its widest point. At 90° the handles leave 72.45 mm between them. The opening is 173.07 mm high.
2. Import [the model-only 3MF](fabrication/TARDIS-55A-Fit-Kit.3mf) at 100% in Bambu Studio. It includes just the three fit coupons. The test block is 111.47 mm wide. Choose your actual printer, nozzle, plate, material and process. Inspect toolpaths before printing.
3. Print from [the individual STLs](fabrication/STL/) using [the quantities](print-list.csv). Start with the box or the console. Keep the rear wall removable and decide whether to install the motor before gluing the end collars. All parts sit in their intended print orientations.
4. Print [the decals](drawings/TARDIS-55A-Decals.pdf) at actual size. Use the 50 mm line to check printer scaling. Paint, wire slack, adhesive and window film are outside the CAD clearances.

## Choose a build

| Configuration | Prints | Additional items |
|---|---|---|
| Standalone box | 10–19 with two sides and four roof pegs | Two Ø3 × 197 mm pin rods |
| Room | Four unique tiles, ten keys, five walls, two trims | Flat support, removable tape or adhesive |
| Handwheel console | 30–36 and 40–45 | Ø6 × 100 mm axle, adhesive |
| Powered console | Replace 32 with 50 and 51, move 33 to the front | See [firmware](firmware/README.md) and guide pages 8–9 |

The manual build uses 48 printed pieces including the removable back. The docked CAD assembly omits the back and includes the two pins and axle. No figure is supplied. Treat the model as an adult workshop project with small parts, metal pins and moving linkages.

## Files and evidence

- [Assembled room](cad/TARDIS-55A-Assembly.step), [closed police box](cad/TARDIS-55A-Police-box.step) and [motor option](cad/TARDIS-55A-Motor-option.step) are reference assemblies. The motor representation checks the can, boss and spindle only. Use [part STEP files](cad/parts/) for editing. Do not print the combined assemblies as single solids.
- [Print setup](setup/Print-setup.md) gives orientation, material and support guidance. [Hardware list](hardware.csv) separates the options.
- [Validation](validation/motion.json) records separate-part round trips, assembly and motion results together with the numbered reports. The CAD checks cover nominal geometry. No slicer preview, filament calibration, printed joint, figure fit, physical controller, motor or loaded endurance test was performed.
- [Rebuilding](source/README.md) describes the modeling, rendering and documentation sources. [File inventory](manifest.json) records the delivered hashes. The ZIP can be extracted into a new repository.

Doctor Who and the TARDIS belong to their respective rights holders. This independent project has no official affiliation. No rights in third-party names or designs are granted here.
