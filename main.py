from discord import Intents, FFmpegPCMAudio
from discord.ext import commands
import os
from pytubefix import YouTube, exceptions

intents = Intents.default()
intents.message_content = True

client = commands.Bot(command_prefix=commands.when_mentioned_or("."), intents=intents)

queue, voice_clients = {}, {}

@client.event
async def on_ready():
    print("Ready")

@client.command()
async def play(ctx, url: str):
    guildid = ctx.guild.id

    try:
        yt = YouTube(url)
    except exceptions.RegexMatchError:
        await ctx.reply("spierdalaj")

    video = {'title':yt.title, 'author':yt.author}
    
    serv_queue = queue.setdefault(guildid, [])
    serv_queue.append(video)

    yt.streams.get_audio_only().download(output_path=os.path.dirname(__file__) + f"/queue/{guildid}/",
                                         filename=f"1.mp3")
                                        #  filename=f"{len(serv_queue)}.mp3")
    
    if len(serv_queue) == 1:
        await ctx.reply(f"Playing {yt.title} by {yt.author}")
    elif len(serv_queue) > 1:
        await ctx.reply(f"Added {yt.title} by {yt.author} to queue")

    channel = ctx.author.voice.channel

    if channel and (not ctx.me.voice or ctx.me.voice.channel != channel):
        vc_client = await channel.connect()
        voice_clients[guildid] = vc_client
        audiosrc
        vc_client.play(audiosrc(guildid))
                    #    , after=lambda err: play_next(err, guildid))

def play_next(err, guildid):
    vc_client = voice_clients[guildid]
    vc_client.play(audiosrc(guildid))
                #    , after=lambda err: play_next(err, guildid))
        
audiosrc = lambda guildid: FFmpegPCMAudio(source= os.path.dirname(__file__) + f"/queue/{guildid}/1.mp3", 
                                          executable=os.environ["FFMPEG_PATH"])

if __name__ == "__main__":
    API_KEY = os.environ["DISCORD_API_KEY_TUBE"]
    client.run(API_KEY)