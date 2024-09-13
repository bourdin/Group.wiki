# Using ssh-keys for password-less remote login

In all that follows, the **local** system is the computer you use the most frequently (lab machine, your own unix / Mac laptop, …). 

## Generating ssh keys
```
MacBookGray:~ $ ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_bbserv
Generating public/private rsa key pair.
Enter passphrase (empty for no passphrase): 
Enter same passphrase again: 
Your identification has been saved in /Users/blaise/.ssh/id_ed25519_bbserv.
Your public key has been saved in /Users/blaise/.ssh/id_ed25519_bbserv.pub.
The key fingerprint is:
SHA256:pLMcyFd5N........7PNUvxv1b1Ls67vjb9+qaMXY0 blaise@8c-85-90-35-c3-e0.wlan.lsu.edu
The key's randomart image is:
+---[RSA 2048]----+
|                 |
|         . .     |
|        + * .   .|
|   . . + + * . o.|
|    o = S +   +.o|
|     o + .   o o*|
|      o       E=*|
|             *=+O|
|            .+##O|
+----[SHA256]-----+
```

Use a **STRONG** password, since you will rarely have to type it.

You have now 2 new files in `~/.ssh`:
```
MacBookGray:~ $ ls ~/.ssh/id_ed25519_bbserv*
/Users/blaise/.ssh/id_ed25519_bbserv		/Users/blaise/.ssh/id_ed25519_bbserv.pub
```
The first one is your private key, the second your public key. **NEVER EVER** communicate your private key.

## Authorize you public key on bbserv
Copy the content of the public key (from your local computer) in the file `~/.ssh/authorized_key` on bbserv.
Make sure it cannot be read by typing the following commands on the remote system:
```
bbserv:~ $ chmod 700 ~/.ssh
bbserv:~ $ chmod 600 ~/.ssh/authorized_keys
```

## Instruct your local computer to use the key to connect to the remote host:

Add the following lines to the file `~/.ssh/config` of your local computer (create it if necessary)
```
Host bbserv bbserv.math.mcmaster.ca
     Hostname bbserv.mcmaster.ca
     User bourdin
     ForwardAgent yes
     IdentityFile ~/.ssh/id_ed25519_bbserv
```

## Test that everything works:
``` 
ssh bbserv
Enter passphrase for key '/Users/blaise/.ssh/id_ed25519_McMaster': 
Last login: Thu Apr 25 13:52:13 2024 from 130.113.105.253
```

Note how you were asked for the _passphrase_ that you setup earlier, not your _password_.
Next connections should not prompt for a password.

