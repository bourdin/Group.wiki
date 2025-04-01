import pyvista
from dolfinx import plot

def plotMesh(domain):
    ''' 
        uses pyvista to plot a 2D mesh
    '''
    tdim = domain.topology.dim
    domain.topology.create_connectivity(2, 2)
    topology, cell_types, geometry = plot.vtk_mesh(domain, dim=2)
    grid = pyvista.UnstructuredGrid(topology, cell_types, geometry)
    plotter = pyvista.Plotter()
    plotter.add_mesh(grid, show_edges=True)
    plotter.view_xy()
    if not pyvista.OFF_SCREEN:
        plotter.show()
    else:
        print("Something is wrong, cannot plot")
    return

def plotScalarField(u):
    '''
       basic 2D plot of a scalar field over a mesh
    '''
    V = u.function_space
    u_topology, u_cell_types, u_geometry = plot.vtk_mesh(V)
    u_grid = pyvista.UnstructuredGrid(u_topology, u_cell_types, u_geometry)
    u_grid.point_data["u"] = u.x.array.real
    u_grid.set_active_scalars("u")
    u_plotter = pyvista.Plotter()
    u_plotter.add_mesh(u_grid, show_edges=True,cmap="coolwarm")
    u_plotter.view_xy()
    if not pyvista.OFF_SCREEN:
        u_plotter.show()
    else:
        print("Something is wrong, cannot plot")
    return

def plotScalarField3D(u):
    '''
       basic 2D plot of a scalar field over a mesh
    '''
    V = u.function_space
    u_topology, u_cell_types, u_geometry = plot.vtk_mesh(V)
    u_grid = pyvista.UnstructuredGrid(u_topology, u_cell_types, u_geometry)
    u_grid.point_data["u"] = u.x.array.real
    u_grid.set_active_scalars("u")
    u_plotter = pyvista.Plotter()
    u_plotter.add_mesh(u_grid, show_edges=True,cmap="coolwarm")
    u_warped = u_grid.warp_by_scalar()
    u_plotter.add_mesh(u_warped,show_edges=True,cmap="coolwarm")
    if not pyvista.OFF_SCREEN:
        u_plotter.show()
    else:
        print("Something is wrong, cannot plot")
    return

def warp_plot_2d(u, cell_field=None, field_name="Field", factor=1.0, **kwargs):
    import numpy as np
    msh = u.function_space.mesh

    # Create plotter and pyvista grid
    plotter = pyvista.Plotter()

    topology, cell_types, geometry = plot.vtk_mesh(msh)
    grid = pyvista.UnstructuredGrid(topology, cell_types, geometry)

    # Attach vector values to grid and warp grid by vector
    values = np.zeros((geometry.shape[0], 3), dtype=np.float64)
    values[:, : len(u)] = u.x.array.real.reshape((geometry.shape[0], len(u)))
    grid["u"] = values
    warped_grid = grid.warp_by_vector("u", factor=factor)
    if cell_field is not None:
        warped_grid.cell_data[field_name] = cell_field.x.array
        warped_grid.set_active_scalars(field_name)
    plotter.add_mesh(warped_grid, **kwargs)
    plotter.camera_position = "xy"
    if not pyvista.OFF_SCREEN:
        plotter.show()
    else:
        print("Something is wrong, cannot plot")
    return
