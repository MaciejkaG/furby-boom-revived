# Rebuilding the project from your copy of the game

```bash
python3 tools/setup/setup.py "path/to/Furby Boom.ipa"
```

## What it does

1. Checks that the file is version 1.9.0 for iPhone and iPad, by comparing the game data inside with recorded fingerprints.
2. Downloads [AssetRipper](https://github.com/AssetRipper/AssetRipper) 2.1.0 from its GitHub page, checks it, and uses it to turn the game into Unity files.
3. Builds `port/` by following `recipe.xz`: most files are copied, a few hundred are patched, and Unity's settings files are added.
4. Checks the fingerprint of each result. Six small meshes and the app icon are calculated instead and have none.

Temporary files go to `work/setup` and are deleted at the end, except AssetRipper. The script needs about 3 GB of free space.

## Which files work

- **iPhone `.ipa`, version 1.9.0:** yes. The script reads only the game data, not the program itself, which is the part Apple encrypts. So an untouched App Store copy should work too, but only an already decrypted one was tested.
- **Other versions:** no.
- **Android `.apk`:** no. Its files are packed differently, and most of the game is in a separate `.obb` file. It would need its own recipe. An Android *build* of the port doesn't need it: it can come from the same `port/`.

## What is in recipe.xz

Fingerprints, asset IDs, Unity's `.meta` files, and for changed files only the new parts. There are no pictures, sounds, models or scenes in it. The patches for `PlayMaker.dll` and `Fabric.Core.dll` are binary, so they contain pieces of those files, useless without the originals.

## Working on the port

After setup, `port/` is an ordinary Unity project. Git ignores the game files in it, so your changes to them don't show up in `git status`. Running setup again needs `--force` and overwrites them.

The maintainer keeps the full project in a private repository. There:

1. Commit the change.
2. Run `tools/setup/make_recipe.py`, which reads what git has, not uncommitted edits, and commit `recipe.xz`. This needs `original/` and `work/ripout`; see [RECOVERY.md](RECOVERY.md).
3. Run `tools/setup/publish.sh`. It refreshes `work/public`, the public repository, without game files.

A new file written for the project goes into the list `OWN` in `make_recipe.py`, so it is published as it is.
