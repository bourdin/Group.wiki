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
