import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np

# Example data: [center_x, center_y, center_z, length, width, height]

data = [['P-231', [194.5, 156.0, 34.0], [49.0, 96.0, 68.0]], ['P-102', [138.0, 161.0, 35.0], [64.0, 106.0, 70.0]], ['P-75', [186.5, 260.5, 37.0], [43.0, 85.0, 74.0]], ['P-4', [78.0, 162.0, 37.5], [56.0, 108.0, 75.0]], ['P-79', [134.0, 261.0, 37.5], [62.0, 86.0, 75.0]], ['P-348', [75.0, 262.5, 38.5], [56.0, 89.0, 77.0]], ['P-65', [25.0, 163.0, 39.0], [50.0, 110.0, 78.0]], ['P-186', [23.5, 264.5, 42.0], [47.0, 93.0, 84.0]], ['P-377', [173.0, 52.5, 50.5], [88.0, 105.0, 101.0]], ['P-347', [102.5, 52.5, 51.0], [53.0, 105.0, 102.0]], ['P-8', [38.0, 54.0, 52.5], [76.0, 108.0, 105.0]], ['P-218', [214.5, 153.0, 106.5], [59.0, 90.0, 77.0]], ['P-287', [42.0, 157.5, 121.0], [84.0, 99.0, 86.0]], ['P-51', [112.5, 156.5, 118.0], [57.0, 97.0, 86.0]], ['P-298', [163.0, 153.5, 113.0], [44.0, 91.0, 86.0]], ['P-246', [98.5, 248.0, 128.0], [61.0, 60.0, 102.0]], ['P-195', [165.0, 246.5, 126.0], [72.0, 57.0, 102.0]], ['P-56', [34.0, 250.5, 138.5], [68.0, 65.0, 109.0]], ['P-80', [222.5, 276.0, 116.5], [43.0, 44.0, 85.0]], ['P-337', [185.0, 51.0, 139.5], [40.0, 102.0, 77.0]], ['P-332', [136.5, 51.5, 141.5], [57.0, 103.0, 79.0]], ['P-245', [81.5, 52.5, 145.0], [53.0, 105.0, 80.0]], ['P-281', [27.5, 52.5, 147.0], [55.0, 105.0, 84.0]], ['P-389', [216.5, 155.5, 181.0], [49.0, 95.0, 72.0]], ['P-227', [162.5, 156.0, 197.5], [59.0, 96.0, 73.0]], ['P-321', [97.5, 157.0, 203.0], [71.0, 98.0, 78.0]], ['P-247', [31.0, 157.0, 203.5], [62.0, 98.0, 79.0]], ['P-44', [180.0, 242.5, 197.0], [84.0, 49.0, 40.0]], ['P-380', [107.0, 246.0, 199.5], [62.0, 56.0, 41.0]], ['P-96', [203.5, 42.0, 203.0], [65.0, 84.0, 50.0]], ['P-398', [119.5, 42.5, 211.0], [103.0, 85.0, 52.0]], ['P-225', [34.0, 46.5, 216.0], [68.0, 93.0, 54.0]], ['P-37', [38.0, 247.5, 218.5], [76.0, 59.0, 51.0]]]

dim = {'x': 244.0, 'y': 318.0, 'z': 244.0}

packages = [lst[1] + lst[2] for lst in data]
# Create the plot
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

# Function to create a cuboid at a specific center with length, width, and height
def create_cuboid(center, length, width, height):
    # Calculate the 8 corners of the cuboid
    x, y, z = center
    l, w, h = length / 2, width / 2, height / 2  # Half sizes

    # Define the corners of the cuboid
    corners = [
        [x - l, y - w, z - h], [x + l, y - w, z - h], [x + l, y + w, z - h], [x - l, y + w, z - h],  # Bottom
        [x - l, y - w, z + h], [x + l, y - w, z + h], [x + l, y + w, z + h], [x - l, y + w, z + h]   # Top
    ]
    
    # List of sides of the cuboid
    faces = [
        [corners[0], corners[1], corners[2], corners[3]],  # Bottom
        [corners[4], corners[5], corners[6], corners[7]],  # Top
        [corners[0], corners[1], corners[5], corners[4]],  # Front
        [corners[2], corners[3], corners[7], corners[6]],  # Back
        [corners[0], corners[3], corners[7], corners[4]],  # Left
        [corners[1], corners[2], corners[6], corners[5]]   # Right
    ]
    
    # Create 3D polygons (faces) from the corners
    return Poly3DCollection(faces, facecolors='cyan', linewidths=1, edgecolors='r', alpha=0.5)

# Add each cuboid to the plot
for package in packages:
    center, length, width, height = package[:3], package[3], package[4], package[5]
    cuboid = create_cuboid(center, length, width, height)
    ax.add_collection3d(cuboid)

# Set the limits for the plot
ax.set_xlim([0, dim['x']])
ax.set_ylim([0, dim['y']])
ax.set_zlim([0, dim['z']])

plt.show()
