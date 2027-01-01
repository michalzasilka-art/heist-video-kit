# encode.py: pictures + sound -> H.264 / AAC mp4, with the encoder inside Blender.   blender -b --factory-startup -P encode.py -- <pictures> <sound.wav> <film.mp4> [mbit=18] [fps=30]
import bpy, os, sys, glob
a = sys.argv[sys.argv.index("--") + 1:]; D, W, O = [os.path.abspath(x) for x in a[:3]]; k = dict(x.split("=") for x in a[3:]); q, fps = float(k.get("mbit", 18)), int(k.get("fps", 30)); P = sorted(glob.glob(D + "/*.jpg"))
if not P: raise SystemExit("Error: no pictures in " + D)
s = bpy.context.scene; im = bpy.data.images.load(P[0]); w, h = im.size; w -= w % 2; h -= h % 2
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.render.fps = w, h, 100, fps; s.frame_start, s.frame_end = 1, len(P); s.view_settings.view_transform = "Standard"; s.sequencer_colorspace_settings.name = "sRGB"; L = s.sequence_editor_create().strips
i = L.new_image("p", P[0], 1, 1); [i.elements.append(os.path.basename(p)) for p in P[1:]]; i.frame_final_duration = len(P)
if os.path.exists(W): L.new_sound("a", W, 2, 1)
else: print("Warning: no sound", W)
r = s.render; r.use_sequencer = True; I = r.image_settings
if hasattr(I, "media_type"): I.media_type = "VIDEO"
I.file_format = "FFMPEG"; f = r.ffmpeg; f.format = "MPEG4"; f.codec = "H264"; f.constant_rate_factor = "NONE"; f.video_bitrate = int(q * 1000); f.maxrate = int(q * 1500); f.minrate = 0; f.buffersize = int(q * 2000); f.gopsize = fps; f.ffmpeg_preset = "GOOD"; f.audio_codec = "AAC"; f.audio_bitrate = 256; f.audio_mixrate = 48000; f.audio_channels = "STEREO"; r.filepath = O; bpy.ops.render.render(animation=True); print("FILM", O, w, h, round(len(P) / fps, 2), "s", os.path.getsize(O) // 1024, "KB")
