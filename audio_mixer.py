"""Mixes a music track into a silently-rendered timelapse video.

Kept as its own module so the (fairly slow) moviepy import only happens when
--music is actually used.
"""
import os
from moviepy import VideoFileClip, AudioFileClip
from moviepy.audio.fx import AudioLoop, AudioFadeOut


def get_audio_duration(music_path):
    with AudioFileClip(music_path) as audio:
        return audio.duration


def mix_audio_into_video(silent_video_path, music_path, output_path, mode, fade_seconds, fps):
    if not os.path.exists(music_path):
        raise FileNotFoundError(f"Music file not found: {music_path}")

    video = VideoFileClip(silent_video_path)
    audio = AudioFileClip(music_path)
    video_duration = video.duration

    if mode == "loop":
        looped = audio.with_effects([AudioLoop(duration=video_duration)])
        final_audio = looped.with_effects([AudioFadeOut(min(fade_seconds, video_duration))])
    elif mode == "trim":
        if audio.duration > video_duration:
            trimmed = audio.subclipped(0, video_duration)
            final_audio = trimmed.with_effects([AudioFadeOut(min(fade_seconds, video_duration))])
        else:
            final_audio = audio
    elif mode == "match-length":
        # fps was already chosen so video_duration ~= audio.duration; just
        # guard against float drift by clipping audio to the video length.
        final_audio = audio.subclipped(0, min(audio.duration, video_duration))
    else:
        raise ValueError(f"Unknown music mode: {mode}")

    final = video.with_audio(final_audio)
    final.write_videofile(output_path, fps=fps, codec="libx264", audio_codec="aac")

    final.close()
    video.close()
    audio.close()
