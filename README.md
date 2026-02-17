# MakeItOld Blender Addon

MakeItOld is a Blender addon that adds realistic wear and tear to selected mesh objects. The addon works in a non-destructive way using modifiers where possible and provides optional material setup for visual aging effects.

## Features

- **Surface Dents**: Adds displacement modifier with clouds texture to create random surface undulations
- **Edge Wear**: Applies bevel modifier with variable width based on edge angle to simulate worn edges
- **Dirt/Cavity Mask**: Uses Blender's built-in Dirty Vertex Colors to create cavity maps
- **Worn Materials**: Creates materials with dirt/dust effects using the cavity mask as a factor
- **Scratch Effects**: Optional scratches that affect roughness and normals
- **Non-Destructive**: Works with modifiers and vertex groups instead of permanently altering geometry
- **Easy Reset**: Remove all MakeItOld effects with a single button

## Installation

1. Download the `makeitold.py` file
2. Open Blender
3. Go to `Edit > Preferences > Add-ons`
4. Click `Install...` button
5. Navigate to and select the `makeitold.py` file
6. Enable the addon by checking the checkbox next to "Object: MakeItOld"
7. The addon panel will appear in the 3D Viewport sidebar under the "Age" tab

## Usage

1. Select one or more mesh objects in Object Mode
2. Press `N` to open the sidebar in the 3D Viewport
3. Go to the "Age" tab
4. Adjust parameters in the various sections:
   - **Surface Dents**: Control displacement strength, size, and randomness
   - **Edge Wear**: Configure bevel width, segments, and whether to limit to sharp edges
   - **Dirt Mask**: Set bleed factor and blur iterations for the cavity map
   - **Material Setup**: Toggle worn material creation and scratch effects
5. Click "Apply to Selected" to apply the effects
6. To remove all effects, click "Reset Effects"

## Parameter Descriptions

### Surface Dents
- **Strength**: How pronounced the dents/bumps appear (0.0-0.1)
- **Size**: Scale of the displacement pattern (0.1-5.0)
- **Seed**: Random seed for the displacement texture

### Edge Wear
- **Width**: How much the edges are beveled (0.001-0.05m)
- **Segments**: Number of segments in the bevel (1-4)
- **Limit to Sharp Edges**: Only apply bevel to sharp edges using vertex group masking

### Dirt Mask
- **Bleed Factor**: How much dirt bleeds into flatter areas (0.0-1.0)
- **Blur Iterations**: Number of times to blur the dirt mask (0-10)

### Material Setup
- **Add Scratches**: Include scratch effects in the worn material

## Technical Details

- The addon creates modifiers with names starting with "MakeItOld_" for easy identification
- Vertex groups created by the addon start with "MakeItOld_"
- Textures created by the addon start with "MakeItOld_"
- Materials are created with names starting with "Worn_"
- The "Reset Effects" button removes all MakeItOld-generated modifiers, vertex groups, and textures

## Compatibility

- Blender 3.0 and above
- Works with any mesh object
- Non-destructive workflow preserves original geometry

## License

This addon is provided as-is with no warranty. Feel free to modify and distribute.