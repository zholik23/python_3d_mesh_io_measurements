import trimesh
import open3d as o3d
import pymeshlab
import igl
import numpy as np
import os
#import pyglet

# function to compute triangle areas 
def compute_triangle_areas(vertices, faces):
    A = vertices[faces[:, 0]]
    B = vertices[faces[:, 1]]
    C = vertices[faces[:, 2]]
    AB = B - A
    AC = C - A
    cross_prod = np.cross(AB, AC)
    triangle_areas = 0.5 * np.linalg.norm(cross_prod, axis=1)
    return triangle_areas

def check_trimesh(path):
    print(f"--- Trimesh on {path} ---")
    try:
        # Load
        mesh = trimesh.load_mesh(path)
        
        # Calculate
        per_triangle_areas = mesh.area_faces
        total_area = mesh.area
        is_watertight = mesh.is_watertight
        
       
        print(f"First 5 triangle areas: {per_triangle_areas[:5]}")
        print(f"Total Area: {total_area:.4f}")
        print(f"Vertices shape: {mesh.vertices.shape}")
        print(f"Faces shape: {mesh.faces.shape}")
        print(f"Is Watertight: {is_watertight}")
        print(f"Volume: {mesh.volume:.4f}")
        

    except Exception as e:
        print(f"Error: {e}")
    print("")

def check_open3d(path):
    print(f"--- Open3D on {path} ---")
    try:
        # Load
        mesh = o3d.io.read_triangle_mesh(path)
        
        # Calculate
        vertices = np.asarray(mesh.vertices)
        faces = np.asarray(mesh.triangles)
        
        # Custom Area Calculation
        triangle_areas = compute_triangle_areas(vertices, faces)
        total_area = mesh.get_surface_area()
        is_watertight = mesh.is_watertight()

        
        print(f"First 5 triangle areas: {triangle_areas[:5]}")
        print(f"Total Area: {total_area:.4f}")
        print(f"Vertices shape: {vertices.shape}")
        print(f"Faces shape: {faces.shape}")
        print(f"Is Watertight: {is_watertight}")
        print(f"Volume: {mesh.get_volume():.4f}")
       

    except Exception as e:
        print(f"Error: {e}")
    print("")

def check_libigl(path):
    print(f"--- LibIGL on {path} ---")
    try:
        # Load
        v, f = igl.read_triangle_mesh(path)
        
        # Calculate Areas
        areas = igl.doublearea(v, f) / 2.0
        total_area = np.sum(areas)
        
        # Calculate Watertightness
        is_manifold = igl.is_edge_manifold(f)
        boundary = igl.boundary_loop(f)
        is_closed = (len(boundary) == 0)
        is_watertight = is_manifold and is_closed
        
        # Calculate Volume
        v1 = v[f[:, 0]]
        v2 = v[f[:, 1]]
        v3 = v[f[:, 2]]
        cross_prod = np.cross(v2, v3)
        signed_volumes = v1*cross_prod / 6.0
        total_volume = abs(np.sum(signed_volumes))


        print(f"First 5 triangle areas: {areas[:5]}")
        print(f"Total Area: {total_area:.4f}")
        print(f"Vertices shape: {v.shape}")
        print(f"Faces shape: {f.shape}")
        print(f"Is Watertight: {is_watertight}")
        print(f"Volume : {total_volume:.4f}")

    except Exception as e:
        print(f"Error: {e}")
    print("")

def check_pymeshlab(path):

    print(f"--- PyMeshLab on {path} ---")
    try:
        # Load
        ms = pymeshlab.MeshSet()
        ms.load_new_mesh(path)
        out_dict = ms.get_geometric_measures()
        # Calculate Areas, Volume, Watertightness
        m= ms.current_mesh()
        vertices = m.vertex_matrix()
        faces = m.face_matrix()
        # Areas
        areas= compute_triangle_areas(vertices, faces)
        area = out_dict.get('surface_area', 0)
        # Volume
        volume = out_dict.get('mesh_volume', 0)
        # Watertightness
        measures = ms.get_topological_measures()
        boundary_edges = measures['boundary_edges']

        print(f"First 5 triangle areas: {areas[:5]}")
        print(f"Area: {area:.4f}")
        print(f"Vertices shape: {(vertices.shape)}")
        print(f"Faces shape: {(faces.shape)}")
        print(f"Watertight: {boundary_edges == 0}")
        print(f"Volume: {volume:.4f}")

    except Exception as e:

        print(f"Error: {e}")

    print("")
def showmesh(path):
    try:
        mesh = o3d.io.read_triangle_mesh(path)
        mesh.compute_vertex_normals()
        o3d.visualization.draw_geometries([mesh], 
                                          window_name=f"Viewer: {path}",
                                          width=1024, height=768)
    except Exception as e:
        print(f"Visualization error: {e}")

if __name__ == "__main__":
    formats = ["teapot.stl", "Model1.obj", "sphere.ply", "torus.STL","not_convex.obj", "cylinder.stl","monkey.glb","cubevc.glb"] 
    for fmt in formats:
        if os.path.exists(fmt):
            print(f"Testing format: {fmt}")
            print("="*40)
            check_trimesh(fmt)
            check_open3d(fmt)
            check_libigl(fmt)
            check_pymeshlab(fmt)
            #showmesh(fmt)

   # print("\n" + "="*40)
    #print("TEST 1: SOLID MESH (Watertight)")
    #print("="*40)
    #check_trimesh(NORMAL_PATH)
    #check_open3d(NORMAL_PATH)
    #check_libigl(NORMAL_PATH)
    #check_pymeshlab(NORMAL_PATH)
    
   