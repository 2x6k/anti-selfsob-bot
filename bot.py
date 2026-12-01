import logging
import os

import discord


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

intents = discord.Intents.none()
intents.guilds = True
intents.guild_reactions = True
client = discord.Client(intents=intents)


@client.event
async def on_raw_reaction_add(payload: discord.RawReactionActionEvent) -> None:
    # Raw events also handle reactions on messages outside the message cache.
    if payload.guild_id is None or str(payload.emoji) != "😭":
        return

    try:
        channel = client.get_channel(payload.channel_id)
        if channel is None:
            channel = await client.fetch_channel(payload.channel_id)

        message = await channel.fetch_message(payload.message_id)
        if message.author.id == payload.user_id:
            await message.remove_reaction(
                payload.emoji, discord.Object(id=payload.user_id)
            )
    except discord.NotFound:
        # The message or reaction may have been deleted in the meantime.
        pass
    except discord.Forbidden:
        logger.warning(
            "Cannot check/remove reaction in channel %s. Check View Channel, "
            "Read Message History, and Manage Messages permissions.",
            payload.channel_id,
        )
    except discord.HTTPException:
        logger.exception("Discord request failed while checking a reaction")


if __name__ == "__main__":
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise SystemExit("Set the DISCORD_TOKEN environment variable first.")
    client.run(token)
