#!/usr/bin/env python3
"""Apply narrowly scoped NeoForge/GeckoLib compile repairs to the recovered source tree."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
if not (root / "build.gradle").is_file():
    raise SystemExit(f"Not a JUJUTSU CRAFT project root: {root}")

def replace(rel, old, new, count=1):
    path = root / rel
    text = path.read_text(encoding="utf-8")
    found = text.count(old)
    if found < count:
        raise SystemExit(f"Expected {count} occurrence(s) in {rel}, found {found}: {old[:90]!r}")
    path.write_text(text.replace(old, new, count), encoding="utf-8")

for rel in (
    "src/main/java/ru/jujutsucraft/client/ClientModEvents.java",
    "src/main/java/ru/jujutsucraft/client/ClientGameEvents.java",
    "src/main/java/ru/jujutsucraft/client/render/EntityRenderRegistration.java",
):
    replace(rel, "import net.neoforged.fml.common.Mod;", 
            "import net.neoforged.fml.common.Mod;\nimport net.neoforged.fml.common.EventBusSubscriber;")
    replace(rel, "@Mod.EventBusSubscriber(", "@EventBusSubscriber(")
    replace(rel, "Mod.EventBusSubscriber.Bus.", "EventBusSubscriber.Bus.")

replace("src/main/java/ru/jujutsucraft/client/ClientGameEvents.java",
        "net.neoforged.neoforge.event.tick.ClientTickEvent",
        "net.neoforged.neoforge.client.event.ClientTickEvent")

replace("src/main/java/ru/jujutsucraft/entities/ShikigamiEntity.java",
        "new NearestAttackableTargetGoal<>(this, Monster.class, 10, true, false, this::validTarget)",
        "new NearestAttackableTargetGoal<Monster>(this, Monster.class, 10, true, false, target -> validTarget(target))")
replace("src/main/java/ru/jujutsucraft/entities/ShikigamiEntity.java",
        "new NearestAttackableTargetGoal<>(this, SorcererNpc.class, 10, true, false, this::isHostileNpc)",
        "new NearestAttackableTargetGoal<SorcererNpc>(this, SorcererNpc.class, 10, true, false, target -> isHostileNpc(target))")
replace("src/main/java/ru/jujutsucraft/entities/ShikigamiEntity.java",
        'if (variantId().equals("mahoraga") && ageTicks % 100 == 0) {\n                server.sendParticles',
        'if (variantId().equals("mahoraga") && ageTicks % 100 == 0 && level() instanceof ServerLevel server) {\n                server.sendParticles')

replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
        "import net.minecraft.world.entity.ai.goal.HurtByTargetGoal;",
        "import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;")
replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
        "new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false,",
        "new NearestAttackableTargetGoal<Player>(this, Player.class, 10, true, false,")
replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
        "new NearestAttackableTargetGoal<>(this, SorcererNpc.class, 10, true, false,",
        "new NearestAttackableTargetGoal<SorcererNpc>(this, SorcererNpc.class, 10, true, false,")
replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
        "victim.setSecondsOnFire(3)", "victim.setRemainingFireTicks(60)")
replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
        "living.setSecondsOnFire(3)", "living.setRemainingFireTicks(60)")

first = '''    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean accepted = super.hurt(source, amount);
        if (accepted && !this.level().isClientSide && this.isAlive()) {
            this.triggerAnim("locomotion", "hurt");
        }
        return accepted;
    }'''
merged = '''    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean accepted = super.hurt(source, amount);
        if (accepted && !this.level().isClientSide) {
            if (this.isAlive()) this.triggerAnim("locomotion", "hurt");
            if (source.getEntity() instanceof Player attacker) rememberInteraction(attacker, -3);
        }
        return accepted;
    }'''
replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java", first, merged)
duplicate = '''    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean damaged = super.hurt(source, amount);
        if (damaged && !this.level().isClientSide) {
            this.triggerAnim("locomotion", "hurt");
            if (source.getEntity() instanceof Player attacker) rememberInteraction(attacker, -3);
        }
        return damaged;
    }

'''
replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java", duplicate, "")

replace("src/main/java/ru/jujutsucraft/items/CursedToolItem.java",
        "import software.bernie.geckolib.renderer.GeoRenderProvider;",
        "import software.bernie.geckolib.animatable.client.GeoRenderProvider;")

# Keep static tests aligned with the explicit generic types and current mapped fire API.
replace("tools/validate_npc_combat.py",
        '"new NearestAttackableTargetGoal<>(this, Player.class" in source',
        '"new NearestAttackableTargetGoal<Player>(this, Player.class" in source')
replace("tools/validate_npc_traits.py",
        '"NearestAttackableTargetGoal<>(this, SorcererNpc.class" in source',
        '"NearestAttackableTargetGoal<SorcererNpc>(this, SorcererNpc.class" in source')
replace("tools/validate_npc_traits.py",
        '"living.setSecondsOnFire(3)" in source',
        '"living.setRemainingFireTicks(60)" in source')


# Second compile pass: align predicates and screen/GeckoLib hooks with 1.21.1 APIs.
replace("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
        "renderBackground(g);", "renderBackground(g, mouseX, mouseY, partialTick);")
replace("src/main/java/ru/jujutsucraft/entities/ShikigamiEntity.java",
        "new NearestAttackableTargetGoal<Monster>(this, Monster.class, 10, true, false, target -> validTarget(target))",
        "new NearestAttackableTargetGoal<Monster>(this, Monster.class, 10, true, false, target -> target instanceof Monster monster && validTarget(monster))")
replace("src/main/java/ru/jujutsucraft/entities/ShikigamiEntity.java",
        "new NearestAttackableTargetGoal<SorcererNpc>(this, SorcererNpc.class, 10, true, false, target -> isHostileNpc(target))",
        "new NearestAttackableTargetGoal<SorcererNpc>(this, SorcererNpc.class, 10, true, false, target -> target instanceof SorcererNpc npc && isHostileNpc(npc))")
replace("src/main/java/ru/jujutsucraft/items/CursedToolItem.java",
        "void createRenderer(Consumer<GeoRenderProvider> consumer)",
        "void createGeoRenderer(Consumer<GeoRenderProvider> consumer)")

replace("src/main/java/ru/jujutsucraft/entities/ShikigamiEntity.java",
        "import net.minecraft.server.level.ServerLevel;",
        "import net.minecraft.server.level.ServerLevel;\nimport net.minecraft.world.entity.AgeableMob;")

# The NPC target predicate is typed as LivingEntity by Minecraft's target goal API.
replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
        "new NearestAttackableTargetGoal<SorcererNpc>(this, SorcererNpc.class, 10, true, false,",
        "new NearestAttackableTargetGoal<SorcererNpc>(this, SorcererNpc.class, 10, true, false,")
replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
        "candidate -> candidate != this && !candidate.isCivilian() && !candidate.variantId().equals(\"tool_vendor\")",
        "candidate -> candidate instanceof SorcererNpc npc && npc != this && !npc.isCivilian() && !npc.variantId().equals(\"tool_vendor\")")
replace("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
        '!candidate.variantId().equals("contract_board") && !candidate.factionId().equals(factionId())',
        '!npc.variantId().equals("contract_board") && !npc.factionId().equals(factionId())')

# TamableAnimal requires this factory even when shikigami are not breedable.
shikigami = root / "src/main/java/ru/jujutsucraft/entities/ShikigamiEntity.java"
sh_text = shikigami.read_text(encoding="utf-8")
if "getBreedOffspring(ServerLevel" not in sh_text:
    class_end = sh_text.rfind("}")
    if class_end < 0:
        raise SystemExit("ShikigamiEntity has no closing class brace")
    sh_text = sh_text[:class_end] + """
    @Override
    public AgeableMob getBreedOffspring(ServerLevel level, AgeableMob partner) {
        return null;
    }
""" + sh_text[class_end:]
    shikigami.write_text(sh_text, encoding="utf-8")


# Keep regression checks aligned with the API-correct source shape.
replace("tools/validate_expansion_11.py",
        "'createRenderer' not in item",
        "'createGeoRenderer' not in item")
replace("tools/validate_npc_traits.py",
        '"NearestAttackableTargetGoal<SorcererNpc>(this, SorcererNpc.class" in source and "!candidate.factionId().equals(factionId())" in source',
        '"NearestAttackableTargetGoal<SorcererNpc>(this, SorcererNpc.class" in source and "!npc.factionId().equals(factionId())" in source')
replace("tools/validate_social_npc_expansion.py",
        "'!candidate.isCivilian()' in npc",
        "'candidate instanceof SorcererNpc npc' in npc and '!npc.isCivilian()' in npc")

print("Stage 11 compile-repair patch applied.")
