# 01 – Installing WSL (Ubuntu) for my security lab

**Date:** <DD.MM.2026> · **Time:** ~60 min
**System:** Windows 11 <Edition>, <laptop model>

## Goal
A Linux environment on my laptop for security tools and Python, without
extra hardware.

## Steps
1. Installed WSL + Ubuntu (PowerShell as Administrator):
   `wsl --install` -> restart -> created a Linux user
2. Updated Ubuntu and installed tools:
   `sudo apt update && sudo apt upgrade -y`
   `sudo apt install -y git python3-pip python3-venv`
3. Checked versions:
   `python3 --version` -> <paste output>
   `git --version` -> <paste output>
4. Installed VS Code + the "WSL" extension; opened the repo with `code .`
5. Connected Git to GitHub with an SSH key (`ssh-keygen -t ed25519`),
   tested with `ssh -T git@github.com` -> <success message>

## Problems & fixes
| Problem | Cause | Fix |
|---|---|---|
| <exact error, if any> | <why> | <what solved it> |

## What I learned
- WSL runs a real Linux kernel inside Windows.
- SSH keys: the `.pub` part is shared, the private key never leaves the laptop.

## Sources
- Microsoft docs: Install WSL
- GitHub docs: Connecting to GitHub with SSH
