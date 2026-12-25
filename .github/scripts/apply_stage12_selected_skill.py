#!/usr/bin/env python3
"""Apply the selected-skill controls and profile HUD pass to recovered JUJUTSU CRAFT source."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1]).resolve()
if not (root / "build.gradle").is_file():
    raise SystemExit(f"Not a JUJUTSU CRAFT project root: {root}")

def replace(rel, old, new, count=1):
    path = root / rel
    source = path.read_text(encoding="utf-8")
    found = source.count(old)
    if found < count:
        raise SystemExit(f"Expected {count} occurrence(s) in {rel}, found {found}: {old[:100]!r}")
    path.write_text(source.replace(old, new, count), encoding="utf-8")

# Selected ability is persisted; legacy saves default safely to slot 1.
replace("src/main/java/ru/jujutsucraft/data/SorcererData.java",
        'Map.of("clan", "none", "faction", "sorcerer", "quest", "none")',
        'Map.of("clan", "none", "faction", "sorcerer", "quest", "none", "ability_slot", "1")')

# One canonical cost calculation feeds both server casting and the HUD.
replace("src/main/java/ru/jujutsucraft/combat/CombatService.java",
        '    static String cooldownKey(int slot) { return "ability_cooldown_" + slot; }',
        '''    static String cooldownKey(int slot) { return "ability_cooldown_" + slot; }

    public static int costFor(SorcererData data, int slot) {
        if (slot < 1 || slot > 4) return 0;
        int discount = ru.jujutsucraft.progression.ClanService.costDiscount(data, data.techniqueId());
        return Math.max(1, COSTS[slot - 1] - discount);
    }''')
replace("src/main/java/ru/jujutsucraft/combat/CombatService.java",
        '        int clanDiscount = ru.jujutsucraft.progression.ClanService.costDiscount(data, technique.id());\n        int finalCost = Math.max(1, COSTS[slot - 1] - clanDiscount);',
        '        int finalCost = costFor(data, slot);')

# Remove the active temporary awakening/ultimate action. Grade-4 technique awakening remains progression.
replace("src/main/java/ru/jujutsucraft/combat/ActionService.java",
        '    private static final int AWAKENING_COOLDOWN_TICKS = 600;\n', '')
replace("src/main/java/ru/jujutsucraft/combat/ActionService.java",
        '        decrement(data, updates, "awakening_cooldown_ticks");\n', '')
replace("src/main/java/ru/jujutsucraft/combat/ActionService.java",
        '            case "ability" -> CombatService.cast(player, value);',
        '            case "ability" -> CombatService.cast(player, selectedAbility(player.getData(ModAttachments.SORCERER_DATA)));\n            case "ability_next" -> nextAbility(player);')
replace("src/main/java/ru/jujutsucraft/combat/ActionService.java",
        '            case "awakening" -> activateAwakening(player);\n', '')
action = root / "src/main/java/ru/jujutsucraft/combat/ActionService.java"
source = action.read_text(encoding="utf-8")
if "private static void activateAwakening(" in source:
    start = source.index("    private static void activateAwakening(")
    end = source.index("    private static void dash(", start)
    source = source[:start] + source[end:]
    action.write_text(source, encoding="utf-8")
replace("src/main/java/ru/jujutsucraft/combat/ActionService.java",
        'import net.minecraft.world.effect.MobEffectInstance;\n', '')
replace("src/main/java/ru/jujutsucraft/combat/ActionService.java",
        'import net.minecraft.world.effect.MobEffects;\n', '')
replace("src/main/java/ru/jujutsucraft/combat/ActionService.java",
        '    private static void dash(ServerPlayer player) {',
        '''    private static int selectedAbility(SorcererData data) {
        try { return Math.max(1, Math.min(4, Integer.parseInt(data.selection("ability_slot")))); }
        catch (NumberFormatException ignored) { return 1; }
    }

    private static void nextAbility(ServerPlayer player) {
        SorcererData data = player.getData(ModAttachments.SORCERER_DATA);
        int next = selectedAbility(data) % 4 + 1;
        player.setData(ModAttachments.SORCERER_DATA, data.withSelection("ability_slot", Integer.toString(next)));
        player.sendSystemMessage(Component.literal("§dВыбран навык " + next + "/4"));
        PlayerSync.sync(player);
    }

    private static void dash(ServerPlayer player) {''')
replace("src/main/java/ru/jujutsucraft/combat/ActionService.java",
        'player.push(look.x * 1.25, 0.12, look.z * 1.25);',
        'player.push(-look.x * 1.25, 0.12, -look.z * 1.25);')

# R cycles the selected skill; Z uses it. Domain is now accessed from the B menu.
replace("src/main/java/ru/jujutsucraft/client/ClientModEvents.java",
        '''    public static final KeyMapping SKILL_1 = key("key.jujutsucraft.skill1", GLFW.GLFW_KEY_1);
    public static final KeyMapping SKILL_2 = key("key.jujutsucraft.skill2", GLFW.GLFW_KEY_2);
    public static final KeyMapping SKILL_3 = key("key.jujutsucraft.skill3", GLFW.GLFW_KEY_3);
    public static final KeyMapping SKILL_4 = key("key.jujutsucraft.skill4", GLFW.GLFW_KEY_4);
    public static final KeyMapping DOMAIN = key("key.jujutsucraft.domain", GLFW.GLFW_KEY_R);
    public static final KeyMapping AWAKENING = key("key.jujutsucraft.awakening", GLFW.GLFW_KEY_G);
    public static final KeyMapping DASH = key("key.jujutsucraft.dash", GLFW.GLFW_KEY_Q);''',
        '''    public static final KeyMapping SKILL_USE = key("key.jujutsucraft.skill_use", GLFW.GLFW_KEY_Z);
    public static final KeyMapping SKILL_NEXT = key("key.jujutsucraft.skill_next", GLFW.GLFW_KEY_R);
    public static final KeyMapping DASH = key("key.jujutsucraft.dash", GLFW.GLFW_KEY_LEFT_ALT);''')
replace("src/main/java/ru/jujutsucraft/client/ClientModEvents.java",
        '''        event.register(OPEN_MENU); event.register(SKILL_1); event.register(SKILL_2); event.register(SKILL_3);
        event.register(SKILL_4); event.register(DOMAIN); event.register(AWAKENING); event.register(DASH);''',
        '        event.register(OPEN_MENU); event.register(SKILL_USE); event.register(SKILL_NEXT); event.register(DASH);')
replace("src/main/java/ru/jujutsucraft/client/ClientGameEvents.java",
        '''        while (ClientModEvents.SKILL_1.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability", 1));
        while (ClientModEvents.SKILL_2.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability", 2));
        while (ClientModEvents.SKILL_3.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability", 3));
        while (ClientModEvents.SKILL_4.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability", 4));
        while (ClientModEvents.DOMAIN.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("domain", 0));
        while (ClientModEvents.AWAKENING.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("awakening", 0));''',
        '''        while (ClientModEvents.SKILL_USE.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability", 0));
        while (ClientModEvents.SKILL_NEXT.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability_next", 0));''')

# Sync selected skill, all four effective CE costs, and all four server cooldowns.
replace("src/main/java/ru/jujutsucraft/network/PlayerSync.java",
        'import ru.jujutsucraft.achievements.AchievementService;',
        'import ru.jujutsucraft.achievements.AchievementService;\nimport ru.jujutsucraft.combat.CombatService;')
replace("src/main/java/ru/jujutsucraft/network/PlayerSync.java",
        '    public static void sync(ServerPlayer player) {',
        '''    private static int selectedAbility(SorcererData data) {
        try { return Math.max(1, Math.min(4, Integer.parseInt(data.selection("ability_slot")))); }
        catch (NumberFormatException ignored) { return 1; }
    }
    public static void sync(ServerPlayer player) {''')
replace("src/main/java/ru/jujutsucraft/network/PlayerSync.java",
        '        tag.putString("technique", d.techniqueId());',
        '''        tag.putString("technique", d.techniqueId());
        tag.putInt("ability_slot", selectedAbility(d));
        for (int slot = 1; slot <= 4; slot++) {
            tag.putInt("ability_cost_" + slot, CombatService.costFor(d, slot));
            tag.putInt("ability_cooldown_" + slot, d.stat("ability_cooldown_" + slot));
        }''')

replace("src/main/java/ru/jujutsucraft/client/ClientSorcererData.java",
        '    public static int offerTarget = 5, offerXp = 75, offerReputation = 5, questTarget;',
        '''    public static int offerTarget = 5, offerXp = 75, offerReputation = 5, questTarget;
    public static int selectedAbility = 1;
    public static final int[] abilityCosts = new int[4], abilityCooldowns = new int[4];
    public static String techniqueId = "none";''')
replace("src/main/java/ru/jujutsucraft/client/ClientSorcererData.java",
        '        character = tag.getString("character_name"); technique = tag.getString("technique_name");',
        '''        character = tag.getString("character_name"); technique = tag.getString("technique_name");
        techniqueId = tag.getString("technique"); selectedAbility = Math.max(1, Math.min(4, tag.getInt("ability_slot")));
        for (int slot = 1; slot <= 4; slot++) {
            abilityCosts[slot - 1] = tag.getInt("ability_cost_" + slot);
            abilityCooldowns[slot - 1] = tag.getInt("ability_cooldown_" + slot);
        }''')

replace("src/main/java/ru/jujutsucraft/client/ClientGameEvents.java",
        'g.fill(x - 5, y - 5, x + 172, y + 58, 0x990A0B13);',
        'g.fill(x - 5, y - 5, x + 224, y + 72, 0x990A0B13);')
replace("src/main/java/ru/jujutsucraft/client/ClientGameEvents.java",
        '        g.drawString(mc.font, "Техника: " + ClientSorcererData.technique, x, y + 39, 0xFFFFD98A, true);',
        '''        g.drawString(mc.font, "Техника: " + ClientSorcererData.technique, x, y + 39, 0xFFFFD98A, true);
        int slot = ClientSorcererData.selectedAbility;
        int cooldown = ClientSorcererData.abilityCooldowns[slot - 1];
        g.drawString(mc.font, "Навык " + slot + "/4  |  CE: " + ClientSorcererData.abilityCosts[slot - 1]
                + "  |  КД: " + String.format(java.util.Locale.ROOT, "%.1f", cooldown / 20.0) + "с",
                x, y + 53, 0xFFB88CFF, true);
        g.drawString(mc.font, "R — сменить навык   Z — использовать", x, y + 66, 0xFFB7B7C7, true);''')

# Rework B terminal tabs and add a domain category/action button.
replace("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
        '''        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Профиль"), b -> page = "profile").bounds(left, top, 76, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Техника"), b -> page = "technique").bounds(left + 79, top, 76, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Персонаж"), b -> page = "character").bounds(left + 158, top, 76, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Задания"), b -> page = "quests").bounds(left + 237, top, 76, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Достижения"), b -> page = "achievements").bounds(left + 316, top, 76, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Перс. +"), b -> PacketDistributor.sendToServer(new ActionPayload("character_next", 0))).bounds(left, top + 164, 76, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Клан +"), b -> PacketDistributor.sendToServer(new ActionPayload("clan_next", 0))).bounds(left + 80, top + 164, 76, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Контракт +"), b -> PacketDistributor.sendToServer(new ActionPayload("quest_next", 0))).bounds(left + 160, top + 164, 84, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Принять"), b -> PacketDistributor.sendToServer(new ActionPayload("quest_accept", 0))).bounds(left + 248, top + 164, 70, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Закрыть"), b -> onClose()).bounds(left + 322, top + 164, 72, 20).build());''',
        '''        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Проф."), b -> page = "profile").bounds(left, top, 64, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Навыки"), b -> page = "technique").bounds(left + 67, top, 64, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Перс."), b -> page = "character").bounds(left + 134, top, 64, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Задания"), b -> page = "quests").bounds(left + 201, top, 64, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Достиж."), b -> page = "achievements").bounds(left + 268, top, 64, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Домены"), b -> page = "domains").bounds(left + 335, top, 64, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Перс.+"), b -> PacketDistributor.sendToServer(new ActionPayload("character_next", 0))).bounds(left, top + 164, 60, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Клан+"), b -> PacketDistributor.sendToServer(new ActionPayload("clan_next", 0))).bounds(left + 63, top + 164, 60, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Контракт"), b -> PacketDistributor.sendToServer(new ActionPayload("quest_next", 0))).bounds(left + 126, top + 164, 68, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Принять"), b -> PacketDistributor.sendToServer(new ActionPayload("quest_accept", 0))).bounds(left + 197, top + 164, 60, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Домен"), b -> PacketDistributor.sendToServer(new ActionPayload("domain", 0))).bounds(left + 260, top + 164, 64, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Закрыть"), b -> onClose()).bounds(left + 327, top + 164, 72, 20).build());''')
replace("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
        '''                line(g, "Навыки: 1 / 2 / 3 / 4", left, y, 0xFF80D9FF); y += 20;
                line(g, "Домен: R  |  Пробуждение: G  |  Рывок: Q", left, y, 0xFFB7B7C7);''',
        '''                line(g, "Выбран навык: " + ClientSorcererData.selectedAbility + "/4", left, y, 0xFF80D9FF); y += 20;
                for (int slot = 1; slot <= 4; slot++) {
                    int cd = ClientSorcererData.abilityCooldowns[slot - 1];
                    String marker = slot == ClientSorcererData.selectedAbility ? "▶ " : "  ";
                    line(g, marker + "Навык " + slot + "  |  CE " + ClientSorcererData.abilityCosts[slot - 1]
                            + "  |  КД " + String.format(java.util.Locale.ROOT, "%.1f", cd / 20.0) + "с",
                            left, y, slot == ClientSorcererData.selectedAbility ? 0xFFFFD98A : 0xFFFFFFFF);
                    y += 16;
                }
                line(g, "R — следующий навык  |  Z — использовать", left, y, 0xFFB7B7C7);''')
replace("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
        '            case "achievements" -> {',
        '''            case "domains" -> {
                line(g, "РАСШИРЕНИЕ ТЕРРИТОРИИ", left, y, 0xFFB88CFF); y += 22;
                var domain = ru.jujutsucraft.domains.DomainCatalog.find(ClientSorcererData.techniqueId).orElse(null);
                if (domain == null) {
                    line(g, "Для текущей техники домен пока не определён.", left, y, 0xFFFFFFFF); y += 18;
                    line(g, "Пробуждённая техника: " + ClientSorcererData.technique, left, y, 0xFFB7B7C7);
                } else {
                    line(g, domain.name(), left, y, 0xFFFFFFFF); y += 20;
                    line(g, "Радиус: " + domain.radius() + " блоков", left, y, 0xFF80D9FF); y += 18;
                    line(g, "Длительность: " + domain.durationTicks() / 20 + " сек.", left, y, 0xFFFFFFFF); y += 18;
                    line(g, "Стоимость: " + domain.energyCost() + " CE", left, y, 0xFFFFD98A); y += 24;
                    line(g, "Для активации нажми кнопку «Домен» внизу.", left, y, 0xFFB7B7C7);
                }
            }
            case "achievements" -> {''')

# Update localizations: remove old hotbar skills, active awakening and domain hotkey.
for lang in ("ru_ru.json", "en_us.json"):
    path = root / "src/main/resources/assets/jujutsucraft/lang" / lang
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("key.jujutsucraft.skill1", "key.jujutsucraft.skill2", "key.jujutsucraft.skill3",
                "key.jujutsucraft.skill4", "key.jujutsucraft.domain", "key.jujutsucraft.awakening"):
        data.pop(key, None)
    if lang == "ru_ru.json":
        data["key.jujutsucraft.skill_use"] = "Использовать выбранный навык"
        data["key.jujutsucraft.skill_next"] = "Следующий навык"
    else:
        data["key.jujutsucraft.skill_use"] = "Use selected skill"
        data["key.jujutsucraft.skill_next"] = "Select next skill"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Keep static tests tied to actual mechanics rather than old source spelling.
replace("tools/validate_action_guards.py",
        '''    'awakening cooldown checked before CE spend': action.index('awakening_cooldown_ticks") > 0') < action.index('CursedEnergyService.spend(player, 30)'),''',
        '''    'selected skill is server-owned': 'case "ability" -> CombatService.cast(player, selectedAbility(' in action and 'case "ability_next" -> nextAbility(player);' in action,
    'no active ultimate buff action': 'case "awakening"' not in action and 'activateAwakening' not in action,''')
replace("tools/validate_clans.py",
        '"ClanService.costDiscount(data, technique.id())" in combat',
        '"ClanService.costDiscount(data, data.techniqueId())" in combat and "public static int costFor(SorcererData data, int slot)" in combat')

# New focused regression validator; the full preflight discovers validate_*.py automatically.
validator = root / "tools/validate_selected_skill.py"
validator.write_text("""from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
def read(p): return (ROOT / p).read_text(encoding="utf-8")
keys = read("src/main/java/ru/jujutsucraft/client/ClientModEvents.java")
client = read("src/main/java/ru/jujutsucraft/client/ClientGameEvents.java")
action = read("src/main/java/ru/jujutsucraft/combat/ActionService.java")
sync = read("src/main/java/ru/jujutsucraft/network/PlayerSync.java")
combat = read("src/main/java/ru/jujutsucraft/combat/CombatService.java")
screen = read("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java")
checks = {
    "Z uses the selected ability": "GLFW.GLFW_KEY_Z" in keys and 'ActionPayload("ability", 0)' in client,
    "R cycles selected ability": "GLFW.GLFW_KEY_R" in keys and 'ActionPayload("ability_next", 0)' in client,
    "slot selection is persisted server-side": 'withSelection("ability_slot"' in action,
    "client cannot choose arbitrary slot": 'CombatService.cast(player, selectedAbility(' in action,
    "effective CE cost includes clan discount": "ClanService.costDiscount(data, data.techniqueId())" in combat,
    "server syncs all four costs and cooldowns": 'ability_cost_" + slot' in sync and 'ability_cooldown_" + slot' in sync,
    "B menu shows individual skill costs and cooldowns": 'ClientSorcererData.abilityCosts[slot - 1]' in screen and 'ClientSorcererData.abilityCooldowns[slot - 1]' in screen,
    "domain activation is in B menu": 'ActionPayload("domain", 0)' in screen,
    "no separate hotbar skill keys": all(x not in keys for x in ("SKILL_1", "SKILL_2", "SKILL_3", "SKILL_4")),
}
for name, ok in checks.items(): print(("PASS" if ok else "FAIL") + " | " + name)
if not all(checks.values()): raise SystemExit(1)
print(f"Selected-skill checks: {sum(checks.values())}/{len(checks)}")
""", encoding="utf-8")

print("Stage 12 selected-skill and HUD patch applied.")
