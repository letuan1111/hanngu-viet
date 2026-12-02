import asyncio
import os
import edge_tts
from pydub import AudioSegment

VOICE_FEMALE = "zh-CN-XiaoxiaoNeural"
VOICE_MALE = "zh-CN-YunxiNeural"
RATE = "-10%"
OUTPUT_DIR = "audio/hsk3/de1"

os.makedirs(OUTPUT_DIR, exist_ok=True)

async def text_to_clip(text, voice, filename):
    communicate = edge_tts.Communicate(text, voice, rate=RATE)
    await communicate.save(filename)
    return AudioSegment.from_mp3(filename)

async def main():
    pause_repeat = AudioSegment.silent(duration=1500)
    with open("audio_generator/de1_script.txt", "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    for line in lines:
        parts = line.split("|")
        q_num = int(parts[0])
        single_read = AudioSegment.empty()

        for idx, segment in enumerate(parts[1:]):
            if segment.startswith("男:"):
                voice = VOICE_MALE
                text = segment.replace("男:", "").strip()
            elif segment.startswith("女:"):
                voice = VOICE_FEMALE
                text = segment.replace("女:", "").strip()
            else:
                voice = VOICE_FEMALE
                text = segment.strip()

            temp_mp3 = f"temp_{q_num}_{idx}.mp3"
            clip = await text_to_clip(text, voice, temp_mp3)
            single_read += clip + AudioSegment.silent(duration=400)
            os.remove(temp_mp3)

        final_clip = single_read + pause_repeat + single_read
        final_clip.export(f"{OUTPUT_DIR}/cau_{q_num}.mp3", format="mp3")
        print(f"Created: cau_{q_num}.mp3")

if __name__ == "__main__":
    asyncio.run(main())
