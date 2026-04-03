import bpy
import math
import random

# initial params
BASE_CUBE_SIDE = 2 
GAP = 0.5 # gap between cubes
MOVES_NUMBER = 4 # number of moves

light_location = (-12.6, -19.8, 9.6)
light_rotation = (1.2, -0.7, -0.4)

camera_location = (21.6, -34.8, 12.4)
camera_rotation = (1.29, 0.05, 0.56)

def clear_scene() -> None:
    """Delete all existing objects from the scene."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    bpy.ops.outliner.orphans_purge()

def add_light(location: tuple[float, float, float],
              rotation: tuple[float, float, float]) -> bpy.types.Object:
    """Add light to the scene on provided params.

    Args:
        location: Coordinats (x, y, z),
        rotation: Euler rotation coordinates (x, y, z).

    Returns:
        Created object.
    """
    bpy.ops.object.light_add(type='SUN')
    sun = bpy.context.active_object
    sun.location = location
    sun.rotation_euler = rotation
    return sun

def add_camera(location: tuple[float, float, float],
               rotation: tuple[float, float, float]) -> bpy.types.Object:
    """Add camera to the scene on provided params.

    Args:
        location: Coordinats (x, y, z),
        rotation: Euler rotation coordinates (x, y, z).

    Returns:
        Created object.
    """
    bpy.ops.object.camera_add()
    camera = bpy.context.active_object
    camera.location = location
    camera.rotation_euler = rotation
    return camera

def create_material() -> bpy.types.Material:
    """Create metallic material for shading.

    Returns:
        Created material.
    """
    mat = bpy.data.materials.new(name="MetallicMaterial")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.8, 0.8, 0.8, 1)
    mat.node_tree.nodes["Principled BSDF"].inputs[1].default_value = 0.5
    mat.node_tree.nodes["Principled BSDF"].inputs[2].default_value = 0.8
    return mat

def create_rubiks_cube(mat: bpy.types.Material) -> list:
    """Create all base cubes for Rubik's cube.
    
        Args:
            mat: Shading material.
            
        Returns:
            List of 9 cube layers, each layer is a tuple of base cube numbers.
    """
    each_axis_centers_locations = [- BASE_CUBE_SIDE - GAP, 0, BASE_CUBE_SIDE + GAP]          
    n = 1
    for k in each_axis_centers_locations:
        for j in each_axis_centers_locations:
            for i in each_axis_centers_locations:
                bpy.ops.mesh.primitive_cube_add(size=BASE_CUBE_SIDE, location=(i, j, k))
                cube = bpy.context.active_object
                cube.name = "cube"+str(n)
                cube.data.materials.append(mat)
                n += 1

    # define layers for rotation            
    layers = [
                (1, 4, 7, 10, 13, 16, 19, 22, 25),    # -1x   0
                (2, 5, 8, 11, 14, 17, 20, 23, 26),    #  0x   1
                (3, 6, 9, 12, 15, 18, 21, 24, 27),    #  1x   2
                (1, 2, 3, 10, 11, 12, 19, 20, 21),    # -1y   3
                (4, 5, 6, 13, 14, 15, 22, 23, 24),    #  0y   4
                (7, 8, 9, 16, 17, 18, 25, 26, 27),    #  1y   5
                (1, 2, 3, 4, 5, 6, 7, 8, 9),          # -1z   6
                (10, 11, 12, 13, 14, 15, 16, 17, 18), #  0z   7
                (19, 20, 21, 22, 23, 24, 25, 26, 27)  #  1z   8
    ]   
    return layers

def setup_animation(layers: list) -> None:
    """Add animation keyframes for rotating layers.
    
        Args:
            layers: List of cube layers.
    """
    start_frame = 1
    end_frame = 60 * MOVES_NUMBER

    bpy.context.scene.frame_start = start_frame
    bpy.context.scene.frame_end = end_frame

    def layer_rotation_keys(key):
        if   key in [0, 1, 2]: return 'X'
        elif key in [3, 4, 5]: return 'Y'
        elif key in [6, 7, 8]: return 'Z'
        else: return 'X' 

    for move in range(MOVES_NUMBER):
        
        # clear selection
        bpy.ops.object.select_all(action='DESELECT')

        # select layer
        layer_num = random.randint(0, 8)
        object_names = ["cube"+str(cube_num) for cube_num in layers[layer_num]]
        for name in object_names:
            obj = bpy.data.objects[name]
            obj.select_set(True)
            obj.keyframe_insert(data_path="rotation_euler", frame=1+move*60) 
            obj.keyframe_insert(data_path="location", frame=1+move*60)

        # rotation
        sign_theta = (-1)**random.randint(0, 1) # define direction
        theta = sign_theta * math.radians(18) 
        rotation_axis = layer_rotation_keys(layer_num) # define axis
        for frame_num in range(1, 5+1):              
            bpy.ops.transform.rotate(value=theta, orient_axis=rotation_axis)
            for name in object_names:
                obj = bpy.data.objects[name]
                obj.keyframe_insert(data_path="rotation_euler", frame=(frame_num*12-1)+move*60) 
                obj.keyframe_insert(data_path="location", frame=(frame_num*12-1)+move*60)
        bpy.ops.transform.rotate(value=math.radians((-1)*sign_theta*90), orient_axis=rotation_axis)

        for name in object_names:
            obj = bpy.data.objects[name]
            obj.keyframe_insert(data_path="rotation_euler", frame=60+move*60) 
            obj.keyframe_insert(data_path="location", frame=60+move*60)
                
    bpy.ops.object.select_all(action='DESELECT')

    # set animation parameters
    bpy.context.scene.frame_set(1)
    bpy.context.scene.render.fps = 30

def main() -> None:
    """Main function."""
    clear_scene()
    
    add_light(light_location, light_rotation)
    add_camera(camera_location, camera_rotation)
    shading_material = create_material()
    cube_layers = create_rubiks_cube(shading_material)
    setup_animation(cube_layers)

if __name__ == "__main__":
    main()