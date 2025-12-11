from discord import Intents, FFmpegOpusAudio
from discord.ext import commands
import os
import requests
import urllib.request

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
    channel = ctx.author.voice.channel

    response = requests.get("https://youtube-mp310.p.rapidapi.com/download/mp3", headers={	
        "x-rapidapi-key": os.environ["RAPID_API_KEY"],
        "x-rapidapi-host": "youtube-mp310.p.rapidapi.com"
        },params={"url":url})
    
    error = response.json().get("error")
    print(queue)
    if error:
        await ctx.reply(f"{error}")
        return
    else:
        if queue.get(guildid) != None:
            await ctx.reply(f"Adding {url} to queue")
        else:
            await ctx.reply(f"Playing {url}")
        downloadurl = response.json()["downloadUrl"]
        queue.setdefault(guildid, []).insert(0,downloadurl)

    if channel and (not ctx.me.voice or ctx.me.voice.channel != channel):
        vc_client = await channel.connect()
        voice_clients[guildid] = vc_client
        play_next(guildid)
    elif ctx.me.voice and not voice_clients[guildid].is_playing():
        play_next(guildid)

@client.command()
async def skip(ctx):
    guildid = ctx.guild.id
    vc_client = voice_clients.get(guildid)
    if vc_client and ctx.me.voice.channel == ctx.author.voice.channel:
        vc_client.stop()

def play_next(guildid):
    # os.scandir(os.path.dirname(__file__) + f"/queue/{guildid}")
    if queue.get(guildid):
        downloadurl = queue[guildid].pop()
    elif queue.get(guildid) == [] :
        queue.pop(guildid)
        return

    urllib.request.urlretrieve(downloadurl, os.path.dirname(__file__) + f"/queue/{guildid}/1.mp3")

    vc_client = voice_clients[guildid]
    vc_client.play(audiosrc(guildid), after=lambda err: play_next(guildid))
        
audiosrc = lambda guildid: FFmpegOpusAudio(source= os.path.dirname(__file__) + f"/queue/{guildid}/1.mp3", 
                                          executable=os.environ["FFMPEG_PATH"])

if __name__ == "__main__":
    API_KEY = os.environ["DISCORD_API_KEY_TUBE"]
    client.run(API_KEY)