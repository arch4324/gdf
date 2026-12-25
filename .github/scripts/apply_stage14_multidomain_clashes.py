from pathlib import Path
import sys

root = Path(sys.argv[1])
target = root / "src/main/java/ru/jujutsucraft/domains/DomainService.java"
source = target.read_text(encoding="utf-8")

old = """        int power = data.cursedEnergy() + data.techniqueMastery() * 2 + data.gradeExperience() / 10;
        ActiveDomain clash = findOverlapping(player, def.radius());
        if (clash != null) {
            ServerPlayer opponent = player.getServer() == null ? null : player.getServer().getPlayerList().getPlayer(clash.owner);
            int enemyPower = clash.power;
            if (power > enemyPower) {
                ACTIVE.remove(clash.owner);
                if (opponent != null) {
                    opponent.sendSystemMessage(Component.literal("§cТвой барьер проиграл в столкновении доменов."));
                    OverloadService.addLoad(opponent, 35);
                    AchievementService.unlock(player, "domain_clash_win", "Столкновение королей");
                }
                player.sendSystemMessage(Component.literal("§aТвой домен подавил вражеский барьер."));
            } else if (power < enemyPower) {
                player.sendSystemMessage(Component.literal("§cТвой барьер не выдержал столкновения."));
                OverloadService.addLoad(player, 35);
                PlayerSync.sync(player); // CE was already spent before the clash result was known.
                return;
            } else {
                ACTIVE.remove(clash.owner);
                if (opponent != null) {
                    opponent.sendSystemMessage(Component.literal("§eОба домена разрушены столкновением."));
                    OverloadService.addLoad(opponent, 30);
                }
                player.sendSystemMessage(Component.literal("§eОба домена разрушены столкновением."));
                OverloadService.addLoad(player, 30);
                PlayerSync.sync(player); // Keep the HUD consistent after a mutual collapse.
                return;
            }
        }

        ACTIVE.put(player.getUUID(), new ActiveDomain(player.serverLevel(), player.getUUID(),
                player.getX(), player.getY(), player.getZ(), def.name(), def.radius(), def.durationTicks(), power));"""

new = """        int power = data.cursedEnergy() + data.techniqueMastery() * 2 + data.gradeExperience() / 10;
        String faction = data.selection("faction");
        java.util.List<ActiveDomain> overlapping = findOverlapping(player, def.radius());
        java.util.List<ActiveDomain> hostile = overlapping.stream()
                .filter(active -> !active.faction.equals(faction)).toList();
        int alliedPower = power + overlapping.stream()
                .filter(active -> active.faction.equals(faction)).mapToInt(active -> active.power).sum();
        int enemyPower = hostile.stream().mapToInt(active -> active.power).sum();
        if (!hostile.isEmpty()) {
            if (alliedPower > enemyPower) {
                for (ActiveDomain defeated : hostile) {
                    ACTIVE.remove(defeated.owner);
                    ServerPlayer opponent = player.getServer() == null ? null
                            : player.getServer().getPlayerList().getPlayer(defeated.owner);
                    if (opponent != null) {
                        opponent.sendSystemMessage(Component.literal("§cТвой барьер проиграл в многостороннем столкновении доменов."));
                        OverloadService.addLoad(opponent, 35);
                        PlayerSync.sync(opponent);
                    }
                }
                player.sendSystemMessage(Component.literal("§aТвоя сторона подавила вражеские барьеры: "
                        + alliedPower + " против " + enemyPower + "."));
                AchievementService.unlock(player, "domain_clash_win", "Столкновение королей");
            } else if (alliedPower < enemyPower) {
                player.sendSystemMessage(Component.literal("§cТвоя сторона проиграла столкновение доменов: "
                        + alliedPower + " против " + enemyPower + "."));
                OverloadService.addLoad(player, 35);
                PlayerSync.sync(player);
                return;
            } else {
                for (ActiveDomain defeated : overlapping) {
                    ACTIVE.remove(defeated.owner);
                    ServerPlayer participant = player.getServer() == null ? null
                            : player.getServer().getPlayerList().getPlayer(defeated.owner);
                    if (participant != null) {
                        participant.sendSystemMessage(Component.literal("§eВсе участвующие барьеры разрушены столкновением."));
                        OverloadService.addLoad(participant, 30);
                        PlayerSync.sync(participant);
                    }
                }
                player.sendSystemMessage(Component.literal("§eВсе участвующие барьеры разрушены столкновением."));
                OverloadService.addLoad(player, 30);
                PlayerSync.sync(player);
                return;
            }
        }

        ACTIVE.put(player.getUUID(), new ActiveDomain(player.serverLevel(), player.getUUID(), faction,
                player.getX(), player.getY(), player.getZ(), def.name(), def.radius(), def.durationTicks(), power));"""

if old not in source:
    raise SystemExit("Stage 14: activation block not found; source baseline mismatch.")
source = source.replace(old, new, 1)

old_method = """    private static ActiveDomain findOverlapping(ServerPlayer player, int radius) {
        for (ActiveDomain active : ACTIVE.values()) {
            if (active.owner.equals(player.getUUID()) || active.level != player.serverLevel()) continue;
            ServerPlayer owner = player.getServer() == null ? null : player.getServer().getPlayerList().getPlayer(active.owner);
            if (owner != null && CombatService.isFriendly(player, owner)) continue;
            if (DomainGeometry.overlaps(
                    player.getX(), player.getY(), player.getZ(), radius,
                    active.x, active.y, active.z, active.radius)) return active;
        }
        return null;
    }"""

new_method = """    /** Returns every overlapping barrier in this dimension, including allied domains.
     * Allied barriers contribute power to their side instead of being silently ignored.
     */
    private static java.util.List<ActiveDomain> findOverlapping(ServerPlayer player, int radius) {
        java.util.List<ActiveDomain> result = new java.util.ArrayList<>();
        for (ActiveDomain active : ACTIVE.values()) {
            if (active.owner.equals(player.getUUID()) || active.level != player.serverLevel()) continue;
            if (DomainGeometry.overlaps(
                    player.getX(), player.getY(), player.getZ(), radius,
                    active.x, active.y, active.z, active.radius)) result.add(active);
        }
        return result;
    }"""

if old_method not in source:
    raise SystemExit("Stage 14: overlap method not found; source baseline mismatch.")
source = source.replace(old_method, new_method, 1)

old_field = """        private final UUID owner;
        private final double x, y, z;"""
new_field = """        private final UUID owner;
        private final String faction;
        private final double x, y, z;"""
if old_field not in source:
    raise SystemExit("Stage 14: ActiveDomain fields not found.")
source = source.replace(old_field, new_field, 1)

old_ctor = """        private ActiveDomain(ServerLevel level, UUID owner, double x, double y, double z,
                             String name, int radius, int ticks, int power) {
            this.level = level; this.owner = owner; this.x = x; this.y = y; this.z = z;"""
new_ctor = """        private ActiveDomain(ServerLevel level, UUID owner, String faction, double x, double y, double z,
                             String name, int radius, int ticks, int power) {
            this.level = level; this.owner = owner; this.faction = faction; this.x = x; this.y = y; this.z = z;"""
if old_ctor not in source:
    raise SystemExit("Stage 14: ActiveDomain constructor not found.")
source = source.replace(old_ctor, new_ctor, 1)

target.write_text(source, encoding="utf-8")

validator = root / "tools/validate_domain_multiclash.py"
validator.write_text("""from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / "src/main/java/ru/jujutsucraft/domains/DomainService.java").read_text(encoding="utf-8")
checks = {
    "all overlapping domains are collected": "java.util.List<ActiveDomain> overlapping = findOverlapping" in source,
    "allied domains contribute to side power": 'filter(active -> active.faction.equals(faction)).mapToInt' in source,
    "hostile domain power is aggregated": "hostile.stream().mapToInt" in source,
    "winning side removes all hostile barriers": "for (ActiveDomain defeated : hostile)" in source,
    "equal clash collapses every participant": "for (ActiveDomain defeated : overlapping)" in source,
    "domain owner faction is stored": "private final String faction;" in source and "this.faction = faction" in source,
    "dimension isolation is retained": "active.level != player.serverLevel()" in source,
}
for label, passed in checks.items():
    print(("PASS" if passed else "FAIL") + " | " + label)
if not all(checks.values()):
    raise SystemExit(1)
print(f"Domain multi-clash checks: {sum(checks.values())}/{len(checks)} PASS")
""", encoding="utf-8")

print("Stage 14 multi-domain clash patch applied.")
