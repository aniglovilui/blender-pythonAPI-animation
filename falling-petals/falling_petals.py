import bpy
import math
import random

# initial params
CENTER_RADIUS = 2
PETALS_NUMBER = 15
PETAL_LENGTH = 8
PETAL_WIDTH_ANGLE_GRAD = 20

FALLING_RADIUS = 3
FALLING_ANGLE_CHANGE = 45
FALLING_SHIFT = 10

light_location = (-17.0, -64.9, 132.1)
light_rotation = (0.4, -0.13, -0.01)

camera_location = (72.3, -82.9, 40.7)
camera_rotation = (1.3, -0.04, 0.7)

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

def create_material(name: str, 
                    color: tuple[float, float, float, float]) -> bpy.types.Material:
    """Create material for shading.
    Args:
        name: Name of the material,
        color: Color (r, g, b, a).
        
    Returns:
        Created material.
    """
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = color
    return mat

def create_ground(mat_ground: bpy.types.Material) -> bpy.types.Object:
    """Create object for ground.
    Args:
        mat_ground: A material for shading.
    
    Returns:
        Created object plane.
    """
    bpy.ops.mesh.primitive_plane_add(size=1000)
    ground = bpy.context.active_object
    ground.name = "ground"
    ground.rotation_euler.z = -0.458085
    ground.data.materials.append(mat_ground)
    return ground

def create_flower(mat_center: bpy.types.Material, 
                  mat_petal: bpy.types.Material,
                  mat_green: bpy.types.Material) -> None:
    """Create the flower, witch consists of a center, a stem, petals and a leaf.
    Args:
        mat_center: A material for shading center,
        mat_petal: A material for shading petals,
        mat_green: A material for shading leaves and stem.
    """
    # create center   
    center_hight = 0
    bpy.ops.mesh.primitive_uv_sphere_add(radius=CENTER_RADIUS, location=(0, 0, center_hight), scale=(1, 1, 0.5))
    center = bpy.context.active_object
    center.name = "center"
    center.data.materials.append(mat_center)
    
    # create petals
    petal_width_angle = math.radians(PETAL_WIDTH_ANGLE_GRAD)
    petal_width_half_angle = math.radians(PETAL_WIDTH_ANGLE_GRAD / 2)

    delta = math.radians(360 / PETALS_NUMBER)
    petals_binding_radius = 1/3 * CENTER_RADIUS

    def petal_outer_vert(x0, y0, k1, k2, main_angle):
        angle = main_angle + petal_width_half_angle * k2
        x = x0 + (k1 * PETAL_LENGTH) * math.cos(angle)
        y = y0 + (k1 * PETAL_LENGTH) * math.sin(angle)
        z = center_hight
        return [x, y, z]

    for i in range(PETALS_NUMBER):
        main_angle = i*delta
        
        verts = []
        edges = []
        faces = []
        
        x0 = petals_binding_radius * math.cos(main_angle)
        y0 = petals_binding_radius * math.sin(main_angle)
        z0 = center_hight
        verts.append([x0, y0, z0])
     
        k1_arr = [0.8, 0.95, 1, 0.95, 0.8]
        k2_arr = [1, 0.5, 0, -0.5, -1]
        for j in range(len(k1_arr)):
            verts.append(petal_outer_vert(x0, y0, k1_arr[j], k2_arr[j], main_angle))

        faces = [[v for v in range(len(verts))]]

        name = "petal"+str(i+1)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, edges, faces)
        mesh.update()
        
        obj = bpy.data.objects.new(name, mesh)
        view_layer = bpy.context.view_layer
        view_layer.active_layer_collection.collection.objects.link(obj)
        obj.data.materials.append(mat_petal)

    # set parent
    bpy.ops.object.select_all(action='DESELECT')
    center.select_set(True)   
    for i in range(PETALS_NUMBER):
        petal = bpy.data.objects["petal" + str(i+1)]
        petal.select_set(True)  

    bpy.ops.object.parent_set(type='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')

    center.location = (3, 2, 25)
    center.rotation_euler = (math.radians(12), math.radians(12), 0)

    # stem
    verts = [[0, 0, 0], center.location]
    edges = [[0, 1]]
    faces = []
    name = "stem"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, edges, faces)
    mesh.update()

    stem = bpy.data.objects.new(name, mesh)
    view_layer = bpy.context.view_layer
    view_layer.active_layer_collection.collection.objects.link(stem)
    flesh = stem.modifiers.new('Skin', 'SKIN')
    flesh.use_smooth_shade = True
    stem.data.materials.append(mat_green)

    #leaf
    verts = [[0, 0, 0], [-3, 1, 4], [-0.5, -0.2, 1], [4, -5, 8], [0.5, 0.2, 2], [10, 10, 10]]
    edges = []
    faces = [[v for v in range(len(verts))]]
    name = "leaf"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, edges, faces)
    mesh.update()
        
    leaf = bpy.data.objects.new(name, mesh)
    view_layer = bpy.context.view_layer
    view_layer.active_layer_collection.collection.objects.link(leaf)
    leaf.data.materials.append(mat_green)

def setup_animation() -> None:
    """Add animation keyframes for falling petals."""
    #number of falling petals
    moves_num = random.randint(1, PETALS_NUMBER)

    random_petals = list(range(1, PETALS_NUMBER+1))
    random.shuffle(random_petals)
    
    start_frame = 1
    end_frame = 60 * moves_num

    bpy.context.scene.frame_start = start_frame
    bpy.context.scene.frame_end = end_frame
    center = bpy.data.objects["center"]

    for move in range(moves_num):
        
        # clear selection
        bpy.ops.object.select_all(action='DESELECT')

        # select petal
        key = random_petals.pop()
        petal = bpy.data.objects["petal" + str(key)]
        petal.select_set(True) 
        bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
        
        petal.keyframe_insert(data_path="rotation_euler", frame=1+move*60) 
        petal.keyframe_insert(data_path="location", frame=1+move*60)

        ox, oy, oz = center.location
        for frame_num in range(1, 5+1):  
            petal.location.x = ox + FALLING_RADIUS * math.cos(frame_num * 2*math.pi/5) + random.uniform(-FALLING_SHIFT, FALLING_SHIFT)
            petal.location.y = oy + FALLING_RADIUS * math.sin(frame_num * 2*math.pi/5) + random.uniform(-FALLING_SHIFT, FALLING_SHIFT)    
            petal.location.z = oz - frame_num * oz/5
            delta = math.radians(FALLING_ANGLE_CHANGE)
            petal.rotation_euler.x = random.uniform(-delta, delta)
            petal.rotation_euler.y = random.uniform(-delta, delta)
            petal.rotation_euler.z = random.uniform(-delta, delta)
            petal.keyframe_insert(data_path="rotation_euler", frame=(frame_num*12-1)+move*60) 
            petal.keyframe_insert(data_path="location", frame=(frame_num*12-1)+move*60)
                
    bpy.ops.object.select_all(action='DESELECT')

    # setting animation parameters
    bpy.context.scene.frame_set(1)
    bpy.context.scene.render.fps = 30

def main() -> None:
    """Main function."""
    clear_scene()
    
    add_light(light_location, light_rotation)
    add_camera(camera_location, camera_rotation)
    
    mat_center = create_material("CenterMaterial", (0.8, 0.38, 0.01, 1))
    mat_green = create_material("GreenMaterial", (0.2, 0.36, 0.07, 1))
    mat_petal = create_material("PetalMaterial", (0.9, 1, 0.8, 1))
    mat_ground = create_material("GroundMaterial", (0.3, 0.3, 0.05, 1))
    
    create_ground(mat_ground)
    create_flower(mat_center, mat_petal, mat_green)
    
    setup_animation()    

if __name__ == "__main__":
    main()