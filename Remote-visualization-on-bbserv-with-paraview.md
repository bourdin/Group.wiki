* Establish a tunnel between your computer and bbserv:
   ```
   ssh -L 8080:localhost:<port> <username>@bbserv.mcmaster.ca /2/sw/HPC/paraview/ParaView-6.1.0-MPI-Linux-Python3.12-x86_64/bin/pvserver --sp=<port>
   ```
   where `port` is a number between 1000 and 2000. Each user needs their own port, so if user a uses 1234, user b should use something else.
* Start paraview on your computer, then click on `file... Connect...`. 
   - If this is the first time you connect, click on `Add server`. Pick a name for this connection, leave server type as `Client / Server`, Host as `localhost`, and enter 8080 for Port. Click on configure then save.
   - Select the server you created in the previous step and click on connect. The message `Client connected` should appear o the terminal from which you started the tunnel. Once the connection is fully established (30-60 sec), the File ... Open menu should allow you to see files on bbserv.

The ssh tunnel should close itself automatically once you disconnect from the server or close paraview. Make sure it did.


 