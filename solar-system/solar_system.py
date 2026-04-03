import bpy
import math

# initial params
EARTH_RADIUS = 7
SPEED_EARTH = 2

MOON_ORBIT_RADIUS_A = 40
MOON_ORBIT_RADIUS_B = 38
MOON_RADIUS = 3
SPEED_MOON = 1

SAT_ORBIT_RADIUS_A = 10
SAT_ORBIT_RADIUS_B = 9
SPEED_SAT = 4

light_location = (0.0, 100.0, 0.0)
light_rotation = (-1.58, 0, 0) # rotation_euler.x = math.radians(-90)

camera_location = (96.2, 125.2, 107.1)
camera_rotation = (0.9, -0.1, 2.6)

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

def create_earth() -> bpy.types.Object:
    """Create object for the earth.
    Returns:
        Created object.
    """
    bpy.ops.mesh.primitive_ico_sphere_add(radius=EARTH_RADIUS, location=(0, 0, 0))
    earth = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    return earth

def create_moon() -> bpy.types.Object:
    """Create object for the moon.
    Returns:
        Created object.
    """
    bpy.ops.mesh.primitive_uv_sphere_add(radius=MOON_RADIUS, location=(MOON_ORBIT_RADIUS_A, 0, 0))
    moon = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    return moon

def create_satellite() -> bpy.types.Object:
    """Create object for the cone satellite.
    Returns:
        Created object.
    """
    sat_start_location = MOON_ORBIT_RADIUS_A + SAT_ORBIT_RADIUS_A
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=1.2, radius2=0, depth=2.4, location=(sat_start_location, 0, 0))
    sat = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    sat.rotation_euler = (math.radians(-45), math.radians(45), 0)
    return sat

def setup_animation(earth: bpy.types.Object,
                    moon: bpy.types.Object,
                    sat: bpy.types.Object) -> None:
    """Add animation keyframes for selestial bodies' rotation.
    
    Args:
        earth: Object that represents the earth,
        moon: Object that represents the moon,
        sat: Object that represents the satellite.
    """
    start_frame = 1
    end_frame = 360

    bpy.context.scene.frame_start = start_frame
    bpy.context.scene.frame_end = end_frame

    c_moon = math.sqrt(MOON_ORBIT_RADIUS_A**2 - MOON_ORBIT_RADIUS_B**2) # focal distance
    c_sat = math.sqrt(SAT_ORBIT_RADIUS_A**2 - SAT_ORBIT_RADIUS_B**2)
    theta_earth = math.radians(SPEED_EARTH) # speed in radians
    theta_moon = math.radians(SPEED_MOON) 
    theta_sat = math.radians(SPEED_SAT)

    delta = 1
    for i in range(start_frame, end_frame+1, delta):
        # earth rotation
        earth.rotation_euler.z = i * theta_earth
        earth.keyframe_insert(data_path="rotation_euler", frame=i+1) 
        
        # moon rotation
        cur_angle_moon = i * theta_moon 
        cur_angle_sat = i * theta_sat
        moon.location.x = c_moon + MOON_ORBIT_RADIUS_A * math.cos(cur_angle_moon) 
        moon.location.y = MOON_ORBIT_RADIUS_B * math.sin(cur_angle_moon)  
        moon.keyframe_insert(data_path="location", frame=i+1) 
        
        # satellite rotation
        sat.location.x = c_sat + SAT_ORBIT_RADIUS_A * math.cos(cur_angle_sat) + moon.location.x 
        sat.location.y = SAT_ORBIT_RADIUS_B * math.sin(cur_angle_sat) + moon.location.y  
        sat.rotation_euler.z = i * theta_sat
        sat.keyframe_insert(data_path="location", frame=i+1)
        sat.keyframe_insert(data_path="rotation_euler", frame=i+1) 

    # setting animation parameters
    bpy.context.scene.frame_set(1)
    bpy.context.scene.render.fps = 30

def main() -> None:
    """Main function."""
    clear_scene()
    
    add_light(light_location, light_rotation)
    add_camera(camera_location, camera_rotation)
    
    earth = create_earth()
    moon = create_moon()
    sat = create_satellite()
    
    setup_animation(earth, moon, sat)    

if __name__ == "__main__":
    main()