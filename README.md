# Bedrock Armor HUD

Shows Bedrock players the armour they are wearing beside the hotbar, with durability and the enchantment glint. Inspired by uku's Armor HUD.

![Four pieces of armour beside the hotbar, with enchanted boots](screenshots/armor-hud.png)

It moves over when something is in the offhand:

![The armour beside a shield in the offhand slot](screenshots/armor-hud-shield.png)

## Install

1. Put the jar from [Releases](../../releases) into the server's `mods` folder, next to Fabric API and Geyser-Fabric.
2. Restart the server.

There is no `.mcpack` to install since 1.5.0: the resource pack for Bedrock players is inside the jar. If you update from an older version, you can delete `Bedrock_Armor_HUD.mcpack` from `config/Geyser-Fabric/packs`.

The older releases, up to 1.4.0, are still there. They need the `.mcpack` that comes with them.

Made for Minecraft 26.4.1.

## Commands

- `/armorhud` turns it on or off

## Build

Needs Java 25. Put a Geyser-Fabric jar into `libs`, then run `./gradlew build`. The mod ends up in `build/libs`.

`pack` is the resource pack, and the build puts it into the mod. The scripts in `tools` generated it. They read Minecraft's own files and have fixed paths in them, so they need changing before they run anywhere else.

## License

[GPL 3.0](LICENSE). See [NOTICE](NOTICE) for what it doesn't cover.
