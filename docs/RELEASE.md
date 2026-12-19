# Prepare the v4.0.0 release

Use the [release issue](https://github.com/gleitoncampos/deep-research-pro/issues/5) to track publication and the [changelog](../CHANGELOG.md) for release notes.

Before tagging, confirm the maintainer-approved license and copyright notice are in the candidate revision, CI is green for that revision, and installation documentation and validation status are current. Review the full tree for private inputs, logs, credentials, generated artifacts and unapproved third-party material. The ZIP procedure uses the approved committed tree, so anything committed there is eligible for inclusion.

## Build and verify the assets

From the repository root, set `RELEASE_REVISION` to the full commit ID already approved for this release. Use a new temporary output directory outside the checkout.

```sh
set -eu
: "${RELEASE_REVISION:?Set RELEASE_REVISION to the approved commit}"
git cat-file -e "${RELEASE_REVISION}^{commit}"
git cat-file -e "${RELEASE_REVISION}:LICENSE"
asset_dir=$(mktemp -d)
archive=deep-research-pro-v4.0.0.zip
git archive --format=zip --prefix=deep-research-pro-v4.0.0/ \
  --output="$asset_dir/$archive" "$RELEASE_REVISION"
(
  cd "$asset_dir"
  sha256sum "$archive" > "$archive.sha256"
  sha256sum -c "$archive.sha256"
  unzip -tq "$archive"
  unzip -Z1 "$archive"
)
printf 'Verified release files are in %s\n' "$asset_dir"
```

Inspect the archive paths before uploading. After publication, download the custom ZIP and its matching checksum from the release page into a clean directory and rerun the checksum and ZIP integrity checks. Verify the tag points to the approved revision and the notes link to installation instructions and describe the observed validation status.

The archive procedure was exercised against the public baseline `43612a3138ebc9123fc2503ba0be2bc84b5f1b71` as a packaging dry run. It produced two byte-identical ZIPs with all 67 tracked files and passed the checksum and ZIP checks. The baseline predates license approval, so it was used only to verify packaging mechanics.
