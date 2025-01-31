# FEniCSx Manual

This document covers important commands and functionality for use with FEniCSx.

## FEniCSx components

FEniCSx consists of four components.
| Component | Type | Purpose | Import |
|-----------|------|---------|--------|
| Unified Form Language (UFL) | Language | descriptions of finite element forms | `import ufl` |
| Basix | Library | finite element definitions and functionality | `import basix.ufl` |
| FEniCSx Form Compiler (FFCx) | Compiler | generates C++ code for local finite element form assembly | `import ffcx.main` |
| DOLFINx | | main functionality of FEniCSx | `import dolfinx` |

#### Basix

Basix is a library containing all definitions and functionality for finite elements.
Its submodule `basix.ufl` is compatible with UFL and the two are used in tandem.

Major Basix commands:
- `el=basix.ufl.element(family,cell,degree,shape=(M,N))`
  - `family` represents a string of the type of element; options include (use `dir(basix.ElementFamily)`):
    - "P" (Lagrange)
    - "RT" (Raviart-Thomas)
    - "BDM" (Brezzi-Douglas-Marini)
    - "CR" (Crouzeix-Raviart)
    - "DPC" (discontinuous polynomial cubical)
    - "N1E" (Nedelec 1st kind)
    - "N2E" (Nedelec 2nd kind)
    - "Regge"
    - "bubble"
    - "iso" (P1-iso-P2)
    - "serendipity"
    - [references for above](https://defelement.org/lists/implementations/basix.ufl.html)
    - "HHJ" ([Hellan-Herrmann-Johnson](https://defelement.com/elements/hellan-hermann-johnson.html))
    - `basix.ElementFamily.Hermite` ([Hermite](https://defelement.com/elements/hermite.html))
  - `cell` represents the reference cell of the element; options include (use `dir(basix.CellType)`):
    - "point" (0D)
    - "interval" (1D)
    - "triangle" (2D)
    - "quadrilateral" (2D)
    - "tetrahedron" (3D)
    - "hexahedron" (3D)
    - "prism" (3D)
    - "pyramid" (3D?)
  - `degree` represents the polynomial degree of the element, 1 being linear; increasing this increases the number of parameters per element but also the smoothness of the resulting solution
  - `shape=(M,N)`(optional) represents the dimensions of the element; `M` indicates number of rows in the tensor element, `N` number of columns (not including an `N` defaults to `N=1`)
  - `lagrange_variant=...`(optional) indicates to use a variant of Lagrange elements (only when `family` is Lagrange)
  - `dpc_variant=...`(optional) indicates to use a variant of dPc (only when `family` is dPc)
  - `discontinuous=False`(optional, defaults `False`) indicates whether to use discontinuous elements
  - `symmetry=False`(optional, defaults `False`) indicates whether tensor elements are symmetric (only available for rank 2 tensor elements)
  - `dtype`(optional, controls data type, i.e. single or double precision)

```python
cell="triangle"
co_el=basix.ufl.element("Lagrange",cell,1,shape=(2,))
el=basix.ufl.element("Lagrange",cell,2)
```

#### UFL

UFL describes finite element forms.
It is a domain-specific language, meaning it is a language with a high level of abstraction that has been optimized for a specific purpose.
In this case, UFL has been optimized for FE applications.

UFL commands are symbolic.
They do not compute any values.
Other components are needed to retrieve numerical results.

UFL expresses bilinear forms as the sum of cell integrals, exterior facet integrals, and interior facet integrals.
Each integral takes *form arguments* and *form coefficients*, two vectors that define the two inputs of the bilinear form.
(Aside: newer versions of UFL allow more general integral forms.)

(Aside: UFL used to include functionality for defining elements, but this has since moved to Basix.)

Major UFL commands:
- `domain=ufl.Mesh(co_el)` takes as input a symbolic *coordinate element* and returns a symbolic domain
  - note that the `co_el` here is a vector element called the *coordinate element*, which differs from the element used to define functions on the mesh, which we will refer to as the *finite element*
  - `ufl.Mesh()` uses the shape of `co_el` to determine the geometric dimension of the mesh
  - the cell of the *coordinate element* and *finite element* must match, but no other aspect (family, degree, shape, etc.) needs to be shared
- `V=ufl.FunctionSpace(domain,el)` takes a symbolic finite element and a symbolic domain and returns a symbolic function space
- `ufl.Argument(V,n)` generates a symbolic basis function on `V` that is the `n`th input of a form; special instances of this are:
  - `v=ufl.TestFunction(V)` returns a test function (first argument of a bilinear form, associated with the *form arguments*)
  - `u=ufl.TrialFunction(V)` returns a trial function (second argument of a bilinear form, associated with the *form coefficients*)
- `ufl.inner(v,u)` returns the inner product between two functions in the same space
- `ufl.grad(u)` returns the gradient of the function `u`
- differentials that tell UFL which type of integral to use:
  - `ufl.dx` is a differential used in defining a bilinear form for cell integrals
  - `ufl.ds` is a differential for forms of exterior facet integrals
  - `ufl.dS` is a differential for forms of interior facet integrals
  - `ufl.Measure()` is used to create more custom differentials
- `f=ufl.Coefficient(V)` is a linear combination of basis functions on `V`; this initializes a user-defined function on the function space
- `mu=ufl.Constant(V)` is a constant value across the domain
- `ufl.derivative(a,f,v)` takes a bilinear form `a` and returns its derivative with respect to the variable `f` that appears in the bilinear form, evaluated on the basis function `v`; this `f` must be of `ufl.Coefficient()` type for automatic differentiation to take effect

For example, the following is code for a symbolic bilinear form representing the Laplacian and its Jacobian.
The symbolic finite elements `co_el` and `el` need to first be defined by Basix, see above.
```python
domain=ufl.Mesh(co_el)
V=ufl.FunctionSpace(domain,el)
u=ufl.TestFunction(V)
v=ufl.TrialFunction(V)
w=ufl.Coefficient(V)
a=ufl.inner(ufl.grad(w),ufl.grad(v)) * ufl.dx
J=ufl.derivative(a,w,u)
```

#### FFCx

FFCx generates the C code that implements the symbolic expressions of Basix and UFL.

### DOLFINx

This contains the major functionality of FEniCSx.
DOLFINx itself contains many subcomponents.
| Subcomponent | Functionality | Import |
|--------------|---------------|--------|
| `dolfinx.fem` | assembling finite element forms | `from dolfinx import fem` |
| `dolfinx.fem.petsc` | assembling PETSc objects | `from dolfinx.fem import petsc` |
| `dolfinx.mesh` | generating and manipulating meshes | `from dolfinx import mesh` |
| `dolfinx.la` | linear algebra | `from dolfinx import la` |
| `dolfinx.plot` | basic plotting | `from dolfinx import plot` |

#### `dolfinx.fem`

- `V=fem.functionspace(mesh,el)` constructs a function space over a given mesh based on a given finite element; `V` is compatible with UFL
- `fem.dirichletbc(value,dofs[,V])` represents Dirichlet boundary conditions with values in `value` and degrees of freedom in `dofs[,V]`
- `f=fem.Function(V)` initializes a function on the function space `V`, equivalent to UFL's `ufl.Coefficient(V)`
  - `f.x` is a linear algebra vector, for use with `dolfinx.la`
  - `f.x.petsc_vec` is a PETSc vector
  - `f.interpolate(lambda x: expr)` sets `f` to the interpolant of the expression defined by `expr`

#### `dolfinx.fem.petsc`

- `petsc_options={"ksp_type": "preonly", "pc_type": "lu"}` are options handed to PETSc objects
  - `"ksp_type"`: type of Krylov subspace method or solver to use; common options:
    - `"preonly"`: none, only use a preconditioner
    - `"gmres"`: GMRES solver
    - `"cg"`: conjugate gradient (symmetric only)
    - many more
  - `"pc_type"`: preconditioner to use; common options:
    - `"lu"`: an LU direct solver
    - `"qr"`: a QR direct solver
    - `"jacobi"`: a Jacobi iterative method
    - `"asm"`: additive Schwarz iterative method
- `petsc.LinearProblem(a, L, bcs=[bc], petsc_options)`
  creates a solver for a linear problem defined in variational form using `a`, `L`, and `bc`
  - `a`: the bilinear form
  - `L`: the right hand side function
  - `bcs=[bc]`: boundary conditions
  - `petsc_options`: needs a `ksp_type` and a `pc_type`
  - created object has method `.solve()` which generates a solution    

#### `dolfinx.mesh`

- `mesh.create_unit_square(MPI.COMM_WORLD, n, m, mesh.CellType.quadrilateral)`
  constructs a quadrilateral mesh of the unit square of n elements by m elements; `MPI.COMM_WORLD` is used for parallelization configuration; any 2D `dolfinx.mesh.CellType` attribute can be used, including triangles

## Other components

| Additional component | Functionality | Import|
|----------------------|---------------|-------|
| MPI | specifies how to run program in parallel | `from mpi4py import MPI` |
| PETSc | complete PETSc functionality | `from petsc4py import PETSc` |

#### MPI

- `comm=MPI.COMM_WORLD` provides information on how methods should parallelize computations; this is passed to several functions of DOLFINx
  - `comm.allreduce(obj, op)` combines all information in `obj` stored across parallel processors through the operation `op`, i.e. if `obj` is a vector and `op=MPI.SUM`, then the result is the sum of all elements in the vector

#### PETSc

- `solver=PETSc.SNES().create()` initializes a SNES solver
  - `solver.setFunction(F,b)` sets the function to zero out as `F` and stores result in `b`
  - `solver.setJacobian(J,J_out)` sets the Jacobian as `J` and stores result in `J_out` (significantly speeds up computations)
  - `solver.setType()` sets the Newton's method (outer iteration)
    - `newtonls`: line search Newton
    - `newtontr`: trust region Newton
    - `ngmres`: nonlinear GMRES (Newton-Krylov)
    - `qn`: quasi-Newton
    - `nasm`: nonlinear Additive Schwarz Method
    - `aspin`: ASPIN (Newton-Schwarz)
    - `vinewtonrsls` and `vinewtonssls`: variational inequality-constrained Newton
    - `shell`: user-defined method
  - `solver.getKSP().setType()` sets the Krylov method (for Newton-Krylov); see `"ksp_type"` under `dolfinx.fem.petsc`
  - `solver.getKSP().getPC().setType()` sets the preconditioner (inner iteration); see `"pc_type"` under `dolfinx.fem.petsc`
  - `solver.setTolerances(rtol=1.e-6, max_it=100)` sets certain tolerances in the method, such as residual norm (`rtol`) and maximum number of iterations (`max_it`)