# Animation with Blender Python API

[Читать на русском](README.ru.md)

A collection of scripts for automatically generating 3D scenes and animations in Blender using Python API.

This work consists of three parts: [Rubik's Cube](#1-rubiks-cube), [System of celestial bodies](#2-system-of-celestial-bodies) and [Falling petals](#3-falling-petals). The following concepts are demonstrated:

- creating basic objects;
- modifying objects;
- modeling complex 3D objects;
- creating and applying materials;
- creating and deleting parent-child relations;
- adding camera and lighting;
- mathematical description of motion trajectories;
- adjusting animation parameters;
- adding keyframes;
- deleting objects and unused data.

## Projects

### 1. Rubik's Cube

**Procedural generation of a 3x3x3 Rubik's cube and animation of rotations of random faces.**
![Rubik's Cube](rubiks-cube/animation-rubiks_cube.gif)

The script automatically creates a 3D model of a Rubik's Cube and animates a sequence of random rotations of its faces.

**How it works**

- The scene is cleaned up, removing all objects and unused data.
- Lighting and a camera with specified parameters are added.
- A metal material is created using the `Principled BSDF`.
- 27 cubes are generated, shaded and placed in space.
- Keyframe animation is implemented: for each move, a layer is randomly selected and rotated by 90° (or -90°) over 60 frames. Animation keys are placed at fixed rotation points, the interpolation is performed by Blender. Animation boundaries and FPS are set.

### 2. System of celestial bodies

**Animation of the Earth, Moon, and satellite moving in elliptical orbits.**
![Solar System](solar-system/animation-solar_system.gif)

The script animates three celestial bodies:

- Earth – rotates around its axis.
- Moon – moves in an elliptical orbit around Earth.
- Conical artificial satellite – moves in an elliptical orbit around the Moon.

**How it works**

- The scene is cleaned up, removing all objects and unused data.
- The sun and camera are added with the specified parameters.
- Celestial bodies are generated and placed in space. The Earth is in the center of the scene, rotating around its axis (Z-axis). The Moon's orbit is elliptic with the Earth at the focal point. The satellite's orbit is described similarly, but the center of the ellipse is tied to the current position of the Moon. In addition, the satellite also rotates around its axis with a period equal to the orbital period.

  The Earth is represented by the icosphere, since in this case its rotation around its axis will be more obvious.

- The animation is constructed frame by frame: for each frame, the coordinates and rotation angle are calculated, then the keys are inserted. For simplicity of implementation, the angular velocity is assumed to be constant. The animation boundaries and FPS are set.

**Addition: Mathematical description of the trajectory**

Parametric equation of an ellipse:

$$
  x(t) = c + a \ \cos t,\\
  y(t) = b \ \sin t.
$$

Where:

$c = \sqrt(a^2 - b^2)$ – the focal length,\
 $a$ – the semi-axis of the ellipse along the $X$ axis,\
 $b$ – the semi-axis of the ellipse along the $Y$ axis,\
 $t$ – a parameter representing the angle of a point on the ellipse at a selected moment in time.

### 3. Falling petals

**Sculpting of a flower and animation of its petals breaking off and falling.**
![Falling Petals](falling-petals/animation-falling_petals.gif)

A procedurally generated flower with petals, a stem, and a leaf. The script generates an animation in which several petals break away from the center and fall chaotically, spinning in the air.

**How it works**

- The scene is cleaned up, removing all objects and unused data.
- A sun and camera with the specified parameters are added.
- Four materials are created: for the center, petals, foliage (stem, leaf), and ground.
- Objects are created for the ground and flower. The ground is a large plane. The flower consists of:
  - Center – a flattened sphere.
  - Petals – generated as individual mesh objects. Each petal is constructed as a polygon with 6 vertices (center + 5 outer points), with coordinates calculated using trigonometric formulas. All petals become children of the center.
  - Stem – a line from the origin to the center, with a `Skin` modifier applied to give it volume.
  - Leaf – a polygon with arbitrary vertices.
- Animation is set:
  - Several petals are randomly selected (their number is also random).
  - Each petal is unlinked from the center (`parent_clear` while preserving the transformation).
  - Animation keys are created for the petal: the petal falls along a helical trajectory, the position and rotation change over 5 steps, the fall coordinates are calculated with the addition of random deviations to give greater realism.
  - Animation boundaries and FPS are set.

**Addition: Mathematical description of the trajectory**

Let:

$(x_0, y_0, z_0)$ – be the coordinates of the flower's center at the moment the petal is torn off;\
$R$ – the radius of the horizontal circular motion;\
$T$ – the number of animation steps;\
$\xi_x, \xi_y$ – independent random variables uniformly distributed over the interval $[-\Delta, +\Delta]$, where $\Delta$ is given.

Then, for $k = 1, 2, \dots, T$ the petal position at time $t_k = \frac{k}{T}$ is determined by the formulas:

$$
x(t_k) = x_0 + R \ \cos(2\pi t_k) + \xi_x,\\
y(t_k) = y_0 + R \ \sin(2\pi t_k) + \xi_y,\\
z(t_k) = z_0 - z_0 \cdot t_k.
$$

## Requirements

- Blender 3.0 and above. Uses the built-in Python API.

## Launch

Each script can be launched from the command line (Blender must be added to your PATH):

```bash
blender --python path/to/script.py
```

Or directly from the Blender interface: (Open Blender -> Text Editor -> Open filename.py -> Press `Run Script` or `Alt+P`).

## Configuration parameters

There is a block of constants at the beginning of each file. By changing these parameters you can control the appearance and/or motion characteristics of certain objects in the scene.

In all projects you can adjust characteristics for camera and light:

- light_location
- light_rotation
- camera_location
- camera_rotation

There are olso some special constants for each case, they are listed bellow.

For [Rubik's Cube](#1-rubiks-cube):

- BASE_CUBE_SIDE – size of the base cubes
- GAP – gap between cubes
- MOVES_NUMBER – number of moves

For [System of celestial bodies](#2-system-of-celestial-bodies):

- EARTH_RADIUS – size of the Earth
- SPEED_EARTH – angular velocity of the Earth
- MOON_ORBIT_RADIUS_A – semi-major axis of the lunar orbital ellipse
- MOON_ORBIT_RADIUS_B – semi-minor axis of the lunar orbital ellipse
- MOON_RADIUS – size of the Moon
- SPEED_MOON – angular velocity of the Moon
- SAT_ORBIT_RADIUS_A – semi-major axis of the satellite's orbital ellipse
- SAT_ORBIT_RADIUS_B – semi-minor axis of the satellite's orbital ellipse
- SPEED_SAT – angular velocity of the sattelite

For [Falling petals](#3-falling-petals):

- CENTER_RADIUS – radius of center of the flower
- PETALS_NUMBER – number of petals
- PETAL_LENGTH – length of petals
- PETAL_WIDTH_ANGLE_GRAD – width of petal in degrees
- FALLING_RADIUS – the radius of the falling trajectory
- FALLING_ANGLE_CHANGE – the maximum deviation of the petal plane angle relative to its initial position
- FALLING_SHIFT – the maximum shift applied along the X and Y axes
