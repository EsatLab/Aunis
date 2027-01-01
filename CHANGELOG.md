# Changelog

## Version 1.0.0

- Added new functions to the scan namespace.
- Generate the command reference, Python API and offline manual with Sphinx.

## Version 0.92

- Added Python API functionality
- Removed support for external TCP interfaces
- Updated the manual

## Version 0.73

- Added new module: 
    - Atom Pick Up: Allows atom pick-up by adjusting the tip height and applying a voltage pulse.
- Updated the manual

## Version 0.62

- Renamed command: atomtrack.TrackSet to atomtrack.CtrlSet
- Added new commands: 
    - Atom tracking: atomtrack.DriftMeasSet, atomtrack.DriftComp
- Updated the manual

## Version 0.6

- Implemented list definition and list iteration
- Fixed a bug in the xy.Set command
- Added new commands: 
    - Bias Spectroscopy: biasSpec.SweepsSet, biasSpec.PointsSet
    - Lock-In: lockin.ModSet, 
    - General: list, for loops
- Updated the manual

## Version 0.41

- Changed the interface for communication to nanonis_spm
- Support for nested loops added
- Command structure modified
- Syntax checker added