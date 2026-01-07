import trimesh
import open3d as o3d
import pymeshlab
import igl
import numpy as np
import os

# Пути к файлам
NORMAL_PATH = "Model1.obj"
HOLE_PATH = "Model1.obj"

def create_models():
    """Создает тестовые модели: целую и с дыркой."""
    # 1. Целый куб 1x1x1 (Volume=1.0, Area=6.0)
    mesh = trimesh.creation.box(extents=(1,1,1))
    mesh.export(NORMAL_PATH)
    
    # 2. Куб с дыркой (удаляем один треугольник)
    mesh.faces = mesh.faces[1:] 
    mesh.export(HOLE_PATH)
    print(f"Generated test models: {NORMAL_PATH} and {HOLE_PATH}")

def check_trimesh(path):
    print(f"--- Trimesh on {path} ---")
    try:
        mesh = trimesh.load(path)
        is_watertight = mesh.is_watertight
        print(f"Is Watertight: {is_watertight}")
        print(f"Area: {mesh.area:.4f}")
        
        # Trimesh пытается считать объем всегда, используя разные методы
        if is_watertight:
            print(f"Volume: {mesh.volume:.4f}")
        else:
            # Для отчета: Trimesh может вернуть приближенное значение или Convex Hull
            print(f"Volume (Non-watertight): {mesh.volume:.4f}") 
    except Exception as e:
        print(f"Error: {e}")
    print("")

def check_open3d(path):
    print(f"--- Open3D on {path} ---")
    try:
        mesh = o3d.io.read_triangle_mesh(path)
        is_watertight = mesh.is_watertight()
        print(f"Is Watertight: {is_watertight}")
        print(f"Area: {mesh.get_surface_area():.4f}")
        
        # Open3D строг к топологии
        if is_watertight:
            print(f"Volume: {mesh.get_volume():.4f}")
        else:
            # Обычно возвращает ошибку или 0
            print(f"Volume (Non-watertight): {mesh.get_volume():.4f}")
    except Exception as e:
        print(f"Error: {e}")
    print("")

def check_libigl(path):
    print(f"--- LibIGL on {path} ---")
    try:
        v, f = igl.read_triangle_mesh(path)
        
        # 1. Площадь
        dbl_area = igl.doublearea(v, f)
        total_area = np.sum(dbl_area) / 2.0
        print(f"Area: {total_area:.4f}")
        
        # 2. Объем (Custom Implementation: Signed Volume)
        # V = 1/6 * sum( p1 . (p2 x p3) )
        v1 = v[f[:, 0]]
        v2 = v[f[:, 1]]
        v3 = v[f[:, 2]]
        cross_prod = np.cross(v2, v3)
        signed_volumes = np.einsum('ij,ij->i', v1, cross_prod) / 6.0
        total_volume = np.sum(signed_volumes)
        
        # Берем абсолютное значение, так как ориентация граней может влиять на знак
        print(f"Volume (Custom Math): {abs(total_volume):.4f}")
        
    except Exception as e:
        print(f"Error: {e}")
    print("")

def check_pymeshlab(path):
    print(f"--- PyMeshLab on {path} ---")
    try:
        ms = pymeshlab.MeshSet()
        ms.load_new_mesh(path)
        
        # ИСПОЛЬЗУЕМ НАЙДЕННУЮ ФУНКЦИЮ
        out_dict = ms.get_geometric_measures()
        
        # Ключи могут немного отличаться, используем .get() для безопасности
        area = out_dict.get('surface_area', 0)
        volume = out_dict.get('mesh_volume', 0)
        
        print(f"Area: {area:.4f}")
        print(f"Volume: {volume:.4f}")
        
    except Exception as e:
        print(f"Error: {e}")
    print("")

if __name__ == "__main__":
    #create_models()
    
    print("\n" + "="*40)
    print("TEST 1: SOLID MESH (Watertight)")
    print("Expected: Area ~ 6.0, Volume ~ 1.0")
    print("="*40)
    check_trimesh(NORMAL_PATH)
    check_open3d(NORMAL_PATH)
    check_libigl(NORMAL_PATH)
    check_pymeshlab(NORMAL_PATH)
    
    print("\n" + "="*40)
    print("TEST 2: HOLEY MESH (Limitation Analysis)")
    print("We removed 1 triangle. Volume should be WRONG or FAIL.")
    print("="*40)
    check_trimesh(HOLE_PATH)
    check_open3d(HOLE_PATH)
    check_libigl(HOLE_PATH)
    check_pymeshlab(HOLE_PATH)