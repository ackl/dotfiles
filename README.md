# dotfiles

Personal macOS configuration: Neovim, Zsh, Kitty, yabai, skhd, Yazi and Git.

## Install

Install the macOS profile:

```sh
./link_configs.sh --darwin
```

The macOS profile installs `nvim`, `yazi`, `git`, `kitty`, `zsh`, `skhd`, and
`yabai`. The yabai config draws a focused-window border with
[JankyBorders](https://github.com/FelixKratz/JankyBorders)
(`brew install FelixKratz/formulae/borders`). The repo's Git config is installed as-is, backing up the old config
rather than merging it.
The Zsh config includes OS-specific `ls` aliases and pnpm
paths, optional Homebrew detection, and lazy NVM loading from `$NVM_DIR` or
Homebrew. Shell startup resolves Node in a subshell and exports its bin directory
so agents and Git hooks inherit Node without relying on shell functions. NVM
itself remains lazy in the interactive shell. Restart agents after reloading the
shell to pick up the updated environment.
Existing `NVM_DIR`, `XDG_CONFIG_HOME`, and `PNPM_HOME` settings are
preserved. `nvm_off` deactivates NVM while retaining later changes to `PATH`, such
as an activated Python environment. Oh My Zsh is optional; without it, standard Zsh completion is enabled.
Install Zellij on `PATH` for the `tmux` alias. The installer does not install Zsh,
shell tools, or change your login shell.

Use `--dry-run` to preview changes. Individual selections remain available:

```sh
./link_configs.sh nvim
./link_configs.sh git yazi
./link_configs.sh --help
```

No arguments prints help. `--all` installs the same configs as `--darwin`. The legacy `i3` and
`i3status` folders are not installed by this script.

## Destinations and backups

- `nvim`, `yazi`, `git`, `kitty`, `yabai`: symlink into `${XDG_CONFIG_HOME:-~/.config}`.
- `zsh`, `skhd`: symlink to `~/.zshrc` and `~/.skhdrc`.
- `yabai`: also symlink `yabai-restart` into `~/.local/bin`.

Existing destinations are moved into a unique backup directory under
`${XDG_STATE_HOME:-~/.local/state}/dotfiles/backups`; each backup path is printed.
Already-correct links are skipped. Every installation that changes files records their original
paths in `manifest.tsv`, including destinations that did not previously exist.

Preview an installation or restore without changing files:

```sh
./link_configs.sh --dry-run --darwin
./link_configs.sh --dry-run --restore /path/to/backup-directory
./link_configs.sh --restore /path/to/backup-directory
```

Use the backup directory printed by the installer and the same `HOME` and
`XDG_CONFIG_HOME` values as the original installation. Restore moves old files
back, removes destinations that were originally absent, and preserves current
files in a unique `restored-current.*` directory inside that backup. A completed
restore cannot be run twice. Backups made before manifests were introduced must
be restored manually. If installation fails or is interrupted, the destination
being installed is rolled back immediately; earlier successful changes can be
undone with `--restore`.
Any partial output is preserved in the backup with a `.partial` suffix. Restore
is sequential; if interrupted, inspect the original backup and its preserved
current files before completing recovery manually.

## Kitty configuration

`kitty/kitty.conf` includes
`current-theme.conf` (Base4Tone), a block cursor, interactive scrolling,
disabled audio bells and dynamic opacity. SSH kitten settings are in
`kitty/ssh.conf`.

Apply with `./link_configs.sh kitty` and restart Kitty.

## Neovim theme

Neovim uses Tokyo Night (`tokyonight-night`) with non-italic comments.
Its theme is configured in `nvim/lua/plugins/colorscheme.lua`.

Launching `nvim` (or the `vim` alias) lazily loads NVM before starting Neovim,
so Node-based language servers inherit the Node executable on `PATH`.
