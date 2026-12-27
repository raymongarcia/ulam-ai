"""Cut the reel: beauty + steam layers, captions and sound to an upright H.264 MP4.
args: frames_root sound.wav out.mp4 [width=720] [crf=MEDIUM] [preview_frame out.png]..."""
import os, struct, sys, bpy
a = sys.argv[sys.argv.index("--") + 1:]
opt = dict(x.split("=") for x in a if x.startswith(("width=", "crf="))); a = [x for x in a if not x.startswith(("width=", "crf="))]
root, snd, out = a[:3]
FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene; s.render.fps = 24; s.frame_start, s.frame_end = 1, 240
width = int(opt.get("width", 1080)); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = width, width * 16 // 9, 100
s.view_settings.view_transform = "Standard"; s.sequencer_colorspace_settings.name = "sRGB"
ed = s.sequence_editor_create(); st = ed.strips


def faststart(path):
    """Move the index (moov) in front of the media so players can start before the download ends."""
    b = open(path, "rb").read(); i, atoms = 0, []
    while i < len(b):
        n, t = struct.unpack(">I4s", b[i:i + 8]); n = n or len(b) - i
        assert n >= 8, "64-bit atom sizes are not handled"
        atoms.append((t, b[i:i + n])); i += n
    names = [t for t, _ in atoms]
    if names.index(b"moov") < names.index(b"mdat"): return
    moov = bytearray(next(d for t, d in atoms if t == b"moov")); k = 0
    while (k := moov.find(b"stco", k)) >= 0:  # chunk offsets shift by the size of the index now in front of them
        count = struct.unpack(">I", moov[k + 8:k + 12])[0]
        for q in range(k + 12, k + 12 + 4 * count, 4): moov[q:q + 4] = struct.pack(">I", struct.unpack(">I", moov[q:q + 4])[0] + len(moov))
        k += 4
    rest = [d for t, d in atoms if t not in (b"moov", b"ftyp")]
    open(path, "wb").write(b"".join([next(d for t, d in atoms if t == b"ftyp"), bytes(moov), *rest]))


def images(folder, start, ch):
    fs = sorted(f for f in os.listdir(folder) if f.endswith(".png")); assert len(fs) == 60, (folder, len(fs))
    i = st.new_image(os.path.basename(folder), os.path.join(folder, fs[0]), ch, start, fit_method="FILL")  # FIT leaves a dark sliver at the sides
    for f in fs[1:]: i.elements.append(f)
    i.frame_final_duration = 60; i.transform.filter = "CUBIC_MITCHELL"
    return i


def text(body, start, dur, size, y, font, ch, color=(1, 0.965, 0.89, 1), rise=0.012):
    x = st.new_effect(name=body[:12], type="TEXT", channel=ch, frame_start=start, length=dur)
    x.text = body; x.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True); x.font_size = size * width / 1080; x.color = color
    x.anchor_x = "CENTER"; x.anchor_y = "CENTER"; x.alignment_x = "CENTER"; x.use_shadow = True; x.shadow_color = (0.05, 0.02, 0.01, 0.75); x.shadow_blur = 0.6; x.shadow_offset = 0.02
    x.blend_type = "ALPHA_OVER"
    for f, al, dy in ((0, 0.0, -rise), (5, 1.0, 0.0)):
        x.location = (0.5, y + dy); x.blend_alpha = al
        x.keyframe_insert("location", frame=start + f); x.keyframe_insert("blend_alpha", frame=start + f)
    return x


for k, shot in enumerate(("bbq", "lumpia", "adobo", "sinigang")):
    images(os.path.join(root, shot, "beauty"), 1 + 60 * k, 1)
    p = os.path.join(root, shot, "steam_soft")
    if os.path.isdir(p): images(p, 1 + 60 * k, 2).blend_type = "ALPHA_OVER"
B = "Bevan-Regular.ttf"
text("Anong ulam?", 1, 32, 102, 0.785, B, 4)
text("Barbecue?", 34, 27, 122, 0.785, B, 4)
text("Lumpia?", 61, 60, 122, 0.785, B, 4)
text("Adobo?", 121, 60, 122, 0.785, B, 4)
text("Sinigang?", 181, 29, 122, 0.785, B, 4)
text("Anong Ulam?", 211, 30, 102, 0.785, B, 4)
st.new_sound("sound", snd, 6, 1)
i = s.render.image_settings
if len(a) > 3:
    i.file_format = "PNG"
    for f, p in zip(a[3::2], a[4::2]): s.frame_set(int(f)); s.render.filepath = p; bpy.ops.render.render(write_still=True)
else:
    i.media_type = "VIDEO"; i.file_format = "FFMPEG"; f = s.render.ffmpeg
    f.format = "MPEG4"; f.codec = "H264"; f.constant_rate_factor = opt.get("crf", "HIGH"); f.ffmpeg_preset = "GOOD"; f.gopsize = 24; f.audio_codec = "AAC"; f.audio_bitrate = 192 if "width" not in opt else 128; f.audio_mixrate = 48000
    s.render.filepath = out; s.render.use_file_extension = False
    bpy.ops.render.render(animation=True)
    faststart(out); print("MP4", os.path.getsize(out) // 1024, "KB", flush=True)
