package yousef.armorhud;

import java.util.Map;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

/**
 * The text the resource pack turns into armour boxes. "s1" shows them, and "s2" moves them over to the hotbar
 * while there is no offhand box. Each worn piece adds its place and picture ("Ha" is a leather helmet), if damaged its
 * place and the length of its durability bar ("H07"), and if enchanted its place and the number of its shining picture ("H20" for
 * leather, "H24" for diamond).
 */
final class ArmorText {
    static final String NOTHING = "s0";
    private static final EquipmentSlot[] SLOTS = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
    private static final Map<String, Character> PICTURES = Map.of("leather", 'a', "chainmail", 'b', "iron", 'c', "golden", 'd',
        "diamond", 'e', "netherite", 'f', "copper", 'g', "turtle", 'h', "elytra", 'i', "carved", 'j');
    private static final char OTHER = 'k';
    /** Everything up to the elytra has a glint picture. */
    private static final char LAST_GLINT = 'i';
    private static final char EMPTY = 'z';
    /** Helmet, chestplate, leggings, boots. */
    private static final String PLACES = "HCLB";

    private ArmorText() {}

    static String build(Player player) {
        StringBuilder out = new StringBuilder();
        boolean offhand = !player.getOffhandItem().isEmpty();
        boolean any = false;
        for (int i = 0; i < SLOTS.length; i++) {
            ItemStack stack = player.getItemBySlot(SLOTS[i]);
            out.append(PLACES.charAt(i));
            if (stack.isEmpty()) {
                out.append(EMPTY);
                continue;
            }
            any = true;
            String name = BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath();
            int end = name.indexOf('_');
            char picture = PICTURES.getOrDefault(end < 0 ? name : name.substring(0, end), OTHER);
            out.append(picture);
            if (stack.isBarVisible()) {
                int length = Math.clamp(stack.getBarWidth(), 0, 13);
                out.append(PLACES.charAt(i)).append((char) ('0' + length / 10)).append((char) ('0' + length % 10));
            }
            if (picture <= LAST_GLINT && stack.hasFoil()) {
                out.append(PLACES.charAt(i)).append('2').append((char) ('0' + picture - 'a'));
            }
        }
        return any ? (offhand ? "s1" : "s1s2") + out : NOTHING;
    }
}
