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

print("Stage 11 compile-repair patch applied.")
