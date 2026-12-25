#!/usr/bin/env python3
"""Stage 52: wire the existing original audio library into core game events."""
from pathlib import Path
import sys

def once(path: Path, old: str, new: str, label: str):
    s = path.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise RuntimeError(f"{label}: expected one anchor in {path.name}, got {n}")
    path.write_text(s.replace(old, new, 1), encoding="utf-8")

def main():
    if len(sys.argv) != 2: return 2
    root = Path(sys.argv[1]).resolve()
    j = root / "src/main/java/ru/jujutsucraft"

    p = j / "domains/DomainService.java"
    once(p, "import net.minecraft.core.particles.ParticleTypes;", "import net.minecraft.core.particles.ParticleTypes;\nimport net.minecraft.sounds.SoundSource;", "domain sound import")
    once(p, "        if (!hostile.isEmpty()) {", "        if (!hostile.isEmpty()) {\n            player.serverLevel().playSound(null, player.blockPosition(), ru.jujutsucraft.registry.ModSounds.COMBAT_DOMAIN_CLASH.get(), SoundSource.PLAYERS, 1.0F, 1.0F);", "domain clash sound")
    once(p, '        player.sendSystemMessage(Component.literal("§5РАСШИРЕНИЕ ТЕРРИТОРИИ: §d" + def.name()));',
         '        player.sendSystemMessage(Component.literal("§5РАСШИРЕНИЕ ТЕРРИТОРИИ: §d" + def.name()));\n        player.serverLevel().playSound(null, player.blockPosition(), ru.jujutsucraft.registry.ModSounds.COMBAT_DOMAIN_START.get(), SoundSource.PLAYERS, 1.0F, 1.0F);\n        var domainAmbience = switch (def.techniqueId()) {\n            case "limitless" -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_SILENT_VOID.get();\n            case "shrine" -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_SHRINE.get();\n            case "idle_transfiguration", "deadly_sentencing" -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_ARCHIVE.get();\n            case "disaster_flames" -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_MAGMA.get();\n            case "disaster_plants" -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_GARDEN.get();\n            case "disaster_tides" -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_OCEAN.get();\n            case "ten_shadows" -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_FOREST.get();\n            case "sky_manipulation" -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_STORM.get();\n            case "ice_formation" -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_VOID.get();\n            default -> ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_TRANSITION.get();\n        };\n        player.serverLevel().playSound(null, player.blockPosition(), domainAmbience, SoundSource.AMBIENT, 0.72F, 1.0F);',
         "domain opening and signature ambience")
    once(p, '            player.sendSystemMessage(Component.literal("§7Домен рассеялся при смене измерения."));',
         '            player.sendSystemMessage(Component.literal("§7Домен рассеялся при смене измерения."));\n            player.serverLevel().playSound(null, player.blockPosition(), ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_TRANSITION.get(), SoundSource.AMBIENT, 0.65F, 0.85F);',
         "domain dimension transition sound")
    once(p, '            player.sendSystemMessage(Component.literal(pactLoad > 0\n                    ? "§5Домен завершён после обета. Сильное выгорание техники."\n                    : "§7Домен завершён. Началось выгорание техники."));',
         '            player.sendSystemMessage(Component.literal(pactLoad > 0\n                    ? "§5Домен завершён после обета. Сильное выгорание техники."\n                    : "§7Домен завершён. Началось выгорание техники."));\n            player.serverLevel().playSound(null, player.blockPosition(), ru.jujutsucraft.registry.ModSounds.AMBIENT_DOMAIN_TRANSITION.get(), SoundSource.AMBIENT, 0.72F, pactLoad > 0 ? 0.72F : 1.0F);',
         "domain end transition sound")

    p = j / "combat/ActionService.java"
    once(p, "        player.hurtMarked = true;", "        player.hurtMarked = true;\n        player.serverLevel().playSound(null, player.blockPosition(), ru.jujutsucraft.registry.ModSounds.COMBAT_DASH.get(), net.minecraft.sounds.SoundSource.PLAYERS, 0.72F, 1.0F);", "dash sound")

    p = j / "combat/CombatService.java"
    once(p, "level.playSound(null, player.blockPosition(), SoundEvents.ENCHANTMENT_TABLE_USE, SoundSource.PLAYERS, 0.65F, 0.8F + slot * 0.12F);",
         "level.playSound(null, player.blockPosition(), ru.jujutsucraft.registry.ModSounds.COMBAT_ABILITY_CAST.get(), SoundSource.PLAYERS, 0.72F, 0.8F + slot * 0.12F);",
         "ability cast sound")

    p = j / "combat/TechniqueAbilityService.java"
    once(p, "        level.playSound(null, p.blockPosition(), sound, SoundSource.PLAYERS, 0.72F, pitch);",
         "        level.playSound(null, p.blockPosition(), sound, SoundSource.PLAYERS, 0.72F, pitch);\n        var signatureSound = p.getData(ModAttachments.SORCERER_DATA).techniqueId().equals(\"reverse_cursed_technique\")\n                ? ru.jujutsucraft.registry.ModSounds.UI_ENERGY_RESTORE.get()\n                : ru.jujutsucraft.registry.ModSounds.COMBAT_ABILITY_RELEASE.get();\n        level.playSound(null, p.blockPosition(), signatureSound, SoundSource.PLAYERS, 0.38F, pitch);",
         "ability release and RCT restoration sound")

    p = j / "entities/ShikigamiService.java"
    once(p, "            existing.getNavigation().stop();\n            player.sendSystemMessage(Component.literal(\"§dСикигами призван к тебе: \" + displayName(id)));",
         "            existing.getNavigation().stop();\n            player.serverLevel().playSound(null, player.blockPosition(), ru.jujutsucraft.registry.ModSounds.AMBIENT_AWAKENING_RESONANCE.get(), net.minecraft.sounds.SoundSource.PLAYERS, 0.55F, 1.15F);\n            player.sendSystemMessage(Component.literal(\"§dСикигами призван к тебе: \" + displayName(id)));",
         "recall shikigami sound")
    once(p, "        if (!player.serverLevel().addFreshEntity(summon)) { player.sendSystemMessage(Component.literal(\"Мир отклонил призыв.\")); return 0; }\n        ru.jujutsucraft.achievements.AchievementService.addProgress(player, \"shikigami_summons\", 1);",
         "        if (!player.serverLevel().addFreshEntity(summon)) { player.sendSystemMessage(Component.literal(\"Мир отклонил призыв.\")); return 0; }\n        player.serverLevel().playSound(null, player.blockPosition(), ru.jujutsucraft.registry.ModSounds.AMBIENT_AWAKENING_RESONANCE.get(), net.minecraft.sounds.SoundSource.PLAYERS, 0.82F, 0.95F);\n        ru.jujutsucraft.achievements.AchievementService.addProgress(player, \"shikigami_summons\", 1);",
         "summon shikigami sound")
    once(p, "        owned.forEach(Entity::discard);\n        player.sendSystemMessage(Component.literal(\"Отозвано сикигами: \" + owned.size()));",
         "        owned.forEach(Entity::discard);\n        if (!owned.isEmpty()) player.serverLevel().playSound(null, player.blockPosition(), ru.jujutsucraft.registry.ModSounds.COMBAT_ABILITY_RELEASE.get(), net.minecraft.sounds.SoundSource.PLAYERS, 0.62F, 0.82F);\n        player.sendSystemMessage(Component.literal(\"Отозвано сикигами: \" + owned.size()));",
         "dismiss shikigami sound")

    p = j / "entities/ShikigamiEntity.java"
    once(p, "server.playSound(null, blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.NEUTRAL, 0.7F, 0.85F + random.nextFloat() * 0.25F);",
         "server.playSound(null, blockPosition(), ru.jujutsucraft.registry.ModSounds.COMBAT_ABILITY_RELEASE.get(), SoundSource.NEUTRAL, 0.72F, 0.85F + random.nextFloat() * 0.25F);",
         "shikigami signature sound")

    p = j / "entities/SorcererNpc.java"
    once(p, "server.playSound(null, blockPosition(), SoundEvents.WITHER_SPAWN, SoundSource.HOSTILE,\n                    combatPhase == 3 ? 0.75F : 0.55F, combatPhase == 3 ? 0.9F : 1.2F);",
         "server.playSound(null, blockPosition(), ru.jujutsucraft.registry.ModSounds.AMBIENT_AWAKENING_ENERGY.get(), SoundSource.HOSTILE,\n                    combatPhase == 3 ? 0.78F : 0.58F, combatPhase == 3 ? 0.82F : 1.08F);",
         "boss phase transition sound")
    once(p, "this.level().playSound(null, this.blockPosition(), SoundEvents.PLAYER_ATTACK_STRONG,\n                    SoundSource.HOSTILE, 0.65F, variantId().equals(\"mahito\") ? 0.82F : 1.08F);",
         "this.level().playSound(null, this.blockPosition(), ru.jujutsucraft.registry.ModSounds.COMBAT_HIT_HEAVY.get(),\n                    SoundSource.HOSTILE, 0.65F, variantId().equals(\"mahito\") ? 0.82F : 1.08F);",
         "NPC heavy hit sound")
    once(p, "server.playSound(null, blockPosition(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.HOSTILE, 0.55F, 0.8F + random.nextFloat() * 0.25F);",
         "server.playSound(null, blockPosition(), ru.jujutsucraft.registry.ModSounds.COMBAT_ABILITY_RELEASE.get(), SoundSource.HOSTILE, 0.62F, 0.8F + random.nextFloat() * 0.25F);",
         "NPC signature ability sound")

    p = root / "tools/validate_npc_combat.py"
    s = p.read_text(encoding="utf-8").replace("SoundEvents.PLAYER_ATTACK_STRONG", "ModSounds.COMBAT_HIT_HEAVY")
    p.write_text(s, encoding="utf-8")

    validator = root / "tools/validate_stage52_audio.py"
    validator.write_text('''#!/usr/bin/env python3
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
J = ROOT / "src/main/java/ru/jujutsucraft"
def read(path): return (J / path).read_text(encoding="utf-8")
sounds = json.loads((ROOT / "src/main/resources/assets/jujutsucraft/sounds.json").read_text(encoding="utf-8"))
checks = {
    "all 74 sound events remain registered": len(sounds) == 74,
    "domain start, clash and transition sounds wired": all(x in read("domains/DomainService.java") for x in ["COMBAT_DOMAIN_START", "COMBAT_DOMAIN_CLASH", "AMBIENT_DOMAIN_TRANSITION"]),
    "domain-specific ambient sound selection": all(x in read("domains/DomainService.java") for x in ["AMBIENT_DOMAIN_SILENT_VOID", "AMBIENT_DOMAIN_SHRINE", "AMBIENT_DOMAIN_MAGMA", "AMBIENT_DOMAIN_GARDEN", "AMBIENT_DOMAIN_OCEAN", "AMBIENT_DOMAIN_FOREST", "AMBIENT_DOMAIN_STORM"]),
    "dash uses dedicated sound": "COMBAT_DASH" in read("combat/ActionService.java"),
    "ability cast uses dedicated sound": "COMBAT_ABILITY_CAST" in read("combat/CombatService.java"),
    "ability release and RCT restore sounds wired": "COMBAT_ABILITY_RELEASE" in read("combat/TechniqueAbilityService.java") and "UI_ENERGY_RESTORE" in read("combat/TechniqueAbilityService.java"),
    "shikigami summon and dismiss sounds wired": "AMBIENT_AWAKENING_RESONANCE" in read("entities/ShikigamiService.java") and "COMBAT_ABILITY_RELEASE" in read("entities/ShikigamiService.java"),
    "shikigami signature sound wired": "COMBAT_ABILITY_RELEASE" in read("entities/ShikigamiEntity.java"),
    "NPC boss phase and ability sounds wired": "AMBIENT_AWAKENING_ENERGY" in read("entities/SorcererNpc.java") and "COMBAT_ABILITY_RELEASE" in read("entities/SorcererNpc.java"),
    "NPC hit feedback uses custom sound": "COMBAT_HIT_HEAVY" in read("entities/SorcererNpc.java"),
}
for name, ok in checks.items(): print(("PASS" if ok else "FAIL") + " | " + name)
print(f"Stage 52 audio checks: {sum(checks.values())}/{len(checks)}")
raise SystemExit(0 if all(checks.values()) else 1)
''', encoding="utf-8")
    docs = root / "docs/STAGE52_AUDIO_INTEGRATION_RU.md"
    docs.write_text("""# Stage 52 — интеграция звука

Подключены уже существующие оригинальные звуковые ресурсы к игровым событиям:
- раскрытие домена, столкновение барьеров, завершение и смена измерения;
- тематические амбиент-звуки для разных типов доменов;
- активация и выпуск способности, отдельный звук восстановления RCT;
- рывок;
- призыв, возврат и отзыв сикигами;
- особые действия сикигами;
- фазы боссов, особые способности NPC и тяжёлые попадания.

Новые аудиофайлы не копировались и не извлекались из аниме. Используются уже имеющиеся ресурсы мода.
Проверка Stage 52 статическая: фактическая громкость, микширование, позиционирование и отсутствие нежелательных наложений требуют теста в Minecraft.
""", encoding="utf-8")
    print("Stage 52 audio integration applied.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
