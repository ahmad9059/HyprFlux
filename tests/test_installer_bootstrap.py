"""Installer bootstrap regressions: fresh-image and headless safety.

These guard the two failures that aborted a real install on a fresh Arch cloud
image: a missing pacman keyring before the first `pacman -Sy`, and an unset
TERM breaking `clear` under `set -e`.
"""
import os
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BootstrapTests(unittest.TestCase):
    def test_installer_defines_a_term_fallback(self):
        text = (ROOT / 'install.sh').read_text()
        self.assertIn('export TERM=xterm-256color', text)
        self.assertIn('"$TERM" == "dumb"', text)

    def test_bootstrap_initializes_a_missing_pacman_keyring(self):
        text = (ROOT / 'install.sh').read_text()
        self.assertIn('pacman-key --init', text)
        self.assertIn('pacman-key --populate archlinux', text)

    def test_keyring_init_happens_before_the_git_bootstrap_install(self):
        text = (ROOT / 'install.sh').read_text()
        self.assertLess(text.index('pacman-key --init'), text.index('Installing git'))

    def test_bootstrap_never_follows_dangling_symlinks_into_wallpaper_paths(self):
        # The runtime preview symlink must not be committed or the parity check
        # (and plain diff) breaks on every other machine.
        self.assertFalse(os.path.lexists(ROOT / '.config/rofi/.current_wallpaper'))
        self.assertIn('.config/rofi/.current_wallpaper', (ROOT / '.gitignore').read_text())

    def test_parity_check_matches_ci_and_does_not_dereference(self):
        text = (ROOT / 'base-installer/install-scripts/dotfiles-main.sh').read_text()
        self.assertIn('diff -rq --no-dereference', text)

    def test_base_installer_tput_calls_are_guarded(self):
        text = (ROOT / 'base-installer/install-scripts/Global_functions.sh').read_text()
        self.assertIn('_tput()', text)
        self.assertRegex(text, r'_tput civis')
        self.assertRegex(text, r'_tput cnorm')
        # No bare capability calls that abort under `set -e`.
        self.assertNotRegex(text, r'(?m)^\s*tput\s+(civis|cnorm)\b')

    def test_execute_script_reports_child_failures(self):
        text = (ROOT / 'base-installer/install.sh').read_text()
        self.assertIn('exited with status', text)

    def test_final_check_uses_current_package_names(self):
        text = (ROOT / 'base-installer/install-scripts/02-Final-Check.sh').read_text()
        for pkg in ('rofi', 'awww', 'waybar-git', 'hyprlock', 'hypridle', 'hyprland'):
            self.assertRegex(text, r'(?m)^\s*' + pkg + r'\s*$')
        self.assertNotIn('rofi-wayland', text)
        self.assertNotIn('swww', text)


if __name__ == '__main__':
    unittest.main()
