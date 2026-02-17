"""
MakeItOld Blender Addon
=======================

Description:
This addon adds realistic wear and tear to selected mesh objects in a non-destructive way using modifiers
and optional material setup for visual aging.

Features:
1. Dents & Bumps - Adds displacement with clouds texture
2. Edge Wear - Bevel modifier with variable width based on edge angle
3. Dirt / Cavity Mask - Uses Dirty Vertex Colors for cavity mapping
4. Worn Material - Creates materials with dirt/dust effects
5. User-friendly UI panel in 3D Viewport sidebar

Installation:
In Blender: Edit > Preferences > Add-ons > Install... > Select this file

Usage:
1. Select mesh objects
2. Open N-panel in 3D Viewport
3. Go to "Age" tab
4. Adjust parameters
5. Click "Apply to Selected"

Author: Assistant
Version: 1.0.0
"""

import bpy
import bmesh
from mathutils import Vector
import random


bl_info = {
    "name": "MakeItOld",
    "author": "Assistant",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Age",
    "description": "Adds realistic wear and tear to selected mesh objects",
    "warning": "",
    "doc_url": "",
    "category": "Object",
}


class OBJECT_OT_add_makeitold(bpy.types.Operator):
    """Add wear and tear effects to selected mesh objects"""
    bl_idname = "object.add_makeitold"
    bl_label = "Apply MakeItOld Effects"
    bl_options = {'REGISTER', 'UNDO'}

    # Properties that mirror the addon preferences
    use_dents: bpy.props.BoolProperty(
        name="Add Surface Dents",
        description="Add displacement modifier with cloud texture for surface dents",
        default=True
    )
    
    dents_strength: bpy.props.FloatProperty(
        name="Dent Strength",
        description="Strength of the displacement effect",
        default=0.02,
        min=0.0,
        max=0.1
    )
    
    dents_size: bpy.props.FloatProperty(
        name="Dent Size",
        description="Size of the displacement texture",
        default=1.0,
        min=0.1,
        max=5.0
    )
    
    dents_seed: bpy.props.IntProperty(
        name="Dent Seed",
        description="Random seed for displacement texture",
        default=0,
        min=0,
        max=1000
    )
    
    use_edge_wear: bpy.props.BoolProperty(
        name="Add Edge Wear",
        description="Add bevel modifier for worn edges",
        default=True
    )
    
    edge_width: bpy.props.FloatProperty(
        name="Edge Width",
        description="Width of the bevel effect",
        default=0.005,
        min=0.001,
        max=0.05
    )
    
    edge_segments: bpy.props.IntProperty(
        name="Edge Segments",
        description="Number of segments in the bevel",
        default=2,
        min=1,
        max=4
    )
    
    use_edge_vertex_group: bpy.props.BoolProperty(
        name="Use Vertex Group",
        description="Limit bevel to sharp edges using vertex group",
        default=False
    )
    
    use_dirt_mask: bpy.props.BoolProperty(
        name="Create Dirt Mask",
        description="Generate dirty vertex colors for cavity mapping",
        default=True
    )
    
    dirt_bleed: bpy.props.FloatProperty(
        name="Bleed Factor",
        description="How much dirt bleeds into flat areas",
        default=0.0,
        min=0.0,
        max=1.0
    )
    
    dirt_blur_iterations: bpy.props.IntProperty(
        name="Blur Iterations",
        description="Number of iterations to blur the dirt mask",
        default=1,
        min=0,
        max=10
    )
    
    use_material: bpy.props.BoolProperty(
        name="Setup Worn Material",
        description="Create or modify material with dirt/dust effects",
        default=True
    )
    
    use_scratches: bpy.props.BoolProperty(
        name="Add Scratches",
        description="Add scratches to the worn material",
        default=False
    )

    def execute(self, context):
        """Main execution function that processes selected mesh objects"""
        selected_objects = [obj for obj in context.selected_objects if obj.type == 'MESH']
        
        if not selected_objects:
            self.report({'WARNING'}, "No mesh objects selected")
            return {'CANCELLED'}
            
        original_active = context.view_layer.objects.active
        
        for obj in selected_objects:
            # Set the current object as active
            context.view_layer.objects.active = obj
            
            # Apply effects based on user preferences
            if self.use_dents:
                self.add_surface_dents(obj)
                
            if self.use_edge_wear:
                self.add_edge_wear(obj)
                
            if self.use_dirt_mask:
                self.create_dirt_mask(obj)
                
            if self.use_material:
                self.setup_worn_material(obj)
        
        # Restore original active object
        context.view_layer.objects.active = original_active
        
        self.report({'INFO'}, f"Applied MakeItOld effects to {len(selected_objects)} object(s)")
        return {'FINISHED'}
    
    def add_surface_dents(self, obj):
        """Add displacement modifier with cloud texture for dents"""
        # Remove existing displacement modifier if present
        for mod in obj.modifiers:
            if mod.name.startswith("MakeItOld_Displacement"):
                obj.modifiers.remove(mod)
        
        # Create displacement modifier
        disp_mod = obj.modifiers.new(name="MakeItOld_Displacement", type='DISPLACE')
        
        # Create or get the texture
        tex_name = f"MakeItOld_Cloud_{obj.name}"
        if tex_name in bpy.data.textures:
            texture = bpy.data.textures[tex_name]
        else:
            texture = bpy.data.textures.new(tex_name, type='CLOUDS')
        
        texture.noise_scale = self.dents_size
        texture.intensity = 1.0
        
        disp_mod.texture = texture
        disp_mod.strength = self.dents_strength
        disp_mod.mid_level = 0.5
        
        # Set random seed if specified
        if self.dents_seed > 0:
            texture.nabla = Vector((self.dents_seed * 0.01, 0.0, 0.0))
    
    def add_edge_wear(self, obj):
        """Add bevel modifier for worn edges"""
        # Remove existing bevel modifier if present
        for mod in obj.modifiers:
            if mod.name.startswith("MakeItOld_Bevel"):
                obj.modifiers.remove(mod)
        
        # Create bevel modifier
        bevel_mod = obj.modifiers.new(name="MakeItOld_Bevel", type='BEVEL')
        bevel_mod.width = self.edge_width
        bevel_mod.segments = self.edge_segments
        bevel_mod.limit_method = 'ANGLE'
        bevel_mod.angle_limit = 0.785  # ~45 degrees
        
        # If vertex group is requested, create it
        if self.use_edge_vertex_group:
            vg_name = f"MakeItOld_EdgeWear_{obj.name}"
            
            # Remove existing vertex group if present
            if vg_name in obj.vertex_groups:
                obj.vertex_groups.remove(obj.vertex_groups[vg_name])
            
            # Create vertex group
            vg = obj.vertex_groups.new(name=vg_name)
            
            # Get the mesh data
            mesh = obj.data
            
            # Create a bmesh to work with
            bm = bmesh.new()
            bm.from_mesh(mesh)
            bm.edges.ensure_lookup_table()
            
            # Find edges that are sharp (angle > threshold)
            sharp_edges = []
            for edge in bm.edges:
                if edge.smooth == False or len(edge.link_faces) == 1:
                    sharp_edges.append(edge.index)
                elif edge.calc_face_angle() > 0.785:  # 45 degrees
                    sharp_edges.append(edge.index)
            
            # Add vertices of sharp edges to the vertex group with weight 1.0
            for edge_idx in sharp_edges:
                edge = bm.edges[edge_idx]
                for vert in edge.verts:
                    vg.add([vert.index], 1.0, 'REPLACE')
            
            # Free the bmesh
            bm.free()
            
            # Assign the vertex group to the bevel modifier
            bevel_mod.vertex_group = vg.name
            bevel_mod.invert_vertex_group = False
    
    def create_dirt_mask(self, obj):
        """Generate dirty vertex colors for cavity mapping"""
        # Store original mode
        original_mode = bpy.context.object.mode
        
        # Go to object mode
        bpy.ops.object.mode_set(mode='OBJECT')
        
        # Create vertex color layer if not exists
        mesh = obj.data
        vcol_name = "Col"
        if vcol_name not in mesh.vertex_colors:
            mesh.vertex_colors.new(name=vcol_name)
        
        # Set the vertex color layer as active
        mesh.vertex_colors.active = mesh.vertex_colors[vcol_name]
        
        # Run the dirty vertex colors operator
        old_obj = bpy.context.view_layer.objects.active
        bpy.context.view_layer.objects.active = obj
        bpy.ops.paint.vertex_color_dirt(
            blur_strength=1.0,
            blur_iterations=self.dirt_blur_iterations,
            bleed_bias='POSITIVE',
            bleed_positive=self.dirt_bleed,
            bleed_negative=0.0,
            isolate_loops=False
        )
        bpy.context.view_layer.objects.active = old_obj
        
        # Restore original mode
        bpy.ops.object.mode_set(mode=original_mode)
    
    def setup_worn_material(self, obj):
        """Create or modify material with dirt/dust effects"""
        # If object has no material, create one
        if len(obj.data.materials) == 0 or obj.data.materials[0] is None:
            mat_name = f"Worn_{obj.name}"
            if mat_name in bpy.data.materials:
                mat = bpy.data.materials[mat_name]
            else:
                mat = bpy.data.materials.new(name=mat_name)
                mat.use_nodes = True
                # Clear default nodes
                mat.node_tree.nodes.clear()
                
            obj.data.materials.append(mat)
        else:
            mat = obj.data.materials[0]
            if mat is None:
                mat_name = f"Worn_{obj.name}"
                if mat_name in bpy.data.materials:
                    mat = bpy.data.materials[mat_name]
                else:
                    mat = bpy.data.materials.new(name=mat_name)
                    mat.use_nodes = True
                    # Clear default nodes
                    mat.node_tree.nodes.clear()
                    
                obj.data.materials[0] = mat
            else:
                mat.use_nodes = True
        
        # Build the material node tree
        self.build_material_node_tree(mat, obj)
    
    def build_material_node_tree(self, mat, obj):
        """Build the node tree for the worn material"""
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        
        # Clear existing nodes
        nodes.clear()
        
        # Create output node
        output_node = nodes.new(type='ShaderNodeOutputMaterial')
        output_node.location = (400, 0)
        
        # Create main shader (Principled BSDF)
        principled_bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
        principled_bsdf.location = (0, 0)
        principled_bsdf.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1.0)
        principled_bsdf.inputs['Roughness'].default_value = 0.4
        
        # Create mix shader for worn effect
        mix_shader = nodes.new(type='ShaderNodeMixShader')
        mix_shader.location = (200, 0)
        
        # Create worn/dirty shader (Diffuse BSDF)
        dirty_bsdf = nodes.new(type='ShaderNodeBsdfDiffuse')
        dirty_bsdf.location = (0, -200)
        dirty_bsdf.inputs['Color'].default_value = (0.15, 0.1, 0.08, 1.0)  # Dark brown
        
        # Create attribute node to get vertex colors
        attr_node = nodes.new(type='ShaderNodeAttribute')
        attr_node.location = (-200, -100)
        attr_node.attribute_name = "Col"  # Name of vertex color layer
        
        # Create separate RGB node to extract red channel as factor
        sep_rgb = nodes.new(type='ShaderNodeSeparateRGB')
        sep_rgb.location = (0, -100)
        
        # Connect nodes
        links.new(attr_node.outputs['Color'], sep_rgb.inputs['Image'])
        links.new(sep_rgb.outputs['R'], mix_shader.inputs['Fac'])  # Use red channel as mix factor
        links.new(principled_bsdf.outputs['BSDF'], mix_shader.inputs[1])  # Main shader
        links.new(dirty_bsdf.outputs['BSDF'], mix_shader.inputs[2])      # Dirty shader
        links.new(mix_shader.outputs['Shader'], output_node.inputs['Surface'])
        
        # Add scratch effect if enabled
        if self.use_scratches:
            # Create noise texture for scratches
            noise_tex = nodes.new(type='ShaderNodeTexNoise')
            noise_tex.location = (-400, 0)
            noise_tex.inputs['Scale'].default_value = 100.0
            noise_tex.inputs['Detail'].default_value = 10.0
            noise_tex.inputs['Roughness'].default_value = 0.5
            
            # Create bump node for scratches
            bump_node = nodes.new(type='ShaderNodeBump')
            bump_node.location = (-200, 0)
            bump_node.inputs['Strength'].default_value = 0.1
            
            # Connect noise to bump
            links.new(noise_tex.outputs['Fac'], bump_node.inputs['Height'])
            links.new(bump_node.outputs['Normal'], principled_bsdf.inputs['Normal'])
            
            # Also connect noise to roughness for scratch effect
            links.new(noise_tex.outputs['Fac'], principled_bsdf.inputs['Roughness'])


class OBJECT_OT_reset_makeitold(bpy.types.Operator):
    """Remove all MakeItOld effects from selected objects"""
    bl_idname = "object.reset_makeitold"
    bl_label = "Reset MakeItOld Effects"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        selected_objects = [obj for obj in context.selected_objects if obj.type == 'MESH']
        
        if not selected_objects:
            self.report({'WARNING'}, "No mesh objects selected")
            return {'CANCELLED'}
        
        for obj in selected_objects:
            # Remove MakeItOld modifiers
            mods_to_remove = []
            for mod in obj.modifiers:
                if mod.name.startswith("MakeItOld_"):
                    mods_to_remove.append(mod)
            
            for mod in mods_to_remove:
                obj.modifiers.remove(mod)
            
            # Remove MakeItOld vertex groups
            vgs_to_remove = []
            for vg in obj.vertex_groups:
                if vg.name.startswith("MakeItOld_"):
                    vgs_to_remove.append(vg)
            
            for vg in vgs_to_remove:
                obj.vertex_groups.remove(vg)
            
            # Remove MakeItOld textures
            for tex in bpy.data.textures:
                if tex.name.startswith("MakeItOld_") and obj.name in tex.name:
                    bpy.data.textures.remove(tex)
        
        self.report({'INFO'}, f"Removed MakeItOld effects from {len(selected_objects)} object(s)")
        return {'FINISHED'}


class VIEW3D_PT_makeitold_panel(bpy.types.Panel):
    """Creates a Panel in the 3D Viewport sidebar"""
    bl_label = "Age"
    bl_idname = "VIEW3D_PT_makeitold"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Age"

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        
        # Main operator button
        row = layout.row()
        row.operator(OBJECT_OT_add_makeitold.bl_idname, text="Apply to Selected", icon='MODIFIER')
        
        # Reset button
        row = layout.row()
        row.operator(OBJECT_OT_reset_makeitold.bl_idname, text="Reset Effects", icon='X')
        
        layout.separator()
        
        # Surface Dents Section
        box = layout.box()
        row = box.row()
        row.prop(scene, "makeitold_use_dents", text="", icon='TRIA_DOWN' if scene.makeitold_use_dents else 'TRIA_RIGHT')
        row.label(text="Surface Dents")
        row.prop(scene, "makeitold_use_dents", text="")
        
        if scene.makeitold_use_dents:
            col = box.column(align=True)
            col.prop(scene, "makeitold_dents_strength", text="Strength")
            col.prop(scene, "makeitold_dents_size", text="Size")
            col.prop(scene, "makeitold_dents_seed", text="Seed")
        
        # Edge Wear Section
        box = layout.box()
        row = box.row()
        row.prop(scene, "makeitold_use_edge_wear", text="", icon='TRIA_DOWN' if scene.makeitold_use_edge_wear else 'TRIA_RIGHT')
        row.label(text="Edge Wear")
        row.prop(scene, "makeitold_use_edge_wear", text="")
        
        if scene.makeitold_use_edge_wear:
            col = box.column(align=True)
            col.prop(scene, "makeitold_edge_width", text="Width")
            col.prop(scene, "makeitold_edge_segments", text="Segments")
            col.prop(scene, "makeitold_use_edge_vertex_group", text="Limit to Sharp Edges")
        
        # Dirt Mask Section
        box = layout.box()
        row = box.row()
        row.prop(scene, "makeitold_use_dirt_mask", text="", icon='TRIA_DOWN' if scene.makeitold_use_dirt_mask else 'TRIA_RIGHT')
        row.label(text="Dirt Mask")
        row.prop(scene, "makeitold_use_dirt_mask", text="")
        
        if scene.makeitold_use_dirt_mask:
            col = box.column(align=True)
            col.prop(scene, "makeitold_dirt_bleed", text="Bleed Factor")
            col.prop(scene, "makeitold_dirt_blur_iterations", text="Blur Iterations")
        
        # Material Setup Section
        box = layout.box()
        row = box.row()
        row.prop(scene, "makeitold_use_material", text="", icon='TRIA_DOWN' if scene.makeitold_use_material else 'TRIA_RIGHT')
        row.label(text="Material Setup")
        row.prop(scene, "makeitold_use_material", text="")
        
        if scene.makeitold_use_material:
            col = box.column(align=True)
            col.prop(scene, "makeitold_use_scratches", text="Add Scratches")


def update_property(self, context):
    """Update function for properties - updates the scene"""
    pass


def register():
    """Register the addon"""
    bpy.utils.register_class(OBJECT_OT_add_makeitold)
    bpy.utils.register_class(OBJECT_OT_reset_makeitold)
    bpy.utils.register_class(VIEW3D_PT_makeitold_panel)
    
    # Register scene properties
    bpy.types.Scene.makeitold_use_dents = bpy.props.BoolProperty(
        name="Add Surface Dents",
        description="Add displacement modifier with cloud texture for surface dents",
        default=True,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_dents_strength = bpy.props.FloatProperty(
        name="Dent Strength",
        description="Strength of the displacement effect",
        default=0.02,
        min=0.0,
        max=0.1,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_dents_size = bpy.props.FloatProperty(
        name="Dent Size",
        description="Size of the displacement texture",
        default=1.0,
        min=0.1,
        max=5.0,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_dents_seed = bpy.props.IntProperty(
        name="Dent Seed",
        description="Random seed for displacement texture",
        default=0,
        min=0,
        max=1000,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_use_edge_wear = bpy.props.BoolProperty(
        name="Add Edge Wear",
        description="Add bevel modifier for worn edges",
        default=True,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_edge_width = bpy.props.FloatProperty(
        name="Edge Width",
        description="Width of the bevel effect",
        default=0.005,
        min=0.001,
        max=0.05,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_edge_segments = bpy.props.IntProperty(
        name="Edge Segments",
        description="Number of segments in the bevel",
        default=2,
        min=1,
        max=4,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_use_edge_vertex_group = bpy.props.BoolProperty(
        name="Use Vertex Group",
        description="Limit bevel to sharp edges using vertex group",
        default=False,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_use_dirt_mask = bpy.props.BoolProperty(
        name="Create Dirt Mask",
        description="Generate dirty vertex colors for cavity mapping",
        default=True,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_dirt_bleed = bpy.props.FloatProperty(
        name="Bleed Factor",
        description="How much dirt bleeds into flat areas",
        default=0.0,
        min=0.0,
        max=1.0,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_dirt_blur_iterations = bpy.props.IntProperty(
        name="Blur Iterations",
        description="Number of iterations to blur the dirt mask",
        default=1,
        min=0,
        max=10,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_use_material = bpy.props.BoolProperty(
        name="Setup Worn Material",
        description="Create or modify material with dirt/dust effects",
        default=True,
        update=update_property
    )
    
    bpy.types.Scene.makeitold_use_scratches = bpy.props.BoolProperty(
        name="Add Scratches",
        description="Add scratches to the worn material",
        default=False,
        update=update_property
    )


def unregister():
    """Unregister the addon"""
    bpy.utils.unregister_class(OBJECT_OT_add_makeitold)
    bpy.utils.unregister_class(OBJECT_OT_reset_makeitold)
    bpy.utils.unregister_class(VIEW3D_PT_makeitold_panel)
    
    # Unregister scene properties
    del bpy.types.Scene.makeitold_use_dents
    del bpy.types.Scene.makeitold_dents_strength
    del bpy.types.Scene.makeitold_dents_size
    del bpy.types.Scene.makeitold_dents_seed
    del bpy.types.Scene.makeitold_use_edge_wear
    del bpy.types.Scene.makeitold_edge_width
    del bpy.types.Scene.makeitold_edge_segments
    del bpy.types.Scene.makeitold_use_edge_vertex_group
    del bpy.types.Scene.makeitold_use_dirt_mask
    del bpy.types.Scene.makeitold_dirt_bleed
    del bpy.types.Scene.makeitold_dirt_blur_iterations
    del bpy.types.Scene.makeitold_use_material
    del bpy.types.Scene.makeitold_use_scratches


if __name__ == "__main__":
    register()