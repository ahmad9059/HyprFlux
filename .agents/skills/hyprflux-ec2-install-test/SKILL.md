---
name: hyprflux-ec2-install-test
description: >
  End-to-end validation of the HyprFlux Arch Linux installer on a throwaway AWS
  EC2 instance, using the exact public one-liner
  `sh <(curl -fsSL https://www.hyprflux.dev/install)`. Use this skill when asked
  to test the install script, verify an installer change, reproduce a
  fresh-install failure, or validate the bootstrap/headless path on a clean
  Arch image. Covers launching the right AMI and root device, connecting as the
  `arch` user, running the installer detached with no terminal, verifying the
  deployed desktop config headlessly, capturing logs, and terminating the
  instance. Do not use for ISO/archiso builds or graphical/session testing —
  EC2 has no GPU or display, so only packages and on-disk config are validated.
metadata:
  author: ahmad9059
  last-updated: '2026-12-12'
  keywords:
    - hyprflux
    - ec2
    - aws
    - installer
    - arch-linux
    - headless
    - regression
---

# HyprFlux installer test on EC2

Validate that `install.sh` provisions a complete HyprFlux desktop from a **bare,
fresh Arch image** with **no manual preparation**. The instance is disposable and
should be terminated after evidence is captured.

## When to use

- "Test the HyprFlux install script" / "verify install.sh" / "reproduce a fresh-install bug".
- After changing `install.sh`, `dotsSetup.sh`, `modules/*`, `base-installer/*`, or `base-dots/*`.
- Confirming the bootstrap works with no `TERM`, no keyring, and no `git`.

## What this does and does NOT prove

| Proves | Does NOT prove |
|---|---|
| Bootstrap → clone → base installer → 16 modules complete | Graphical/Hyprland session behaviour |
| Packages install; configs land in `~/.config` | GPU / monitor / VRR / cursor rendering |
| All Lua/JSON/shell configs parse | Audio, Bluetooth hardware, SDDM visuals |
| `Hyprland --verify-config` passes | Wallpaper daemon visuals |

EC2 has no GPU/display: expect monitor-detection fallbacks and "waybar not running"
warnings. Those are **not** failures.

## Prerequisites

- AWS CLI v2 installed and authenticated: `aws sts get-caller-identity`.
- IAM rights to create key pairs, security groups, and instances.
- A local SSH private key path (create one below if needed).
- Region used throughout: **`ap-south-1`** (change consistently if testing another).

Hard-coded values verified for this project:

| Item | Value |
|---|---|
| Arch std AMI | `ami-063f1e10114bfe522` (`arch-linux-std-hvm-2026.12.01`, x86_64) |
| Arch LTS AMI | `ami-0f3bbeef04967a3b4` (`arch-linux-lts-hvm-2026.12.01`, x86_64) |
| AMI root device | **`/dev/sda1`** (NOT `/dev/xvda` — see pitfalls) |
| SSH user | **`arch`** (root login is blocked by the image) |
| Instance type | `t3.micro` (2 vCPU / 1 GB) — add swap; use `t3.small` if AUR builds OOM |
| Disk | 30 GB gp3, delete-on-termination |
| Runtime | ~12–15 min for the full install |

## Step 0 — Preflight

```bash
export AWS_REGION=ap-south-1
export AMI=ami-063f1e10114bfe522
export KEYNAME=hyprflux-test
export KEYFILE=$HOME/.ssh/hyprflux-test.pem
export SGNAME=hyprflux-test-sg

aws sts get-caller-identity
aws ec2 describe-images --region "$AWS_REGION" --image-ids "$AMI" \
  --query 'Images[0].[Name,Architecture,RootDeviceName,State]' --output text
```

`RootDeviceName` must come back as `/dev/sda1`. If it differs, use that value in
Step 3 or the 30 GB volume attaches as a **second, unused disk** and `/` stays 8 GB.

## Step 1 — Key pair (idempotent)

```bash
if [ ! -f "$KEYFILE" ]; then
  aws ec2 create-key-pair --region "$AWS_REGION" --key-name "$KEYNAME" \
    --query 'KeyMaterial' --output text > "$KEYFILE"
  chmod 600 "$KEYFILE"
fi
```

Never print key material to the conversation; write it straight to a `chmod 600` file.

## Step 2 — Security group allowing SSH from your IP only

```bash
MYIP=$(curl -fsS https://checkip.amazonaws.com)
VPC=$(aws ec2 describe-vpcs --region "$AWS_REGION" \
  --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)

SG=$(aws ec2 create-security-group --region "$AWS_REGION" \
  --group-name "$SGNAME" --description "HyprFlux install test SSH" \
  --vpc-id "$VPC" --query 'GroupId' --output text 2>/dev/null \
  || aws ec2 describe-security-groups --region "$AWS_REGION" \
     --filters Name=group-name,Values="$SGNAME" Name=vpc-id,Values="$VPC" \
     --query 'SecurityGroups[0].GroupId' --output text)

aws ec2 authorize-security-group-ingress --region "$AWS_REGION" \
  --group-id "$SG" --protocol tcp --port 22 --cidr "$MYIP/32" 2>/dev/null || true
```

## Step 3 — Launch (correct root device + public IP + 30 GB)

```bash
SUBNET=$(aws ec2 describe-subnets --region "$AWS_REGION" \
  --filters Name=default-for-az,Values=true \
  --query 'Subnets[0].SubnetId' --output text)

IID=$(aws ec2 run-instances --region "$AWS_REGION" \
  --image-id "$AMI" \
  --instance-type t3.micro \
  --key-name "$KEYNAME" \
  --security-group-ids "$SG" \
  --subnet-id "$SUBNET" \
  --associate-public-ip-address \
  --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":30,"VolumeType":"gp3","DeleteOnTermination":true}}]' \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=hyprflux-install-test}]' \
  --query 'Instances[0].InstanceId' --output text)
echo "$IID"
```

## Step 4 — Wait and connect

```bash
aws ec2 wait instance-running  --region "$AWS_REGION" --instance-ids "$IID"
aws ec2 wait instance-status-ok --region "$AWS_REGION" --instance-ids "$IID"
IP=$(aws ec2 describe-instances --region "$AWS_REGION" --instance-ids "$IID" \
  --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
echo "$IP"
```

SSH as **`arch`**, never root:

```bash
ssh -i "$KEYFILE" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=25 "arch@$IP" \
  'id; cat /etc/os-release | head -2; uname -r; free -h | head -2; df -h / | tail -1'
```

- Root gives: `Please login as the user "arch" rather than the user "root".`
- First ~30–60 s the port can be **refused** — sshd is still starting; retry.

## Step 5 — Prepare the image with `pacman_init.sh` (default profile)

The Arch AMI ships `/etc/pacman.d/pacman_init.sh`. Run it as root **before** the
installer. It initializes/populates the pacman keyring and writes a region-aware
reflector mirrorlist (for `ap-south-1`: `IN,SG,US`), which makes package
downloads fast and keeps the chaotic-AUR CDN reachable.

```bash
ssh -i "$KEYFILE" "arch@$IP" 'sudo bash /etc/pacman.d/pacman_init.sh'
ssh -i "$KEYFILE" "arch@$IP" 'sudo pacman -Syy; echo "--- mirrors ---"; head -6 /etc/pacman.d/mirrorlist; echo "--- keyring ---"; pacman-key --list-keys 2>/dev/null | head -3'
```

Why this matters: without fast mirrors, `yay -S waybar-git` can miss the
chaotic-AUR binary and fall back to an **AUR source build** (meson + ninja + LTO).
On `t3.micro` that adds 20–40 minutes and can OOM.

**Confirm chaotic-AUR actually serves the prebuilt packages** (the installer adds
the repo via `scripts/initial.sh`; check after it has run):

```bash
ssh -i "$KEYFILE" "arch@$IP" 'pacman -Sl chaotic-aur 2>/dev/null | grep -E "^(chaotic-aur )?(waybar-git|mpvpaper) " || echo "chaotic not yet synced"'
```

### Two test profiles — pick deliberately

| Profile | Prep | What it validates |
|---|---|---|
| **A. Full install readiness** (default) | Run `pacman_init.sh`, swap | Realistic user install; chaotic-AUR binaries; fast mirrors |
| **B. Bootstrap self-healing** | **No** keyring/mirror prep; swap only | `install.sh` initializes a missing keyring, survives `TERM=dumb`/unset |

For Profile B, first assert the box is untouched:

```bash
ssh -i "$KEYFILE" "arch@$IP" 'ls -d /etc/pacman.d/gnupg 2>&1 || echo "keyring: ABSENT"; command -v git || echo "git: missing"; echo "TERM=${TERM:-<unset>}"'
```
Expected: keyring **ABSENT**, git **missing**, `TERM=dumb` (or unset).

Check `/` is ~30 GB. This AMI's `growpart` runs on boot and expands the filesystem.
If it did not, run on the instance:
`sudo growpart /dev/nvme0n1 1 && sudo resize2fs /dev/nvme0n1p1`.

## Step 6 — Swap (memory relief only, 1 GB RAM)

Not an installer fix; it prevents compiler/LTO spikes from OOM-killing. Swap does
**not** avoid an AUR source build — run `pacman_init.sh` (Step 5) or use `t3.small`
if `waybar-git` still builds from source. Keep upstream behaviour identical otherwise.

```bash
ssh -i "$KEYFILE" "arch@$IP" 'sudo fallocate -l 4G /swapfile || sudo dd if=/dev/zero of=/swapfile bs=1M count=4096 status=none; sudo chmod 600 /swapfile; sudo mkswap /swapfile >/dev/null; sudo swapon /swapfile; free -h | head -3'
```

## Step 7 — Run the exact public one-liner, detached, headless

Always run it in a detached session with stdin closed and an explicit exit sentinel;
an SSH interruption must not kill the install. Use `env -u TERM` to also exercise
the headless path (no terminal).

```bash
ssh -i "$KEYFILE" "arch@$IP" 'bash -s' <<'REMOTE'
set -e
cat > "$HOME/hf-run.sh" <<'EOS'
#!/bin/bash
set -o pipefail
echo "=== START $(date -Is) TERM=${TERM:-<unset>} ==="
sh <(curl -fsSL https://www.hyprflux.dev/install)
rc=$?
echo "=== EXIT:$rc $(date -Is) ==="
echo "$rc" > "$HOME/.hf-exit"
EOS
chmod +x "$HOME/hf-run.sh"
rm -f "$HOME/.hf-exit" "$HOME/hf-install.log"
env -u TERM setsid nohup "$HOME/hf-run.sh" > "$HOME/hf-install.log" 2>&1 < /dev/null &
echo "started pid $!"
REMOTE
```

Before testing, confirm the served script is current (deploy lag causes false failures):

```bash
curl -fsSL https://www.hyprflux.dev/install | grep -c "pacman-key --init"   # >0
```

## Step 8 — Watch remotely (never rely on one long SSH session)

```bash
ssh -i "$KEYFILE" -o ServerAliveInterval=30 "arch@$IP" \
  'for i in $(seq 1 360); do [ -f "$HOME/.hf-exit" ] && break; sleep 30; done; echo "EXIT=$(cat "$HOME/.hf-exit" 2>/dev/null || echo TIMEOUT)"'
```

Poll only occasionally for progress:

```bash
ssh -i "$KEYFILE" "arch@$IP" 'sed "s/\x1b\[[0-9;]*m//g" ~/hf-install.log | tail -30'
```

## Step 9 — Verification checklist (run after exit 0)

```bash
ssh -i "$KEYFILE" "arch@$IP" 'bash -s' <<'REMOTE'
# packages that must be present
for p in hyprland waybar-git hyprlock hypridle sddm kitty foot rofi swaync \
         wlogout awww mpvpaper yay cliphist grim slurp swappy; do
  printf "%-14s " "$p"; pacman -Q "$p" 2>/dev/null || echo MISSING
done

# deployed config
for f in ~/.config/hypr/hyprland.lua ~/.config/hypr/UserConfigs/window-rules.lua \
         ~/.config/waybar/config ~/.config/rofi/config.rasi \
         ~/.config/swaync/config.json ~/.config/foot/foot.ini ~/.tmux.conf ~/.zshrc; do
  [ -e "$f" ] && echo "OK   $f" || echo "MISS $f"
done

# every Lua file parses
fail=0; while IFS= read -r -d '' f; do luac -p "$f" 2>/dev/null || fail=$((fail+1)); done < <(find ~/.config/hypr -name '*.lua' -print0)
echo "lua failures=$fail"

foot --check-config && echo "foot OK"
python3 -c "import json,pathlib; json.loads(pathlib.Path.home().joinpath('.config/waybar/Modules').read_text()); print('waybar JSON OK')"
systemctl is-enabled sddm
cd ~/HyprFlux && bash scripts/verify-hyprland-config.sh 2>&1 | tail -3
REMOTE
```

Pass criteria:

- `EXIT=0` from the sentinel file.
- `grep -c "\[ERROR\]" ~/hf-install.log` → **0**.
- `grep -c "exited with status" ~/hf-install.log` → **0** (per-script abort warning).
- All packages above installed — **especially `hyprlock`, `hypridle`** and `waybar-git`.
- `systemctl is-enabled sddm` → **enabled**.
- `lua failures=0`, foot OK, waybar JSON OK.
- `verify-hyprland-config.sh` prints `config ok`.
- `["[OK] Dotfiles setup complete! (16 modules ran)"]` in the log.

> **Exit 0 is necessary but not sufficient.** The base installer runs each
> script as a child and historically ignored its exit status, so a script can
> abort halfway (`set -e` + a failing command) and still yield `EXIT=0` with a
> half-provisioned desktop — e.g. `hyprlock`/`hypridle` missing and `sddm`
> disabled. Always assert the items above, not just the exit code.

## Step 10 — Capture evidence, then terminate

Copy logs **before** terminating (a terminate racing `scp` drops the connection):

```bash
scp -i "$KEYFILE" "arch@$IP:~/hf-install.log" /tmp/hyprflux-ec2-install.log
scp -i "$KEYFILE" "arch@$IP:~/HyprFlux/logs/dotsSetup.log" /tmp/hyprflux-ec2-dotsSetup.log 2>/dev/null || true
aws ec2 terminate-instances --region "$AWS_REGION" --instance-ids "$IID"
aws ec2 wait instance-terminated --region "$AWS_REGION" --instance-ids "$IID"
```

The key pair and security group are free to keep; delete them only if asked.
Always report the instance was terminated and the approximate cost
(`t3.micro` ≈ $0.01/h in `ap-south-1`; full run ≈ 13 min).

## Expected, non-fatal warnings (headless)

```
Could not detect monitor resolution ... Falling back to 1920x1080@60
Waybar not running. Style will apply on next launch.
'/etc/sddm.conf' not found. Creating it...
```

## Failure triage — environment vs real bug

| Symptom | Meaning |
|---|---|
| `keyring is not writable` / `Public keyring not found` | Bootstrap tried `pacman -Sy` before the keyring existed → real installer bug (fixed by initializing the keyring in `install.sh`). |
| `TERM environment variable not set` / `clear: terminal 'dumb' unknown` | Unset/`dumb` `TERM` under `set -e` → real installer bug (fixed by `export TERM` default + guarded `clear`/`tput`). |
| `EXIT=0` but `hyprlock`/`hypridle` missing, `sddm` disabled | A base-installer script aborted under `set -e` (classically bare `tput civis` with `TERM=dumb`) while the parent ignored its exit code. Fixed by guarding `tput` in `Global_functions.sh` and warning in `execute_script`. |
| `base-dots/config differs from .config/` | Parity check followed a dangling symlink → use `diff -rq --no-dereference`, and never commit runtime symlinks. |
| `Could not detect monitor resolution` | Expected: no compositor running. |
| `waybar JSON: Missing ','` | Real bug in `16-hardware-detect.sh` hwmon rewrite if it appears. |
| OOM / `Killed` during AUR build | Add swap or use `t3.small`; not an installer bug. |
| `Connection refused` on first SSH | sshd not up yet; retry. |

## Pitfalls (learned the hard way)

1. **Device name must match the AMI.** This AMI's root device is `/dev/sda1`.
   Using `/dev/xvda` attaches the 30 GB volume as a *second* disk and leaves `/`
   at 8 GB (install will run out of space).
2. **Log in as `arch`, not `root`.** Root is rejected by the image.
3. **Run `pacman_init.sh` first for normal installs.** Without it, slow mirrors can
   make `yay -S waybar-git` fall back to an AUR **source build** (meson/ninja/LTO),
   adding 20–40 min and risking OOM on `t3.micro`. Skip it **only** when the goal is
   to validate the bootstrap's own keyring/mirror self-healing (Profile B).
4. **Run detached** (`setsid nohup … </dev/null`). A dropped SSH session otherwise
   kills the install; watch a sentinel file instead of holding one long connection.
5. **Copy logs before terminating.**
6. **Verify the served one-liner is current** before blaming the installer.
7. **No GPU/display** — never assert on Hyprland runtime state, only config parsing
   and installed files.
8. **The install log can become one giant line.** Progress spinners overwrite
   without newlines, so `tail` can dump hundreds of KB. Prefer process inspection
   (`pgrep -af 'meson|ninja|makepkg|pacman'`) and `pacman -Q <pkg>` to see stage.
9. **`EXIT=0` does not mean "fully provisioned".** Base-installer scripts run as
   children with `set -e`; a failing `tput`/command aborts one script silently.
   Always assert `hyprlock`, `hypridle`, `waybar-git` and `systemctl is-enabled sddm`.

## Copy-paste fast path

Everything from Step 0–Step 8 in one block for an experienced agent; still verify
`RootDeviceName` and the served script first.

```bash
set -euo pipefail
export AWS_REGION=ap-south-1 AMI=ami-063f1e10114bfe522 \
       KEYNAME=hyprflux-test KEYFILE=$HOME/.ssh/hyprflux-test.pem SGNAME=hyprflux-test-sg
MYIP=$(curl -fsS https://checkip.amazonaws.com)
VPC=$(aws ec2 describe-vpcs --region "$AWS_REGION" --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
[ -f "$KEYFILE" ] || { aws ec2 create-key-pair --region "$AWS_REGION" --key-name "$KEYNAME" --query KeyMaterial --output text > "$KEYFILE"; chmod 600 "$KEYFILE"; }
SG=$(aws ec2 create-security-group --region "$AWS_REGION" --group-name "$SGNAME" --description "HyprFlux install test SSH" --vpc-id "$VPC" --query GroupId --output text 2>/dev/null || aws ec2 describe-security-groups --region "$AWS_REGION" --filters Name=group-name,Values="$SGNAME" Name=vpc-id,Values="$VPC" --query 'SecurityGroups[0].GroupId' --output text)
aws ec2 authorize-security-group-ingress --region "$AWS_REGION" --group-id "$SG" --protocol tcp --port 22 --cidr "$MYIP/32" 2>/dev/null || true
SUBNET=$(aws ec2 describe-subnets --region "$AWS_REGION" --filters Name=default-for-az,Values=true --query 'Subnets[0].SubnetId' --output text)
IID=$(aws ec2 run-instances --region "$AWS_REGION" --image-id "$AMI" --instance-type t3.micro --key-name "$KEYNAME" --security-group-ids "$SG" --subnet-id "$SUBNET" --associate-public-ip-address --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":30,"VolumeType":"gp3","DeleteOnTermination":true}}]' --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=hyprflux-install-test}]' --query 'Instances[0].InstanceId' --output text)
aws ec2 wait instance-running --region "$AWS_REGION" --instance-ids "$IID"
aws ec2 wait instance-status-ok --region "$AWS_REGION" --instance-ids "$IID"
IP=$(aws ec2 describe-instances --region "$AWS_REGION" --instance-ids "$IID" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
echo "IID=$IID IP=$IP"

# Prepare the image: region mirrors + keyring (so chaotic-AUR binaries are used)
ssh -i "$KEYFILE" -o StrictHostKeyChecking=accept-new "arch@$IP" \
  'sudo bash /etc/pacman.d/pacman_init.sh && sudo pacman -Syy'

# Swap (memory relief)
ssh -i "$KEYFILE" "arch@$IP" \
  'sudo fallocate -l 4G /swapfile || sudo dd if=/dev/zero of=/swapfile bs=1M count=4096 status=none; sudo chmod 600 /swapfile; sudo mkswap /swapfile >/dev/null; sudo swapon /swapfile'

# Run the public one-liner detached
ssh -i "$KEYFILE" "arch@$IP" 'bash -s' <<'REMOTE'
cat > "$HOME/hf-run.sh" <<'EOS'
#!/bin/bash
set -o pipefail
echo "=== START $(date -Is) TERM=${TERM:-<unset>} ==="
sh <(curl -fsSL https://www.hyprflux.dev/install)
rc=$?
echo "=== EXIT:$rc $(date -Is) ==="
echo "$rc" > "$HOME/.hf-exit"
EOS
chmod +x "$HOME/hf-run.sh"
rm -f "$HOME/.hf-exit" "$HOME/hf-install.log"
setsid nohup "$HOME/hf-run.sh" > "$HOME/hf-install.log" 2>&1 < /dev/null &
REMOTE
```
