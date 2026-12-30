package yousef.armorhud;

import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.storage.LevelResource;
import org.geysermc.geyser.GeyserImpl;
import org.geysermc.geyser.session.GeyserSession;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import yousef.hudshare.TurnAll;

/** Shows Bedrock players the armour they are wearing beside the hotbar. /armorhud turns it on or off for each player. */
public final class BedrockArmorHud implements ModInitializer {
    private static final Logger LOG = LoggerFactory.getLogger("Bedrock Armor HUD");
    private final Map<UUID, Channel> channels = new HashMap<>();
    /** Players who turned it off. */
    private final Set<UUID> off = new HashSet<>();
    private Path file;
    private boolean broken;

    @Override
    public void onInitialize() {
        BedrockPack.register(LOG);
        CommandRegistrationCallback.EVENT.register((dispatcher, registries, environment) -> dispatcher.register(
            Commands.literal("armorhud")
                .executes(context -> set(context, off.contains(context.getSource().getPlayerOrException().getUUID())))
                .then(Commands.literal("on").executes(context -> set(context, true)))
                .then(Commands.literal("off").executes(context -> set(context, false)))));
        TurnAll.add("armor", id -> !off.contains(id), this::change);
        ServerLifecycleEvents.SERVER_STARTING.register(this::load);
        ServerPlayConnectionEvents.DISCONNECT.register((handler, server) -> server.execute(() -> {
            channels.remove(handler.player.getUUID());
        }));
        ServerTickEvents.END_SERVER_TICK.register(this::tick);
    }

    private void tick(MinecraftServer server) {
        if (broken) {
            return;
        }
        try {
            GeyserImpl geyser = GeyserImpl.getInstance();
            if (geyser == null) {
                return;
            }
            for (ServerPlayer player : server.getPlayerList().getPlayers()) {
                UUID id = player.getUUID();
                GeyserSession session = geyser.connectionByUuid(id);
                if (session == null) {
                    continue; // Java player
                }
                Channel channel = channels.get(id);
                if (channel == null || channel.session != session) {
                    channel = new Channel(session);
                    channels.put(id, channel);
                }
                Channel target = channel;
                String text = off.contains(id) || player.isSpectator() ? ArmorText.NOTHING : ArmorText.build(player);
                session.ensureInEventLoop(() -> target.tick(text));
            }
        } catch (LinkageError e) {
            broken = true;
            LOG.error("This Geyser version changed something the armor HUD needs, so it is off", e);
        }
    }

    private int set(CommandContext<CommandSourceStack> context, boolean on) throws CommandSyntaxException {
        ServerPlayer player = context.getSource().getPlayerOrException();
        if (!channels.containsKey(player.getUUID())) {
            context.getSource().sendFailure(Component.literal("This armor HUD is for Bedrock players. On Java, use Uku's Armor HUD."));
            return 0;
        }
        change(player.getUUID(), on);
        context.getSource().sendSuccess(() -> Component.literal(on ? "Armor HUD on." : "Armor HUD off."), false);
        return 1;
    }

    private void change(UUID id, boolean on) {
        if (on ? off.remove(id) : off.add(id)) {
            save();
        }
    }

    private void load(MinecraftServer server) {
        off.clear();
        file = server.getWorldPath(LevelResource.ROOT).resolve("bedrock-armorhud-off.txt");
        if (!Files.exists(file)) {
            return;
        }
        try {
            for (String line : Files.readAllLines(file)) {
                try {
                    if (!line.isBlank()) {
                        off.add(UUID.fromString(line.trim()));
                    }
                } catch (IllegalArgumentException e) {
                    LOG.warn("Skipping a line that is not a player id: {}", line);
                }
            }
        } catch (IOException e) {
            LOG.error("Could not read {}", file, e);
        }
    }

    private void save() {
        try {
            Path temp = file.resolveSibling("bedrock-armorhud-off.txt.tmp");
            Files.write(temp, off.stream().map(UUID::toString).sorted().toList());
            Files.move(temp, file, StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) {
            LOG.error("Could not save {}", file, e);
        }
    }
}
