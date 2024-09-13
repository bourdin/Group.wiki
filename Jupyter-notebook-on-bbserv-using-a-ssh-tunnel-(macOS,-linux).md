## Launch the notebook server in a ssh tunnel:

This step is done on the local computer:
```
SiMini:~ $ ssh -L <port>:localhost:<port> bourdinb@bbserv.mcmaster.ca jupyter lab --port <port>
```
where `port` is a number in the 1000-2000 range. A given port cannot be used by two users or processes at the same time. If you get an error message similar to 
```
bind [127.0.0.1]:1234: Address already in use
channel_setup_fwd_listener_tcpip: cannot listen to port: 1234
``` 
try again with a different port number.

If all goes well, you will see a message similar to the one below in your terminal
```
[C 2024-05-02 14:10:50.996 ServerApp] 
    

    To access the server, open this file in a browser:
        file:///1/home/bourdinb/.local/share/jupyter/runtime/jpserver-24774-open.html
    Or copy and paste one of these URLs:
        http://localhost:1234/lab?token=<long apha-numerical chain>
        http://127.0.0.1:1234/lab?token=<long apha-numerical chain>
```
open the url `http://localhost:1234/lab?token=<long ASCII chain>` in a browser and the jupyter server homepage should come up.

In order to use firedrake, you will need to select the proper kernel.

## Important notes
   * Note that it is very important that you quite jupyter properly (`File... Shutdown server`) or you will leave a spurious process running on bbserv.
   * Since the notebook server run on the login node and not one of the compute nodes, this is not meant for heavy use. Remember that all heavy computations are to be launched on compute nodes using `srun` or `sbatch`
