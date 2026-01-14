import subprocess
from pathlib import Path


def is_image(f):
    return f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")


def is_audio(f):
    return f.suffix.lower() in (".mp3", ".wav", ".aac")


def make_video(image, audio, output, duration, width, height):
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", str(image),
        "-stream_loop", "-1",
        "-i", str(audio),
        "-t", str(duration),
        "-filter_complex",
        (
            f"[0:v]scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,"
            f"setsar=1[v];"
            f"[1:a]atrim=0:{duration},asetpts=PTS-STARTPTS[a]"
        ),
        "-map", "[v]",
        "-map", "[a]",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        str(output)
    ]

    subprocess.run(cmd, check=True)


def generate_videos(
    images_folder,
    audio_folder,
    output_folder,
    image_duration,
    width,
    height
):
    images = sorted([f for f in Path(images_folder).iterdir() if is_image(f)])
    audios = sorted([f for f in Path(audio_folder).iterdir() if is_audio(f)])

    if not images:
        raise ValueError("No images found")
    if not audios:
        raise ValueError("No audio files found")

    output_dir = Path(output_folder)
    output_dir.mkdir(exist_ok=True)

    audio_count = len(audios)

    for i, image in enumerate(images):
        audio = audios[i % audio_count]  
        out_file = output_dir / f"video_{i+1:03d}.mp4"

        print(f"🎬 Creating {out_file.name}")
        print(f"   🖼 Image: {image.name}")
        print(f"   🎵 Audio: {audio.name}")

        make_video(
            image=image,
            audio=audio,
            output=out_file,
            duration=image_duration,
            width=width,
            height=height
        )

    print("✅ All videos created successfully")



if __name__ == "__main__":
    images_folder = input("Images folder path: ")
    audio_folder = input("Audio folder path: ")
    output_folder = input("Output folder path: ")

    image_duration = float(input("Each image duration (seconds): "))
    width = int(input("Video width (e.g. 1920): "))
    height = int(input("Video height (e.g. 1080): "))

    generate_videos(
        images_folder=images_folder,
        audio_folder=audio_folder,
        output_folder=output_folder,
        image_duration=image_duration,
        width=width,
        height=height
    )
