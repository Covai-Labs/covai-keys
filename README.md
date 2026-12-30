# covai-keys

Local Android release keystores and portable encrypted backups for Linux.
Requires Python 3.10+, current 7-Zip (`7z`), and JDK keytool. Optional rclone and Bitwarden CLI.
Run `python3 test.py` for a disposable restore drill. The wrong-password diagnostic is expected.

## First use

1. Print recovery.html blank. Use Bitwarden to generate and save **two different** random 40-character alphanumeric passwords, one for the Android key and one for backups. Use a separate key password per app. Transcribe them by hand. Never paste secrets into chat, shell commands or Git.
2. Run `./covai-keys create pulari` once. Enter the app password twice. Record the certificate SHA-256. Alias is pulari. The key lives in ~/.local/share/covai-keys/keys/pulari.p12. Never regenerate a released identity.
3. Run `./covai-keys backup` with the archive password. It creates a dated 7z archive with encrypted filenames and checks a trial extraction. Record the path and SHA-256 on paper and in Bitwarden. Keep the digest independent of the archive to detect substitution. Avoid shared or synced home directories.
4. Set FILE to the printed archive path and HASH to the recorded hex digest. These two values are public metadata. Use an existing mounted folder for the USB drive.

```sh
./covai-keys verify "$FILE" "$HASH"
./covai-keys copy "$FILE" "$HASH" "/run/media/$USER/USB"
rclone config userinfo gdrive:
# Only after confirming the intended personal account and private destination
./covai-keys copy "$FILE" "$HASH" gdrive:
```

If necessary use `rclone config` to set up a Google Drive remote named gdrive. Avoid overwriting existing remotes.
Uploads go to Covai-Labs/signing-backups and are downloaded again for comparison. No sync or deletion.
Copy only the encrypted .7z to each consenting phone via USB file transfer. Copy back to a new folder and run
`./covai-keys check RETURNED_FILE "$HASH"`. Eject the USB drive and store separately.
Leave archives closed on phones. Preserve older copies and their passwords. Repeat after any change.

## Recover without Bitwarden

On a trusted clean Linux account, obtain the archive and independently recorded digest.
Run `./covai-keys restore FILE SHA256` and enter the archive password. Existing keys are never replaced.
Run `keytool -list -alias pulari -keystore ~/.local/share/covai-keys/keys/pulari.p12`
with the app password and compare the certificate SHA-256 with the paper record.
Without this tool, verify with sha256sum, extract using 7z x in a private directory and check inventory.json.
Test from an independent copy before release and annually. Store two sealed records separately from backups.

## Scope

- `status` lists local keys and recalculates archive digests. A freshly computed digest cannot establish authenticity.
- Optional `./covai-keys --bw ITEM_UUID backup` or `create pulari` reads an existing password via an unlocked bw CLI session. Pick the matching item. Lock bw and unset BW_SESSION afterwards. Manual entry works with Bitwarden Free.
- Only regular nonempty files with lowercase app aliases and .p12, .asc or .rev extensions in keys/ are included. Protected OpenPGP exports can be included manually. Never put an offline primary key on a connected machine. Live GPG keyrings, vaults and rclone credentials are outside this backup. This tool does not sign APKs or generate OpenPGP identities.
- Optional monthly local checksum check after the first backup (no passwords, no cloud access). Review failures with `journalctl --user -u covai-keys.service`. It does not check backup freshness or replace restore drills.

```sh
install -Dm644 monthly.service ~/.config/systemd/user/covai-keys.service
install -Dm644 monthly.timer ~/.config/systemd/user/covai-keys.timer
systemctl --user daemon-reload
systemctl --user enable --now covai-keys.timer
systemctl --user start covai-keys.service
```
