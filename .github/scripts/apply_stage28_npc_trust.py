#!/usr/bin/env python3
"""Stage 28 — wire persistent NPC trust to achievements and vendor loyalty pricing."""
from __future__ import annotations

import sys
from pathlib import Path

def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one source anchor, found {count}")
    return source.replace(old, new, 1)

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage28_npc_trust.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()

    npc_path = root / "src/main/java/ru/jujutsucraft/entities/SorcererNpc.java"
    npc = npc_path.read_text(encoding="utf-8")
    npc = replace_once(
        npc,
        "    private void rememberInteraction(Player player, int delta) {\n"
        "        if (level().isClientSide) return;\n"
        "        UUID playerId = player.getUUID();\n"
        "        int nextTrust = Math.max(-8, Math.min(8, relationshipMemory.getOrDefault(playerId, 0) + delta));",
        "    public int trustFor(UUID playerId) {\n"
        "        return relationshipMemory.getOrDefault(playerId, 0);\n"
        "    }\n\n"
        "    private void rememberInteraction(Player player, int delta) {\n"
        "        if (level().isClientSide) return;\n"
        "        UUID playerId = player.getUUID();\n"
        "        int previousTrust = relationshipMemory.getOrDefault(playerId, 0);\n"
        "        int nextTrust = Math.max(-8, Math.min(8, previousTrust + delta));",
        "NPC trust accessor and threshold tracking"
    )
    npc = replace_once(
        npc,
        "        relationshipMemory.remove(playerId);\n"
        "        relationshipMemory.put(playerId, nextTrust);\n"
        "        while (relationshipMemory.size() > MAX_REMEMBERED_PLAYERS) {",
        "        relationshipMemory.remove(playerId);\n"
        "        relationshipMemory.put(playerId, nextTrust);\n"
        "        if (player instanceof ServerPlayer serverPlayer) {\n"
        "            if (previousTrust < 3 && nextTrust >= 3)\n"
        "                ru.jujutsucraft.achievements.AchievementService.unlock(serverPlayer, \"npc_trust_3\");\n"
        "            if (previousTrust < 6 && nextTrust >= 6)\n"
        "                ru.jujutsucraft.achievements.AchievementService.unlock(serverPlayer, \"npc_trust_6\");\n"
        "            if (previousTrust > -3 && nextTrust <= -3)\n"
        "                ru.jujutsucraft.achievements.AchievementService.unlock(serverPlayer, \"npc_hostile_3\");\n"
        "        }\n"
        "        while (relationshipMemory.size() > MAX_REMEMBERED_PLAYERS) {",
        "NPC trust threshold achievements"
    )
    npc = replace_once(
        npc,
        '                serverPlayer.sendSystemMessage(Component.literal("§7Материалы с проклятий обмениваются на печати: /jcraft materials."));',
        '                serverPlayer.sendSystemMessage(Component.literal("§7Материалы с проклятий обмениваются на печати: /jcraft materials."));\n'
        '                if (trustFor(serverPlayer.getUUID()) >= 5)\n'
        '                    serverPlayer.sendSystemMessage(Component.literal("§aТорговец доверяет тебе: скидка 1 печать на каждую покупку."));',
        "Vendor loyalty message"
    )
    npc_path.write_text(npc, encoding="utf-8")

    achievement_path = root / "src/main/java/ru/jujutsucraft/achievements/AchievementService.java"
    achievements = achievement_path.read_text(encoding="utf-8")
    achievements = replace_once(
        achievements,
        '                new Definition("first_npc", "Контакт", "Встреться с магом или проклятием."),',
        '                new Definition("first_npc", "Контакт", "Встреться с магом или проклятием."),\n'
        '                new Definition("npc_trust_3", "Знакомый NPC", "Достигни доверия 3 с одним NPC."),\n'
        '                new Definition("npc_trust_6", "Надёжный союзник", "Достигни доверия 6 с одним NPC."),\n'
        '                new Definition("npc_hostile_3", "Старая обида", "Опусти доверие одного NPC до -3."),',
        "NPC relationship achievement catalogue"
    )
    achievement_path.write_text(achievements, encoding="utf-8")

    tools_path = root / "src/main/java/ru/jujutsucraft/tools/CursedToolService.java"
    tools = tools_path.read_text(encoding="utf-8")
    tools = replace_once(
        tools,
        "    public static boolean equip(ServerPlayer player, String id) {",
        "    private static int nearbyVendorTrustDiscount(ServerPlayer player) {\n"
        "        return player.serverLevel().getEntitiesOfClass(ru.jujutsucraft.entities.SorcererNpc.class,\n"
        "                        player.getBoundingBox().inflate(8.0D), npc -> npc.variantId().equals(\"tool_vendor\"))\n"
        "                .stream().anyMatch(npc -> npc.trustFor(player.getUUID()) >= 5) ? 1 : 0;\n"
        "    }\n\n"
        "    public static boolean equip(ServerPlayer player, String id) {",
        "Nearby trusted vendor lookup"
    )
    tools = replace_once(
        tools,
        '        if (!data.selection("cursed_tool").equals(id) && data.stat("cursed_tool_tokens") < tool.tokenCost()) {\n'
        '            player.sendSystemMessage(Component.literal("Недостаточно печатей инструмента: требуется " + tool.tokenCost() + ". Выполняй контракты /jcraft quest list.")); return false;\n'
        '        }',
        '        boolean changingTool = !data.selection("cursed_tool").equals(id);\n'
        '        int trustDiscount = changingTool && !id.equals("none") && tool.tokenCost() > 0 ? nearbyVendorTrustDiscount(player) : 0;\n'
        '        int payableTokens = changingTool ? Math.max(0, tool.tokenCost() - trustDiscount) : 0;\n'
        '        if (changingTool && data.stat("cursed_tool_tokens") < payableTokens) {\n'
        '            player.sendSystemMessage(Component.literal("Недостаточно печатей инструмента: требуется " + payableTokens\n'
        '                    + (trustDiscount > 0 ? " с учётом скидки за доверие торговца" : "")\n'
        '                    + ". Выполняй контракты /jcraft quest list.")); return false;\n'
        '        }',
        "Trust-adjusted tool seal price"
    )
    tools = replace_once(
        tools,
        '        if (!data.selection("cursed_tool").equals(id)) updated = updated.addStat("cursed_tool_tokens", -tool.tokenCost());',
        '        if (changingTool) updated = updated.addStat("cursed_tool_tokens", -payableTokens);',
        "Trust-adjusted tool seal debit"
    )
    success = '        player.sendSystemMessage(Component.literal(id.equals("none") ? "Проклятый инструмент снят с экипировки." : "Инструмент добавлен в инвентарь: " + tool.name() + ". Возьми его в руку для активации бонуса +" + tool.bonusPercent() + "% к навыкам."));'
    tools = replace_once(
        tools,
        success,
        success + '\n        if (trustDiscount > 0) player.sendSystemMessage(Component.literal("§aСкидка за доверие торговца: -1 печать."));',
        "Vendor discount confirmation"
    )
    tools_path.write_text(tools, encoding="utf-8")

    docs = root / "docs/STAGE28_NPC_TRUST_VENDOR_BENEFITS_RU.md"
    docs.write_text("""# Stage 28 — отношения с NPC влияют на торговлю

## Доверие и достижения
- Память доверия NPC остаётся персональной для каждого игрока и сохраняется в данных NPC.
- При достижении доверия +3 открывается «Знакомый NPC», +6 — «Надёжный союзник».
- Если доверие падает до −3, открывается «Старая обида».
- Существующие социальные решения NPC уже учитывают доверие; добавлены пороговые награды.

## Скидка торговца
- После пяти успешных взаимодействий с конкретным торговцем его доверие достигает +5.
- Пока игрок находится рядом с этим торговцем (8 блоков), каждая смена проклятого инструмента стоит на одну печать меньше.
- Скидка не опускает цену ниже нуля, не действует без торговца рядом и не применяется при повторном выборе уже экипированного инструмента.
- Торговец сообщает о доступной скидке при взаимодействии.

## Совместимость
Старые значения доверия сохраняются; новые пороги вычисляются при следующем взаимодействии. Старые сохранения не сбрасываются.

## Этап 2
Проверить персистентность доверия после выгрузки чанка, скидку только у конкретного торговца, мультиплеер и отсутствие повторного списания печатей.
""", encoding="utf-8")

    for path in (npc_path, achievement_path, tools_path, docs):
        if not path.is_file():
            raise FileNotFoundError(path)
    if "npc_trust_6" not in npc or "nearbyVendorTrustDiscount" not in tools or "npc_hostile_3" not in achievements:
        raise RuntimeError("Stage 28 trust/vendor source integration is incomplete.")
    print("Stage 28 applied: NPC trust achievements and trusted-vendor tool pricing integrated.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
