# FEniCSx Tutorial

This tutorial goes through how to run a minimal example in FEniCSx and explains the various elements at play.

Adapting this tutorial from:
- [Sorbonne tutorial](https://jsdokken.com/FEniCS23-tutorial/README.html)
- [FEniCSx tutorial](https://jsdokken.com/dolfinx-tutorial/index.html)
- [NewFrac FEniCSx examples](https://newfrac.github.io/fenicsx-fracture/)
- [CISM examples](https://jhale.github.io/cism-2024-varfrac-code/README.html), essentially different version of NewFrac
- [DOLFINx demos](https://docs.fenicsproject.org/dolfinx/v0.9.0/python/demos.html)
- [petsc4py demos: Poisson in 2D](https://gitlab.com/petsc/petsc4py/-/blob/master/demo/poisson2d/poisson2d.py)
  - [some useful context](https://lists.mcs.anl.gov/pipermail/petsc-users/2014-July/022385.html)

## Installation

1. Install [Docker](https://www.docker.com/get-started/).
    Verify Docker is properly installed by running the following command.
    ```
    docker run hello-world
    ```
    This prints a helpful list of the steps Docker takes to run its containers.

2. Open a Jupyter Lab notebook running the latest DOLFINx container.
    ```
    docker run --init -ti -p 8888:8888 dolfinx/lab:stable
    ```
    Part of the output will include a link with the form `http://127.`; either copy this link into a browser or ctrl+click to open the locally hosted notebook.

    You may want to include files from your computer in this container.
    To do this, add an optional argument into the previous command.
    ```
    docker run --init -ti -v "${pwd}:/shared" -w path/to/folder/to/share -p 8888:8888 dolfinx/lab:stable
    ```
    `${pwd}:/shared` represents the directory in the volume to place shared folders, while `path/to/folder/to/share` is a path to the folder of files you want to include in the container.
    This option looks slightly different on Linux and Unix systems.

    You can also run a container through Docker Desktop.
    Open the application and search for the container you want to run in the bar at the top.
    Click on the container name and then hit Run to the right of the window.

## [Poisson's equation on a unit square](https://jsdokken.com/dolfinx-tutorial/chapter1/fundamentals_code.html)

- Linear problems
- Defining forms with UFL
- Interpolated boundary conditions

#### Imports
First, we'll need to import several packages.
```python
from mpi4py import MPI
import dolfinx
import ufl
import numpy
import dolfinx.fem.petsc
```

#### Numerical domain and function space
Our first step is to construct the numerical domain and function space.
```python
domain=dolfinx.mesh.create_unit_square(MPI.COMM_WORLD, 8, 8, dolfinx.mesh.CellType.quadrilateral)
V=dolfinx.fem.functionspace(domain,("Lagrange",1))
```
The first input into `create_unit_square` gives details on how to parallelize the problem.
The numbers dictate how many elements in each direction to use.
The `CellType` gives the shape of the element to use.
(Try changing to 8x10 triangles.)

`functionspace` takes this domain and an element type, here P1 finite elements, or first order Lagrange elements.

#### Bilinear form
The result `V` is compatible with UFL, so we can use UFL (already imported) to construct more of our computational pieces.
```python
u=ufl.TrialFunction(V)
v=ufl.TestFunction(V)
a=ufl.inner(ufl.grad(u), ufl.grad(v)) * ufl.dx
```
This gives us a bilinear form `a` representing the Laplacian in the variational form of a cell integral.

#### Right hand side function
For the right hand side function of the Poisson's equation, we need to return to `dolfinx.fem`.
We can construct a function on the domain by interpolating an expression with a previously initialized function.
```python
f=dolfinx.fem.Function(V)
f.interpolate(lambda x: x[0]**2 + x[1]**2)
L=f * v * ufl.dx
```
We could instead simply have a constant.
This follows a similar pattern, except that the value of `f` can be declared at its initialization.
```python
f=dolfinx.fem.Constant(domain, dolfinx.default_scalar_type(-6))
L=f * v * ufl.dx
```
Note that the `lambda` expression is Python shorthand for in-line function definitions.
That is, the following snippets produce the same result.
```python
f.interpolate(lambda x: x[0]**2 + x[1]**2)
```
```python
def fn(x):
    return x[0]**2 + x[1]**2

f.interpolate(fn)
```

#### Boundary conditions
The last piece we need is boundary conditions.
Let's have non-constant Dirichlet boundary conditions.
The first step is to initialize a mesh function on the domain and use it to interpolate an expression.
```python
uD = dolfinx.fem.Function(V)
uD.interpolate(lambda x: 1 + pow(x[0],2) + 2 * pow(x[1],2))
```

After that, we need to find the relations between cells of the domain and facets of the domain.
By default, only the relation between cells and vertices is initialized, so we must use some additional functionality to get what we need.
```python
tdim=domain.topology.dim # dimension of the domain (total dimension)
fdim=tdim-1              # dimension of the boundary of the domain (facet dimension)
domain.topology.create_connectivity(fdim,tdim) # relations between cells and facets
```

Once created, the connectivity is stored in `domain.topology`.
The relevant information can then be extracted.
```python
boundary_facets=dolfinx.mesh.exterior_facet_indices(domain.topology) # find the facets
boundary_dofs=dolfinx.fem.locate_dofs_topological(V,fdim,boundary_facets) # find the dofs
bc=dolfinx.fem.dirichletbc(uD,boundary_dofs) # set values of the dofs
```

#### Solving the variational form
Now we use PETSc contained in DOLFINx to solve the problem.
```python
options={"ksp_type": "preonly", "pc_type": "lu"}
problem=dolfinx.fem.petsc.LinearProblem(a, L, bcs=[bc], petsc_options=options)
uh=problem.solve()
```

We now have a solution contained within `uh`.
How good is this solution?
What does it look like?

#### Solution properties
We can check the error if we know the exact solution.
```python
V2=dolfinx.fem.functionspace(domain,("Lagrange",2)) # create new function space with higher order elements
uex=dolfinx.fem.Function(V2) # initialize exact solution
uex.interpolate(lambda x: 1 + x[0]**2 + 2*x[1]**2) # interpolate exact solution with these P2 elements

L2_error = dolfinx.fem.form(ufl.inner(uh - uex, uh-uex) * ufl.dx) # create form for error
error_local = dolfinx.fem.assemble_scalar(L2_error) # assemble, i.e. calculate
error_L2 = numpy.sqrt(domain.comm.allreduce(error_local, op=MPI.SUM)) # L2 error
error_max=numpy.max(numpy.abs(uD.x.array-uh.x.array)) # L-inf error
if domain.comm.rank==0:
    print(f"Error_L2 : {error_L2:.2e}")
    print(f"Error_max : {error_max:.2e}")
```
Note here that `domain.comm.rank==0` picks out the primary *global* process.
This is not strictly necessary, as the calculations of the errors collect information over all processors with the use of `domain.comm.allreduce()` and `numpy.max()`.

We can also plot the solution with PyVista.
```python
import pyvista
from dolfinx import plot

pyvista.start_xvfb()
topology, cell_types, geometry = plot.vtk_mesh(domain, tdim)
grid = pyvista.UnstructuredGrid(topology, cell_types, geometry)

# just the grid
plotter=pyvista.Plotter()
plotter.add_mesh(grid, show_edges=True)
plotter.view_xy()
if not pyvista.OFF_SCREEN:
    plotter.show()

# solution
u_topology, u_cell_types, u_geometry = plot.vtk_mesh(V)
u_grid = pyvista.UnstructuredGrid(u_topology, u_cell_types, u_geometry)
u_grid.point_data["u"] = uh.x.array.real
u_grid.set_active_scalars("u")
u_plotter = pyvista.Plotter()
u_plotter.add_mesh(u_grid, show_edges=True)
u_plotter.view_xy()
if not pyvista.OFF_SCREEN:
    u_plotter.show()
```

## [Nonlinear Poisson](https://jsdokken.com/dolfinx-tutorial/chapter2/nonlinpoisson_code.html)

- `NonlinearProblem`
- `NewtonSolver`

#### Imports

```python
import ufl
import numpy as np
from mpi4py import MPI
from petsc4py import PETSc
from dolfinx import mesh, fem, log
from dolfinx.fem.petsc import NonlinearProblem
from dolfinx.nls.petsc import NewtonSolver
```
- UFL for variational forms
- MPI for automatic parallelization in PETSc
- DOLFINx subcomponents
    - mesh for mesh generation
    - fem for FEM functionality
    - log for information on convergance of the Newton iterations
- `dolfinx.fem.petsc` for the class `NonlinearProblem`
- `dolfinx.nls.petsc` for the `NewtonSolver` from PETSc

#### Problem definitions

```python
def q(u):
    return 1 + u**2

domain=mesh.create_unit_square(MPI.COMM_WORLD,10,10)
x=ufl.SpatialCoordinate(domain)
u_ufl=1 + x[0] + 2*x[1]
f=-ufl.div(q(u_ufl) * ufl.grad(u_ufl))
```
`u_ufl` is the exact solution for this problem, and so we construct the source term with this in mind.
This exact solution is defined on the discrete mesh, but not in the FEM function space.
```python
V=fem.functionspace(domain, ("Lagrange",1))
def u_exact(x): return eval(str(u_ufl))
uD=fem.Function(V)
uD.interpolate(u_exact)
```

#### Boundary conditions

This example uses a secondary method for finding the boundary facets called `mesh.locate_entities_boundary`.
```python
fdim = domain.topology.dim - 1 # facet dimension
boundary_facets = mesh.locate_entities_boundary(domain, fdim, lambda x: np.full(x.shape[1], True, dtype=bool))
boundary_dofs = fem.locate_dofs_topological(V, fdim, boundary_facets)
bcs = fem.dirichletbc(uD, boundary_dofs)
```

#### Solving the variational form

Because the problem is nonlinear, we no longer use `ufl.TrialFunction`.
Instead, `fem.Function` can act as an unknown, specifically an unknown that `ufl.derivative` can automatically differentiate.

We also no longer split the form into bilinear form and source term, instead we keep a single residual form.
We can then use the `NonlinearProblem` class imported from `dolfinx.fem.petsc`.
```python
u = fem.Function(V)
v = ufl.TestFunction(V)
F = q(u) * ufl.inner(ufl.grad(u), ufl.grad(v)) * ufl.dx - f*v*ufl.dx
problem = NonlinearProblem(F, u, bcs=[bcs])
```

We then initialize a solver using `NewtonSolver` imported from `dolfinx.nls.petsc`.
```python
solver = NewtonSolver(MPI.COMM_WORLD, problem)
solver.convergence_criterion = "incremental"
solver.rtol = 1e-6
solver.report = True
```

The Newton method can be augmented by a Krylov solver (default `preonly`) and a preconditioner (default unknown).
The Krylov solver can be set with `solver.krylov_solver.setType()`.
The preconditioner type can be set with `krylov_solver.getPC().setType()`.

Options are set by first initializing a set of options `opts` with `PETSc.Options()`.
To specify where to send these options, we need a prefix from the Krylov solver.
We then feed `opts` a list of options identified with f-string inputs that combine the prefix with known option types.
The method `.setFromOptions()` then searches for the appropriate prefix in the options database and fills the relevant options.
```python
ksp = solver.krylov_solver
opts = PETSc.Options()
option_prefix = ksp.getOptionsPrefix() # this is equal to nls_solve_
opts[f"{option_prefix}ksp_type"] = "gmres" # can be set with ksp.setType('gmres')
opts[f"{option_prefix}ksp_rtol"] = 1.0e-8  # can be set with ksp.setTolerances(rtol=1.0e-8)
opts[f"{option_prefix}pc_type"] = "hypre"  # alternatives for the others are unknown
opts[f"{option_prefix}pc_hypre_type"] = "boomeramg"
opts[f"{option_prefix}pc_hypre_boomeramg_max_iter"] = 1
opts[f"{option_prefix}pc_hypre_boomeramg_cycle_type"] = "v"
ksp.setFromOptions()
```

```python
log.set_log_level(log.LogLevel.INFO)
n, converged=solver.solve(u)
assert(converged)
print(f"Number of interations: {n:d}")
```

Newton's method is the only method for nonlinear problems available in DOLFINx.
To access methods from PETSc, we must use custom classes that interface with PETSc SNES solvers, see `GradientDamage.md`.

#### Alternative using SNES

This will require the `SNESProblem.py` file for the gradient damage example.

```python
from SNESProblem import SNESProblem
from dolfinx import la
from dolfinx.fem import petsc

u = fem.Function(V)
v = ufl.TestFunction(V)
F = q(u) * ufl.inner(ufl.grad(u), ufl.grad(v)) * ufl.dx - f*v*ufl.dx
problem2 = SNESProblem(F, u, bcs=[bcs])
b = la.create_petsc_vector(u.function_space.dofmap.index_map, u.function_space.dofmap.index_map_bs)
J = petsc.create_matrix(problem2.a)
solver2 = PETSc.SNES().create(MPI.COMM_WORLD)
solver2.setFunction(problem2.Fn,b)
solver2.setJacobian(problem2.Jn,J)
solver2.setType('newtonls')
solver2.setTolerances(rtol=1.0e-9, max_it=50)
solver2.getKSP().setType("gmres")
solver2.getKSP().setTolerances(rtol=1.0e-9)
solver2.getKSP().getPC().setType("none")
opts=PETSc.Options()
opts['snes_linesearch_type']='basic'
solver2.setFromOptions()
solver2.setMonitor(lambda snes, it, norm: print(f"Iteration {it}: Residual Norm = {norm:.6e}"))
solver2.solve(None,u.x.petsc_vec)
```

## [Poisson with a shell matrix](https://gitlab.com/petsc/petsc4py/-/blob/master/demo/poisson2d/poisson2d.py)

This example explains how to set up and use a shell matrix with `petsc4py`.

#### Imports

```python
from petsc4py import PETSc
```

#### Class with shell matrix

We define a new custom class that includes information on our shell matrix.
This class initializes with two attributes, `.da` for distributed array
and `.localX` which constructs the local vector of the array.
The `assert` keyword here produces an error when the conditional is false.
In this case, if the `da` does not have two dimensions, then the class will raise an error when initializing a member.

The class also contains two methods, most important of which is `.mult()`.
This tells PETSc what we mean by matrix multiplication when we do not have an explicit matrix.
This method needs three inputs on top of `self`: `mat` for some matrix, `X` for the input vector, and `Y` for the output vector.

The final method, `.formRHS()`, is not required for forming a shell matrix.
It is used here to construct the right hand side of the problem from the same initialization, thus saving computation time.
For other shell matrices, only the `.mult()` method is required.
```python
class Poisson2D(object):

    def __init__(self, da):
        assert da.getDim() == 2
        self.da = da
        self.localX  = da.createLocalVec()

    def formRHS(self, B):
        b = self.da.getVecArray(B)
        mx, my = self.da.getSizes()
        hx, hy = [1.0/m for m in [mx, my]]
        (xs, xe), (ys, ye) = self.da.getRanges()
        for j in range(ys, ye):
            for i in range(xs, xe):
                b[i, j] = 1*hx*hy

    def mult(self, mat, X, Y):
        #
        self.da.globalToLocal(X, self.localX)
        x = self.da.getVecArray(self.localX)
        y = self.da.getVecArray(Y)
        #
        mx, my = self.da.getSizes()
        hx, hy = [1.0/m for m in [mx, my]]
        (xs, xe), (ys, ye) = self.da.getRanges()
        for j in range(ys, ye):
            for i in range(xs, xe):
                u = x[i, j] # center
                u_e = u_w = u_n = u_s = 0
                if i > 0:    u_w = x[i-1, j] # west
                if i < mx-1: u_e = x[i+1, j] # east
                if j > 0:    u_s = x[i, j-1] # south
                if j < ny-1: u_n = x[i, j+1] # north
                u_xx = (-u_e + 2*u - u_w)*hy/hx
                u_yy = (-u_n + 2*u - u_s)*hx/hy
                y[i, j] = u_xx + u_yy
```

#### Problem set-up

Most of the problem has already been defined by our custom class.
We have the matrix and the right hand side ready for construction.
We need only define a few more specifications bfore we're ready.
```python
OptDB = PETSc.Options()
n = OptDB.getInt('n',16)
nx= OptDB.getInt('nx',n)
ny= OptDB.getInt('ny',n)
da= PETSc.DMDA().create([nx,ny], stencil_width=1)
pde = Poisson2D(da)
```
This block of code creates a data management (DM) distributed array (DA) called `da` on a grid of size `nx` by `ny` with width `1`.
This object manages communication between the discretized mesh and the data distributed across processors.

The last line of this block initializes a member of our custom class using `da` to identify how communication will work.

We now want to initialize the problem with empty vectors and matrices.
```python
x = da.createGlobalVec()
b = da.createGlobalVec()
A = PETSc.Mat().createPython(
    [x.getSizes(), b.getSizes()],
    comm=da.comm
)
A.setPythonContext(pde)
A.setUp()
```
With this, we have established vectors `x` and `b` that use `da` to communicate between the mesh and the stored data.
As well, we've set up the matrix `A`, first initializing it as a PETSc matrix of a certain size with certain data management properties, then defining how its matrix-vector multiplication works with the member of our custom class.
Finally, we use `.setUp()` to bring these pieces together.

#### Solver set-up

We now create the solver for the problem.
First we initialize a Krylov method.
We then identify the matrix for the problem.
We also set the type of Krylov method to use and any preconditioner we wish to include.
Finally, we set options.
```python
ksp = PETSc.KSP().create()
ksp.setOperators(A)
ksp.setType('gmres')
pc  = ksp.getPC()
pc.setType('none')
ksp.setFromOptions()
```

Note that for shell matrices, only certain types of Krylov methods and preconditioners are permitted, depending on what methods are provided by the custom class.
Since only `.mult()` is provided, only those Krylov methods that resolve solely through matrix multiplication can be used.
This is also true of preconditioners.
Without explicit entries, `lu` cannot be used as the preconditioner.

#### Solving the problem

With all pieces ready to go, we can now solve the problem.
We form the right hand side with our custom class' method `.formRHS()` and solve Ax=b with `ksp.solve()`.
```python
pde.formRHS(b)
ksp.solve(b,x)
```
Our solution is now stored in `x`.

#### Plotting the solution

```python
import matplotlib.pyplot as plot
import numpy as np
xx=np.reshape(x,[nx,ny])
plot.contourf(xx)
```

(The tutorial this is developed from uses built-in `PETSc.Viewer` objects, but I can't get these working in the Jupyter notebook run through a Docker container.
Unclear exact issue.)

## Extracting a matrix

Given a bilinear form `a`, one can obtain the matrix PETSc uses to solve the problem with the following steps.
```python
A=dolfinx.fem.petsc.assemble_matrix(dolfinx.fem.form(a),bcs=[bc])
A.assemble()
A.convert("dense")
matA=A.getDenseArray()
```
This works for both linear and nonlinear problems.

## Python tricks

Use `dir(obj)` to list all attributes and methods of object `obj`.