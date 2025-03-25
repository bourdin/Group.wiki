## Option 1: using docker

* Download and install [docker](https://www.docker.com/get-started/). Verify that docker is properly installed by running the following command:
```docker run hello-world```
* You can now run access a Jupyter notebook with support for fenicsx in a docker container by typing the following command:
   in a terminal (`/Applications/Utilities/Terminal.app` under macOS or `Terminal` or `powershell` under windows.) 

   ```docker run --init -ti -v "${{pwd}}:/shared" -w /shared -p 8888:8888 dolfinx/lab:stable```
   
   You should see an output similar to:
   ```shell
   :
   :
   [I 2025-03-21 01:21:52.416 ServerApp] jupyterlab | extension was successfully loaded.
   [I 2025-03-21 01:21:52.417 ServerApp] notebook | extension was successfully loaded.
   [I 2025-03-21 01:21:52.417 ServerApp] Serving notebooks from local directory: /root
   [I 2025-03-21 01:21:52.417 ServerApp] Jupyter Server 2.14.2 is running at:
   [I 2025-03-21 01:21:52.418 ServerApp] http://eacbdb1d62fe:8888/lab?token=dd3b525545bae5137c21822e6cd192879551949e60a48041
   [I 2025-03-21 01:21:52.418 ServerApp] http://127.0.0.1:8888/lab?token=dd3b525545bae5137c21822e6cd192879551949e60a48041
   [I 2025-03-21 01:21:52.418 ServerApp] Use Control-C to stop this server and shut down all kernels (twice to skip confirmation).
   ```
   Opening the link starting with `http://127.0.0.1:8888/` in a browser should lead you to a Jupyter server supporting fenicsx

   The current folder will become available as `/shared` in your container, so you may not want to do this from your home directory.

   The `-w /shared` option instructs docker to use `/shared` as the working directory. I don't know how to specify it in the docker GUI.

## Option 2: install fenicsx using conda
* Install [anaconda or miniconda](https://www.anaconda.com/download/success) or [conda-forge](https://conda-forge.org/download/)
* Download the fenicsx recipe [fenicsx-0.9.0.yml](assets/fenicsx-0.9.0.yml)
* In a terminal window (see above), install fenicsx 
   ```shell
   conda env create -f fenicsx-0.9.0.yml
   ```
   There is probably a way to do that from the condo navigator if that is what you are using.
   *  If using condo navigator, you can start a terminal window with conda directly activated. From a regular terminal, you will need to activate the environment by typing `condo activate fenicsx-0.9.0` 
   * In either case, you can get a Jupyter notebook by typing
   ```shell
   jupyter lab
   ```
