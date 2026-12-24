#!/usr/bin/env python3
"""Static integration checks for shared campaign runtime and character traits."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
read=lambda p:(root/p).read_text(encoding="utf-8")
checks={
"SavedData persistence":"extends SavedData" in read("src/main/java/ru/jujutsucraft/campaign/WorldCampaignData.java"),
"Overworld state":"getLevel(Level.OVERWORLD).getDataStorage().computeIfAbsent" in read("src/main/java/ru/jujutsucraft/campaign/WorldCampaignService.java"),
"world broadcast":"PacketDistributor.sendToAllPlayers" in read("src/main/java/ru/jujutsucraft/campaign/WorldCampaignService.java"),
"revision persistence":"revision++" in read("src/main/java/ru/jujutsucraft/campaign/WorldCampaignData.java") and "setDirty()" in read("src/main/java/ru/jujutsucraft/campaign/WorldCampaignData.java"),
"Six Eyes and rough CE":"six_eyes" in read("src/main/java/ru/jujutsucraft/progression/InnateTraitService.java") and "rough_cursed_energy" in read("src/main/java/ru/jujutsucraft/progression/InnateTraitService.java"),
"Infinity spends CE":"withCursedEnergy(d.cursedEnergy()-cost)" in read("src/main/java/ru/jujutsucraft/combat/InfinityService.java"),
"transform gates":"minGrade()" in read("src/main/java/ru/jujutsucraft/progression/CharacterTransformationService.java") and "minWorldEvent()" in read("src/main/java/ru/jujutsucraft/progression/CharacterTransformationService.java"),
}
for label,ok in checks.items(): print(("PASS " if ok else "FAIL ")+label)
print(f"Runtime checks: {sum(checks.values())}/{len(checks)}")
raise SystemExit(0 if all(checks.values()) else 1)
