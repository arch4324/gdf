#!/usr/bin/env python3
"""Stage 32 — add ten awakened techniques with four server-side signature skills each."""
from pathlib import Path
import sys

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError(f"{label}: expected exactly one anchor, found {text.count(old)}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage32_technique_expansion.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"
    pool = java / "progression/TechniquePool.java"
    replace_once(pool,
        '        t("tool_manipulation", "Проклятая энергия: усиление", TechniqueRarity.COMMON, 220, "Базовое усиление тела и контроль CE.")\n',
        '        t("tool_manipulation", "Проклятая энергия: усиление", TechniqueRarity.COMMON, 220, "Базовое усиление тела и контроль CE."),\n'
        '        t("auspicious_beasts", "Благоприятные звери", TechniqueRarity.RARE, 62, "Четыре боевых аспекта зверя и точечные усиления."),\n'
        '        t("puppet_manipulation", "Манипуляция марионетками", TechniqueRarity.EPIC, 44, "Дистанционные импульсы и управление боевыми куклами."),\n'
        '        t("inverse", "Обратная техника", TechniqueRarity.EPIC, 38, "Изменение направления воздействия и контратаки."),\n'
        '        t("miracles", "Чудеса", TechniqueRarity.RARE, 58, "Накопление удачных исходов и защитные окна."),\n'
        '        t("seance", "Сеанс", TechniqueRarity.EPIC, 34, "Временное усиление тела и вызов отпечатка боевого стиля."),\n'
        '        t("new_shadow_style", "Новый стиль тени", TechniqueRarity.RARE, 72, "Мечевой бой, простая область и точная защита."),\n'
        '        t("cursed_corpse", "Проклятый труп", TechniqueRarity.RARE, 66, "Защитная оболочка и импульсы проклятой куклы."),\n'
        '        t("rot_technique", "Техника гниения", TechniqueRarity.EPIC, 36, "Накопление ослабляющего эффекта и контроль зоны."),\n'
        '        t("simple_domain", "Простая область", TechniqueRarity.RARE, 68, "Контрмеры против давления и короткие защитные окна."),\n'
        '        t("reverse_cursed_technique", "Обратная проклятая энергия", TechniqueRarity.SPECIAL, 16, "Восстановление и стабилизация состояния мага."),\n'
        '        t("barrier_technique", "Барьерная техника", TechniqueRarity.EPIC, 40, "Создание защитных окон и контроль пространства.")\n',
        "append ten techniques to weighted pool")
    abilities = java / "combat/TechniqueAbilityService.java"
    replace_once(abilities,
        '            case "tool_manipulation" -> toolManipulation(player, slot);\n',
        '            case "tool_manipulation" -> toolManipulation(player, slot);\n'
        '            case "auspicious_beasts" -> auspiciousBeasts(player, slot);\n'
        '            case "puppet_manipulation" -> puppetManipulation(player, slot);\n'
        '            case "inverse" -> inverse(player, slot);\n'
        '            case "miracles" -> miracles(player, slot);\n'
        '            case "seance" -> seance(player, slot);\n'
        '            case "new_shadow_style" -> newShadowStyle(player, slot);\n'
        '            case "cursed_corpse" -> cursedCorpse(player, slot);\n'
        '            case "rot_technique" -> rotTechnique(player, slot);\n'
        '            case "simple_domain" -> simpleDomain(player, slot);\n'
        '            case "reverse_cursed_technique" -> reverseCursedTechnique(player, slot);\n'
        '            case "barrier_technique" -> barrierTechnique(player, slot);\n',
        "dispatch new techniques")
    new_methods = '''
    // Stage 32: four distinct, non-ultimate actions for each added technique.
    private static void auspiciousBeasts(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> single(p, 10, 5.0F, t -> mark(t, 100));
            case 2 -> forward(p, 12, 0.45, 7.0F, t -> slow(t, 55, 1));
            case 3 -> { p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 100, 1)); p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 70, 0)); }
            case 4 -> area(p, 8, 10.0F, t -> { t.knockback(0.75, t.getX() - p.getX(), t.getZ() - p.getZ()); mark(t, 80); });
        }
        visual(p, ParticleTypes.CRIT, 20 + slot * 5, SoundEvents.PLAYER_ATTACK_STRONG, 0.82F + slot * 0.08F);
    }

    private static void puppetManipulation(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> forward(p, 16, 0.55, 5.5F, t -> mark(t, 90));
            case 2 -> single(p, 14, 8.0F, t -> { slow(t, 65, 1); t.knockback(0.45, t.getX() - p.getX(), t.getZ() - p.getZ()); });
            case 3 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 90, 0)); p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 90, 1)); }
            case 4 -> area(p, 9, 9.0F, t -> { t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0)); t.knockback(0.8, t.getX() - p.getX(), t.getZ() - p.getZ()); });
        }
        visual(p, ParticleTypes.END_ROD, 18 + slot * 6, SoundEvents.CHAIN_HIT, 0.78F + slot * 0.1F);
    }

    private static void inverse(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 55, 1)); p.addEffect(new MobEffectInstance(MobEffects.GLOWING, 35, 0)); }
            case 2 -> single(p, 8, 9.0F, t -> t.knockback(0.8, t.getX() - p.getX(), t.getZ() - p.getZ()));
            case 3 -> { p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 90, 1)); area(p, 5, 3.5F, t -> slow(t, 45, 1)); }
            case 4 -> forward(p, 13, 0.35, 11.0F, t -> { t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 65, 1)); t.knockback(0.95, t.getX() - p.getX(), t.getZ() - p.getZ()); });
        }
        visual(p, ParticleTypes.FLASH, 16 + slot * 5, SoundEvents.SHIELD_BLOCK, 0.85F + slot * 0.07F);
    }

    private static void miracles(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 100, 0));
            case 2 -> { p.heal(3.0F); p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 80, 0)); }
            case 3 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 1)); p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 70, 0)); }
            case 4 -> { p.heal(5.0F); area(p, 6, 6.0F, t -> { slow(t, 60, 1); t.knockback(0.5, t.getX() - p.getX(), t.getZ() - p.getZ()); }); }
        }
        visual(p, ParticleTypes.TOTEM_OF_UNDYING, 22 + slot * 5, SoundEvents.PLAYER_LEVELUP, 0.8F + slot * 0.08F);
    }

    private static void seance(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 90, 0)); p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 70, 0)); }
            case 2 -> single(p, 12, 7.0F, t -> mark(t, 120));
            case 3 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 1)); p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 80, 1)); }
            case 4 -> forward(p, 12, 0.3, 12.0F, t -> { slow(t, 75, 2); t.knockback(0.65, t.getX() - p.getX(), t.getZ() - p.getZ()); });
        }
        visual(p, ParticleTypes.SOUL, 24 + slot * 5, SoundEvents.ENCHANTMENT_TABLE_USE, 0.75F + slot * 0.09F);
    }

    private static void newShadowStyle(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> forward(p, 10, 0.62, 6.5F, t -> mark(t, 80));
            case 2 -> single(p, 9, 8.0F, t -> slow(t, 55, 1));
            case 3 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 85, 1)); p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 60, 1)); }
            case 4 -> forward(p, 13, 0.25, 12.5F, t -> { t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 65, 0)); t.knockback(0.7, t.getX() - p.getX(), t.getZ() - p.getZ()); });
        }
        visual(p, ParticleTypes.SWEEP_ATTACK, 18 + slot * 5, SoundEvents.PLAYER_ATTACK_SWEEP, 0.9F + slot * 0.08F);
    }

    private static void cursedCorpse(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 0)); p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 100, 0)); }
            case 2 -> area(p, 5, 5.0F, t -> slow(t, 50, 1));
            case 3 -> forward(p, 11, 0.4, 8.0F, t -> { mark(t, 100); t.knockback(0.55, t.getX() - p.getX(), t.getZ() - p.getZ()); });
            case 4 -> area(p, 8, 10.0F, t -> { t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 70, 1)); t.knockback(0.85, t.getX() - p.getX(), t.getZ() - p.getZ()); });
        }
        visual(p, ParticleTypes.CRIT, 20 + slot * 5, SoundEvents.IRON_GOLEM_REPAIR, 0.8F + slot * 0.08F);
    }

    private static void rotTechnique(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> single(p, 11, 4.0F, t -> t.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0)));
            case 2 -> forward(p, 12, 0.35, 6.0F, t -> { t.addEffect(new MobEffectInstance(MobEffects.POISON, 100, 0)); slow(t, 55, 1); });
            case 3 -> area(p, 6, 4.0F, t -> { t.addEffect(new MobEffectInstance(MobEffects.POISON, 120, 1)); t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 70, 0)); });
            case 4 -> area(p, 9, 9.0F, t -> { t.addEffect(new MobEffectInstance(MobEffects.POISON, 140, 1)); t.knockback(0.55, t.getX() - p.getX(), t.getZ() - p.getZ()); });
        }
        visual(p, ParticleTypes.SPORE_BLOSSOM_AIR, 20 + slot * 5, SoundEvents.PLAYER_ATTACK_STRONG, 0.72F + slot * 0.08F);
    }

    private static void simpleDomain(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 65, 1)); p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 55, 0)); }
            case 2 -> area(p, 4, 3.0F, t -> { slow(t, 45, 1); mark(t, 70); });
            case 3 -> { p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 110, 1)); p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 80, 0)); }
            case 4 -> forward(p, 10, 0.2, 9.5F, t -> { t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 65, 0)); t.knockback(0.65, t.getX() - p.getX(), t.getZ() - p.getZ()); });
        }
        visual(p, ParticleTypes.ENCHANT, 18 + slot * 5, SoundEvents.ENCHANTMENT_TABLE_USE, 0.8F + slot * 0.07F);
    }

    private static void reverseCursedTechnique(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> p.heal(4.0F);
            case 2 -> { p.heal(6.0F); p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, 0)); }
            case 3 -> { p.heal(3.0F); p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 1)); p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 80, 0)); }
            case 4 -> { p.heal(8.0F); p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 140, 1)); area(p, 5, 5.0F, t -> slow(t, 40, 1)); }
        }
        visual(p, ParticleTypes.HAPPY_VILLAGER, 18 + slot * 6, SoundEvents.PLAYER_LEVELUP, 0.9F + slot * 0.08F);
    }

    private static void barrierTechnique(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 90, 0)); p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 70, 0)); }
            case 2 -> area(p, 5, 3.0F, t -> { slow(t, 80, 1); t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 50, 0)); });
            case 3 -> { p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 130, 1)); p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 60, 0)); }
            case 4 -> area(p, 8, 8.0F, t -> { t.knockback(1.0, t.getX() - p.getX(), t.getZ() - p.getZ()); slow(t, 45, 1); });
        }
        visual(p, ParticleTypes.END_ROD, 20 + slot * 5, SoundEvents.SHIELD_BLOCK, 0.78F + slot * 0.08F);
    }

'''
    replace_once(abilities,
        '    private static void single(ServerPlayer p, double radius, float damage, Consumer<LivingEntity> effect) {',
        new_methods + '    private static void single(ServerPlayer p, double radius, float damage, Consumer<LivingEntity> effect) {',
        "insert ten four-slot ability kits")
    doc = root / "docs/STAGE32_TEN_NEW_TECHNIQUES_40_SKILLS_RU.md"
    doc.write_text("""# Stage 32 — десять новых техник и 40 навыков

Добавлены 10 новых вариантов пробуждения. У каждой техники ровно четыре обычных навыка; отдельные ультимейты и трансформации не добавлялись.

| Техника | Четыре направления навыков |
|---|---|
| Благоприятные звери | метка, направленный удар, усиление, круговая атака |
| Манипуляция марионетками | дальний импульс, захват, защитный режим, залп |
| Обратная техника | защита, контратака, мобильность, направленный разрыв |
| Чудеса | поглощение, восстановление, защитное окно, восстановление с контролем |
| Сеанс | усиление, метка цели, защита, направленная атака |
| Новый стиль тени | мечевой выпад, точный удар, защитное окно, завершающий выпад |
| Проклятый труп | броня, ближний импульс, дальний удар, силовой импульс |
| Техника гниения | яд, направленный яд, зональное ослабление, усиленная зона |
| Простая область | защита, короткий контроль, барьерное окно, контрудар |
| Обратная проклятая энергия | лечение, усиленное лечение, лечение с защитой, сильное лечение |

Все эффекты выполняются на сервере, используют общий фильтр враждебных целей, проверку линии видимости и ограничение числа целей. Стоимости и перезарядки используют существующую общую модель слотов. Баланс и фактические эффекты проверяются на Этапе 2.
""", encoding="utf-8")
    status = root / "docs/IMPLEMENTATION_STATUS.md"
    text = status.read_text(encoding="utf-8")
    if "Stage 32" not in text:
        text += "\n\n## Stage 32 — расширение пула техник\n\n- Добавлены 10 техник в общий пул пробуждения.\n- Реализовано 40 новых серверных навыков (4 на технику), без ультимейтов и отдельных трансформаций.\n- Используются существующие CE, cooldown, mastery, faction filtering и line-of-sight контракты.\n- Баланс и игровые проверки оставлены Этапу 2.\n"
        status.write_text(text, encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
