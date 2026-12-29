package yousef.armorhud;

import java.util.regex.Pattern;
import org.geysermc.geyser.session.GeyserSession;
import yousef.hudshare.HudShare;

/** Puts one player's armour in the message all HUD mods share. Only touched on the player's Geyser thread. */
final class Channel {
    private static final Pattern TOKEN = Pattern.compile("[A-Zs](?:[a-z]|[0-9]+)");

    final GeyserSession session;
    private String last = "";
    private String tokens = "";

    Channel(GeyserSession session) {
        this.session = session;
    }

    /** Every tick, with what to show. */
    void tick(String text) {
        if (!text.equals(last)) {
            last = text;
            tokens = TOKEN.matcher(text).replaceAll("v$0");
        }
        HudShare.small(session, "armorhud", text, tokens, "");
    }
}
