package ru.jujutsucraft.network;

import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Server-authored world campaign state and cinematic event. */
public record WorldCampaignPayload(String chapter, String eventId, String title, String subtitle,
        String recap, int durationTicks, int revision, boolean cinematic) implements CustomPacketPayload {
    public static final Type<WorldCampaignPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath("jujutsucraft", "world_campaign"));
    public static final StreamCodec<io.netty.buffer.ByteBuf, WorldCampaignPayload> STREAM_CODEC = StreamCodec.composite(
            ByteBufCodecs.stringUtf8(96), WorldCampaignPayload::chapter,
            ByteBufCodecs.stringUtf8(96), WorldCampaignPayload::eventId,
            ByteBufCodecs.stringUtf8(160), WorldCampaignPayload::title,
            ByteBufCodecs.stringUtf8(256), WorldCampaignPayload::subtitle,
            ByteBufCodecs.stringUtf8(320), WorldCampaignPayload::recap,
            ByteBufCodecs.VAR_INT, WorldCampaignPayload::durationTicks,
            ByteBufCodecs.VAR_INT, WorldCampaignPayload::revision,
            ByteBufCodecs.BOOL, WorldCampaignPayload::cinematic,
            WorldCampaignPayload::new);
    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
}