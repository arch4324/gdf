#!/usr/bin/env python3
"""Stage 31 — story guidance in HUD and ordinary NPC dialogue."""
from pathlib import Path
import sys

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError(f"{label}: expected exactly one anchor")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage31_story_guidance.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"
    hud = java / "client/ClientGameEvents.java"
    replace_once(hud,
        'g.fill(x - 5, y - 5, x + 270, y + 103, 0x990A0B13);',
        'g.fill(x - 5, y - 5, x + 270, y + 120, 0x990A0B13);',
        "HUD story panel height")
    replace_once(hud,
        '        if (ClientSorcererData.techniqueId.equals("ten_shadows")) {',
        '        g.drawString(mc.font, "Сюжет: Гл. " + ClientSorcererData.storyChapter + "/" + ClientSorcererData.storyTotal\n'
        '                + " · " + (ClientSorcererData.storyComplete ? "пролог завершён"\n'
        '                : ClientSorcererData.storyProgress + "/" + ClientSorcererData.storyTarget),\n'
        '                x, y + 106, 0xFFB88CFF, true);\n'
        '        if (ClientSorcererData.techniqueId.equals("ten_shadows")) {',
        "HUD story progress")
    npc = java / "entities/SorcererNpc.java"
    replace_once(npc,
        '                player.sendSystemMessage(Component.literal(reaction));\n'
        '            }\n'
        '            this.nextDialogueTick = this.tickCount + 40;',
        '                player.sendSystemMessage(Component.literal(reaction));\n'
        '                if (player instanceof ServerPlayer storyPlayer) {\n'
        '                    var profile = storyPlayer.getData(ModAttachments.SORCERER_DATA);\n'
        '                    var mission = ru.jujutsucraft.quests.StoryCampaignService.current(profile);\n'
        '                    if (mission != null) {\n'
        '                        storyPlayer.sendSystemMessage(Component.literal("§dТЕКУЩЕЕ ПОРУЧЕНИЕ · " + ru.jujutsucraft.quests.StoryCampaignService.title(profile)));\n'
        '                        storyPlayer.sendSystemMessage(Component.literal("§7" + ru.jujutsucraft.quests.StoryCampaignService.briefing(profile)));\n'
        '                        storyPlayer.sendSystemMessage(Component.literal("§bЦель: " + ru.jujutsucraft.quests.StoryCampaignService.event(profile) + " · " + ru.jujutsucraft.quests.StoryCampaignService.requiredProgress(profile) + "/" + ru.jujutsucraft.quests.StoryCampaignService.target(profile)));\n'
        '                    } else {\n'
        '                        storyPlayer.sendSystemMessage(Component.literal("§aОсновной пролог завершён. Следи за новыми сюжетными обновлениями."));\n'
        '                    }\n'
        '                }\n'
        '            }\n'
        '            this.nextDialogueTick = this.tickCount + 40;',
        "NPC story guidance dialogue")
    doc = root / "docs/STAGE31_STORY_FIELD_GUIDANCE_RU.md"
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text("""# Stage 31 — сюжетные ориентиры в мире

- HUD показывает номер текущей главы пролога и прогресс цели.
- Обычные NPC после диалога сообщают текущую сюжетную главу, поручение и прогресс.
- Торговец и доска контрактов сохраняют собственные специализированные сообщения.
- Проверка масштабирования HUD и внутриигрового поведения оставлена Этапу 2.
""", encoding="utf-8")
    status = root / "docs/IMPLEMENTATION_STATUS.md"
    text = status.read_text(encoding="utf-8")
    if "Stage 31" not in text:
        text += "\n\n## Stage 31 — сюжетные ориентиры в мире\n\n- Текущая глава и числовой прогресс отображаются прямо в HUD.\n- Обычные NPC после диалога показывают текущее сюжетное поручение и его прогресс; торговец и доска контрактов сохраняют специальные диалоги.\n- Проверка масштабирования HUD и внутриигрового поведения оставлена Этапу 2.\n"
        status.write_text(text, encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
