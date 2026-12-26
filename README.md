<div align="center">

<img src="review/HyprFlux.svg" alt="HyprFlux" width="500" />

<br/>
<br/>

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![Arch Linux](https://img.shields.io/badge/Arch_Linux-1793D1?style=flat-square&logo=arch-linux&logoColor=fff)](https://archlinux.org/)
[![Hyprland](https://img.shields.io/badge/Hyprland-00D9FF?style=flat-square&logo=wayland&logoColor=fff)](https://hyprland.org/)
[![Shell Script](https://img.shields.io/badge/Shell_Script-121011?style=flat-square&logo=gnu-bash&logoColor=white)](https://www.gnu.org/software/bash/)
[![Latest ISO](https://img.shields.io/github/v/release/ahmad9059/HyprFlux-ISO?style=flat-square&label=ISO)](https://github.com/ahmad9059/HyprFlux-ISO/releases/latest)
[![GitHub stars](https://img.shields.io/github/stars/ahmad9059/HyprFlux?style=flat-square&logo=github)](https://github.com/ahmad9059/HyprFlux/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/ahmad9059/HyprFlux?style=flat-square&logo=github)](https://github.com/ahmad9059/HyprFlux/network/members)

<br/>

**A complete, themed Hyprland desktop on Arch Linux**

The ISO holds the finished system, so it installs quickly and without an internet connection.

<br/>

[![Download ISO](https://img.shields.io/badge/Download_ISO-41D1FF?style=for-the-badge&logo=archlinux&logoColor=06121A)](https://www.hyprflux.dev/download/latest)
&nbsp;
[![Quick start](https://img.shields.io/badge/Quick_start-2A2B3D?style=for-the-badge)](https://www.hyprflux.dev/general/quickstart)

[Checksum and mirrors](https://www.hyprflux.dev/general/download)

<br/>

[Quick Install](#quick-installation) &nbsp;•&nbsp; [Screenshots](#screenshots) &nbsp;•&nbsp; [Features](#features) &nbsp;•&nbsp; [Project Scope](#project-scope) &nbsp;•&nbsp; [Documentation](https://hyprflux.dev/general/installation) &nbsp;•&nbsp; [Contributing](#contributing)

</div>

---

## Overview

HyprFlux is a complete Arch Linux desktop operating system project. It spans a branded live ISO, a text-based installer, automated system provisioning, curated packages, GTK theming, boot theming, login theming, wallpapers, developer tooling, and maintained desktop defaults.

Today, HyprFlux covers the full desktop stack:

- the **live ISO layer**: a custom `archiso`-based image with HyprFlux branding, boot assets, and TUI installation flow
- the **desktop environment layer**: Hyprland, Waybar, Rofi, Kitty, Zsh, Tmux, Neovim, scripts, keybinds, and workflow customization

The goal is simple: start from an empty disk or a fresh Arch installation and end up with a polished, consistent, production-ready Hyprland system without piecing everything together manually.

## Project Scope

HyprFlux is designed as a complete operating system experience on top of Arch Linux, including:

- a branded live ISO built on `archiso`
- a custom TUI installer with automatic and manual partitioning flows
- a reproducible install flow
- a branded boot pipeline from GRUB to Plymouth to SDDM
- a maintained Hyprland desktop environment
- curated applications and developer tools
- opinionated defaults with room for customization

The result is a cohesive operating-system-level experience that carries the same identity from power-on to login to daily use.

## HyprFlux ISO

The [HyprFlux ISO](https://github.com/ahmad9059/HyprFlux-ISO) installs the complete desktop on an empty computer. It contains the finished system, so the installer copies it to the disk instead of downloading packages.

- **Offline**: no internet connection is needed during the installation
- **Fast**: about one minute in virtual machines on an SSD, longer from a slow USB drive
- **Graphics drivers included**: NVIDIA, AMD, and Intel drivers are on the ISO and are selected for your hardware
- **UEFI and legacy BIOS** boot on `x86_64`
- **Automatic or manual partitioning** in a text installer with one question per screen

### Download

[![Download HyprFlux ISO](https://img.shields.io/badge/Download_HyprFlux_ISO-41D1FF?style=for-the-badge&logo=archlinux&logoColor=06121A)](https://www.hyprflux.dev/download/latest)

The [download page](https://www.hyprflux.dev/general/download) always has the current version. The ISO is rebuilt after changes and about every 10 days with current Arch Linux packages. Its checksum is at [download/latest.sha256](https://www.hyprflux.dev/download/latest.sha256), the release notes are in the [ISO releases](https://github.com/ahmad9059/HyprFlux-ISO/releases/latest), and a mirror with older versions is on [SourceForge](https://sourceforge.net/projects/hyprflux/files/).

Put the ISO and its `.sha256` file in the same folder and verify the download before you write it to a USB drive of 8 GB or more:

```bash
sha256sum -c hyprflux-*.iso.sha256
```

Then follow the [ISO installation guide](https://www.hyprflux.dev/general/iso-installation).

## Screenshots

<div align="center">

### Desktop Overview

| ![Screenshot 0](review/0.webp) | ![Screenshot 1](review/1.webp) |
| ------------------------------ | ------------------------------ |
| ![Screenshot 2](review/2.webp) | ![Screenshot 3](review/3.webp) |
| ![Screenshot 4](review/4.webp) | ![Screenshot 5](review/desktop.webp) |
| ![Screenshot 6](review/6.webp) | ![Screenshot 7](review/7.webp) |
| ![Screenshot 8](review/8.webp) | ![Screenshot 9](review/9.webp) |

</div>

## Features

### Platform Features

- **Custom Arch ISO**: branded `archiso` image for installing HyprFlux from scratch
- **TUI installer**: guided installation flow with live progress output
- **Offline ISO installation**: a complete, prebuilt system with graphics drivers
- **Automated install flow**: modular setup with sane defaults and minimal manual work
- **Custom boot experience**: branded GRUB, Plymouth, and SDDM integration
- **System theming**: GTK, icons, cursors, wallpapers, and desktop-wide visual consistency
- **Hardware-aware setup**: monitor configuration, cursor setup, theme wiring, and post-install scripts

### Desktop Features

- **[Hyprland](https://hyprland.org/)** with maintained configs and workflow-oriented defaults
- **[Waybar](https://github.com/Alexays/Waybar)** with curated layouts and custom modules
- **[Rofi](https://github.com/davatorium/rofi)** for launching, switching, searching, and custom menus
- **[SDDM](https://github.com/sddm/sddm)** with a HyprFlux-branded login theme

### Developer Features

- **[Neovim](https://neovim.io/)** with a separate maintained config
- **[Tmux](https://github.com/tmux/tmux)** and **[Zsh](https://www.zsh.org/)** preconfigured for daily work
- **AI tooling support** via AUR packages such as Claude Code, OpenAI Codex, and OpenCode
- **Web apps and utilities** pre-integrated for modern workflows

### Design Direction

- **HyprFlux identity**: custom logos, boot branding, and consistent naming across the project
- **Deep, modern aesthetic**: purple-led accent system, dark UI, and cohesive defaults
- **Practical customization**: easy to swap wallpapers, layouts, profiles, themes, and scripts

## Requirements

| | HyprFlux ISO | Existing Arch Linux |
| --- | --- | --- |
| **Architecture** | `x86_64` | `x86_64` |
| **Memory** | 4 GB minimum, 8 GB+ recommended | 4 GB minimum, 8 GB+ recommended |
| **Storage** | 25 GiB disk, plus swap | 25 GB free space |
| **Network** | not needed | active internet connection |
| **Also needed** | USB drive of 8 GB or more | user with `sudo`, `curl`, and `git` |

## Quick Installation

HyprFlux has two installation paths.

### New computer: use the ISO

Download the [HyprFlux ISO](#hyprflux-iso) and boot it from a USB drive. It installs Arch Linux and HyprFlux offline.

### Existing Arch Linux: one-line install

```bash
sh <(curl -fsSL https://hyprflux.dev/install)
```

This path downloads the packages and needs an internet connection.

### What the installer does

- installs required packages and desktop components
- applies HyprFlux desktop configuration and user environment
- configures themes, cursors, wallpapers, and startup behavior
- sets up branded boot and login pieces where enabled
- prepares a usable Hyprland desktop without manual post-install patching

> **Important**
> HyprFlux changes system and user configuration. Use it on a fresh Arch setup or make backups before applying it to an existing environment.

## Post-Installation

After installation completes:

1. reboot the machine if the installer requests it
2. log in through SDDM
3. let the first-boot steps finish
4. start customizing from the shipped configs and scripts

Useful locations:

- **Configs**: `~/.config/`
- **Themes**: `~/.themes/`
- **Icons and cursors**: `~/.icons/`
- **Wallpapers**: `~/Pictures/wallpapers/`
- **Backup**: `~/dotfiles_backup/` (one-line install only)

## Repository Layout

```text
HyprFlux/
├── base-installer/ # Merged base installer (pre-patched, fully automated)
├── base-dots/      # Merged base dotfiles (pre-patched, non-interactive)
├── config/          # Project configuration files
├── dotsSetup.sh     # Main modular platform setup entrypoint
├── install.sh       # Primary install entrypoint
├── lib/             # Shared install helpers
├── modules/         # Modular install and setup steps
├── review/          # Screenshots and branding assets for the repo
├── scripts/         # Installer helper scripts
├── utilities/       # Themes, archives, logos, cursors, boot assets
└── .config/         # Maintained HyprFlux desktop environment files
```

## Core Components

- `install.sh` - top-level install entrypoint
- `dotsSetup.sh` - orchestrates the modular setup flow
- `modules/` - feature-specific setup units such as GTK, SDDM, Plymouth, cursors, and monitors (all packages installed once by the base installer)
- `base-installer/` - merged base installer (formerly the separate Arch-Hyprland repo — no longer cloned at install time)
- `base-dots/` - merged base dotfiles (formerly the separate Hyprland-Dots repo — no longer cloned at install time)
- `.config/hypr/` - Hyprland configs, scripts, monitor profiles, and user overrides
- `.config/waybar/` - layouts, modules, and styling
- `.config/rofi/` - launcher and menu themes
- `.themes/HyprFlux-Compact/` - HyprFlux GTK theme
- `utilities/` - bundled assets used during installation
- [HyprFlux-ISO](https://github.com/ahmad9059/HyprFlux-ISO) - separate repository that builds the ISO from this one

## Documentation

- Website: [https://hyprflux.dev](https://hyprflux.dev)
- Download: [https://www.hyprflux.dev/general/download](https://www.hyprflux.dev/general/download)
- ISO guide: [https://www.hyprflux.dev/general/iso-installation](https://www.hyprflux.dev/general/iso-installation)
- Installation docs: [https://hyprflux.dev/general/installation](https://hyprflux.dev/general/installation)
- Issues: [https://github.com/ahmad9059/HyprFlux/issues](https://github.com/ahmad9059/HyprFlux/issues)

## Contributing

Contributions are welcome.

You can help by:

- reporting bugs with logs, screenshots, and reproduction steps
- proposing platform improvements or desktop workflow ideas
- improving installer reliability across more hardware setups
- refining themes, layouts, branding, or documentation
- sending pull requests for focused, well-tested changes

If you are making a larger change, open an issue first so the direction stays aligned with the project.

## License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE).

## Acknowledgments

- **The open-source Hyprland community** - for the original foundation that HyprFlux grew from
- **Hyprland community** - for the compositor and surrounding ecosystem
- **Arch Linux** - for the base system that makes this possible
- **Open source maintainers** - for the tools, themes, packages, and workflows HyprFlux builds on

## Project Stats

![GitHub repo size](https://img.shields.io/github/repo-size/ahmad9059/HyprFlux)
![GitHub last commit](https://img.shields.io/github/last-commit/ahmad9059/HyprFlux)
![GitHub issues](https://img.shields.io/github/issues/ahmad9059/HyprFlux)
![GitHub pull requests](https://img.shields.io/github/issues-pr/ahmad9059/HyprFlux)

---

<div align="center">

**Built and maintained by [ahmad9059](https://github.com/ahmad9059)**

**If HyprFlux helped you, consider starring the repository. **

</div>
