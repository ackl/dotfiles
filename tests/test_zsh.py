"""Exercise lazy NVM wrappers without loading the user's shell configuration."""

from pathlib import Path
import os
import subprocess
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
NVM_SECTION = (REPO / "zshrc").read_text().split("# ---- lazy nvm", 1)[1]
NVM_SECTION = NVM_SECTION.split("\n", 1)[1].split("# ---- lazy jenv", 1)[0]


class NvmTests(unittest.TestCase):
    def run_zsh(self, script):
        with tempfile.TemporaryDirectory(prefix="dotfiles-nvm-") as directory:
            nvm_dir = Path(directory)
            node_bin = nvm_dir / "versions/node/v24/bin"
            node_bin.mkdir(parents=True)
            for tool in ("node", "npm", "npx", "corepack", "yarn", "pnpm"):
                executable = node_bin / tool
                executable.write_text('#!/bin/sh\nprintf "%s\\n" "$*"\n')
                executable.chmod(0o755)
            # Model NVM's public deactivate operation, including failure.
            (nvm_dir / "nvm.sh").write_text('''
nvm() {
  if [[ $1 == deactivate ]]; then
    [[ $2 == --silent ]] || return 2
    [[ ${FAIL_DEACTIVATE:-0} == 0 ]] || return 42
    path=("${(@)path:#$NVM_BIN}")
    unset NVM_BIN NVM_INC
  fi
}
export NVM_BIN="$NVM_DIR/versions/node/v24/bin"
export NVM_INC="$NVM_DIR/versions/node/v24/include/node"
path=("$NVM_BIN" "${path[@]}")
# Real NVM probes these commands while selecting the initial Node version.
[[ "$(node --version)" == --version ]] || return 1
[[ "$(npm --version)" == --version ]] || return 1
''')
            env = dict(os.environ, NVM_DIR=directory)
            env.pop("NVM_BIN", None)
            result = subprocess.run(
                ["zsh", "-f", "-c", NVM_SECTION + "\n" + script],
                env=env, text=True, capture_output=True, timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_deactivate_preserves_later_path_changes_and_can_reload(self):
        self.run_zsh('''
nvm_on || exit 1
path=("/project/.venv/bin" "${path[@]}" "/extra/tools")
expected=("${(@)path:#$NVM_BIN}")
nvm_off || exit 2
[[ "$PATH" == "${(j.:.)expected}" ]] || exit 3
[[ -z ${NVM_BIN+x} && -z ${NVM_INC+x} ]] || exit 4
(( __NVM_LOADED == 0 )) || exit 5
nvm_off || exit 6
[[ "$PATH" == "${(j.:.)expected}" ]] || exit 7
nvm use default || exit 8
(( __NVM_LOADED == 1 )) || exit 9
nvm_off || exit 10
[[ "$PATH" == "${(j.:.)expected}" ]] || exit 11
''')

    def test_deactivate_failure_keeps_loaded_state(self):
        self.run_zsh('''
nvm_on || exit 1
before="$PATH"
FAIL_DEACTIVATE=1
nvm_off
[[ $? == 42 && "$PATH" == "$before" ]] || exit 2
(( __NVM_LOADED == 1 )) || exit 3
FAIL_DEACTIVATE=0
nvm_off || exit 4
''')

    def test_node_tools_load_on_first_use_and_forward_arguments(self):
        for tool in ("node", "npm", "npx", "corepack", "yarn", "pnpm"):
            with self.subTest(tool=tool):
                self.run_zsh('''
(( __NVM_LOADED == 0 )) || exit 1
''' + tool + ''' "argument with spaces" --version > "$NVM_DIR/result" || exit 2
(( __NVM_LOADED == 1 )) || exit 3
[[ "$(<"$NVM_DIR/result")" == "argument with spaces --version" ]] || exit 4
nvm_off || exit 5
''' + tool + ''' reloaded || exit 6
(( __NVM_LOADED == 1 )) || exit 7
''')

    def test_git_hook_inherits_node_on_first_git_call(self):
        self.run_zsh('''
# Prepare the repository without invoking the lazy wrapper.
command git init -q "$NVM_DIR/repo" || exit 1
cd "$NVM_DIR/repo" || exit 2
print -r -- '#!/bin/sh
node hook-ok > hook-result' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
(( __NVM_LOADED == 0 )) || exit 3
git -c user.name=Test -c user.email=test@example.com -c commit.gpgsign=false commit -q --allow-empty -m test || exit 4
(( __NVM_LOADED == 1 )) || exit 5
[[ "$(<hook-result)" == hook-ok ]] || exit 6
''')

    def test_git_works_without_nvm_installed(self):
        self.run_zsh('''
NVM_DIR="$NVM_DIR/missing"
__BREW_PREFIX=""
git --version || exit 1
(( __NVM_LOADED == 0 )) || exit 2
''')

    def test_agent_git_hook_inherits_node_without_shell_wrappers(self):
        self.run_zsh('''
command git init -q "$NVM_DIR/repo" || exit 1
cd "$NVM_DIR/repo" || exit 2
print -r -- '#!/bin/sh
node agent-hook-ok > hook-result' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
(( __NVM_LOADED == 0 )) || exit 3
# Model an agent invoking external Git from a non-interactive child shell.
/bin/sh -c 'git -c user.name=Test -c user.email=test@example.com -c commit.gpgsign=false commit -q --allow-empty -m test' || exit 4
[[ "$(<hook-result)" == agent-hook-ok ]] || exit 5
(( __NVM_LOADED == 0 )) || exit 6
''')


if __name__ == "__main__":
    unittest.main()
