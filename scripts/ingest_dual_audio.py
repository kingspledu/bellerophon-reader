import hashlib
import json
import math
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

import av
import imageio_ffmpeg
import numpy as np
from faster_whisper import WhisperModel

DOWNLOADS = Path(r"C:\Users\고보민\Downloads")
ROOT = Path(r"C:\Users\고보민\.gemini\antigravity\scratch\bellerophon-reader")
AUDIO_ROOT = ROOT / "audio"
AUDIO_ROOT.mkdir(parents=True, exist_ok=True)
STATE_PATH = AUDIO_ROOT / ".ingest_state.json"
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*")
ZIP_RE = re.compile(r"^(BEL_POSH|BEL_STORY)_C(\d{2})_V(\d{2})_MP3\.zip$", re.IGNORECASE)

EDITIONS_META = {
    "BEL_POSH": {
        "key": "posh",
        "label": "영국 포쉬 (Charon)",
        "short": "🇬🇧 포쉬",
        "voice": "Charon",
        "lang": "en-GB",
    },
    "BEL_STORY": {
        "key": "storyteller",
        "label": "미국 스토리텔러 (Sadachbia)",
        "short": "🎙 스토리텔러",
        "voice": "Sadachbia",
        "lang": "en-US",
    },
}

_WHISPER = None
def get_whisper():
    global _WHISPER
    if _WHISPER is None:
        _WHISPER = WhisperModel("base", device="cpu", compute_type="int8")
    return _WHISPER

def norm_word(w: str) -> str:
    return w.lower().replace("’", "'")

def decode_mono_float(mp3_path: Path, sample_rate: int = 24000):
    """Decode MP3 to mono float32 numpy array at target sample_rate via PyAV."""
    container = av.open(str(mp3_path))
    resampler = av.audio.resampler.AudioResampler(format="fltp", layout="mono", rate=sample_rate)
    chunks = []
    for frame in container.decode(audio=0):
        for rf in resampler.resample(frame):
            arr = rf.to_ndarray()
            chunks.append(arr[0] if arr.ndim > 1 else arr)
    container.close()
    if not chunks:
        return np.zeros(0, dtype=np.float32)
    return np.concatenate(chunks).astype(np.float32)

def measure_speech_rms_and_bounds(samples: np.ndarray, sr: int = 24000):
    """Measure active speech RMS (dBFS) and conservative speech start/end samples (10ms frames, 60ms pre / 100ms post)."""
    n = len(samples)
    if n == 0:
        return -100.0, 0, 0, 0.0
    dur = n / sr
    frame_len = int(sr * 0.010) # 10ms
    n_frames = max(1, n // frame_len)
    active_frames = []
    active_samples = []
    for i in range(n_frames):
        seg = samples[i * frame_len : (i + 1) * frame_len]
        rms = float(np.sqrt(np.mean(seg * seg) + 1e-12))
        peak = float(np.max(np.abs(seg)))
        rms_db = 20.0 * math.log10(max(rms, 1e-9))
        # Conservative threshold protecting soft consonants
        if rms_db > -44.0 or peak > 0.025:
            active_frames.append(i)
            active_samples.append(seg)
    if not active_frames:
        overall_rms = float(np.sqrt(np.mean(samples * samples) + 1e-12))
        return 20.0 * math.log10(max(overall_rms, 1e-9)), 0, n, dur
    cat = np.concatenate(active_samples)
    speech_rms_db = 20.0 * math.log10(max(float(np.sqrt(np.mean(cat * cat) + 1e-12)), 1e-9))
    start_s = max(0, active_frames[0] * frame_len - int(sr * 0.060))
    end_s = min(n, (active_frames[-1] + 1) * frame_len + int(sr * 0.100))
    return speech_rms_db, start_s, end_s, dur

def apply_gain_to_mp3(src_mp3: Path, dst_mp3: Path, gain_db: float):
    """Apply constant gain (dB) and encode 192kbps mono MP3 via imageio_ffmpeg."""
    cmd = [
        FFMPEG_EXE, "-y", "-v", "error",
        "-i", str(src_mp3),
        "-af", f"volume={gain_db:.3f}dB",
        "-ac", "1", "-b:a", "192k",
        str(dst_mp3),
    ]
    subprocess.run(cmd, check=True)

def align_clip_words(mp3_path: Path, expected_text: str, scene_id: str, sentence_id: str):
    """Run faster-whisper base int8 word timestamps and strictly match to expected_text tokens (unmatched -> null)."""
    expected_tokens = WORD_RE.findall(expected_text)
    if not expected_tokens:
        return [], 0.0
    model = get_whisper()
    segs_iter, _ = model.transcribe(
        str(mp3_path),
        language="en",
        word_timestamps=True,
        initial_prompt=expected_text,
        vad_filter=False,
    )
    asr_words = []
    for seg in segs_iter:
        if seg.words:
            for w in seg.words:
                cleaned = WORD_RE.findall(w.word or "")
                for cw in cleaned:
                    asr_words.append((norm_word(cw), float(w.start), float(w.end), float(getattr(w, "probability", 1.0))))

    # Greedy monotonic alignment preserving exact order (no invented uniform interpolation!)
    mapped = []
    cursor = 0
    matched_cnt = 0
    for w_idx, tok in enumerate(expected_tokens):
        nt = norm_word(tok)
        found_j = -1
        for j in range(cursor, min(len(asr_words), cursor + 5)):
            aw = asr_words[j][0]
            if aw == nt or (len(nt) >= 4 and (aw.startswith(nt[:4]) or nt.startswith(aw[:4]))):
                found_j = j
                break
        if found_j >= 0:
            _, st, en, prob = asr_words[found_j]
            if en > st and prob >= 0.05:
                mapped.append({
                    "scene": scene_id,
                    "sentence": sentence_id,
                    "word": w_idx,
                    "text": tok,
                    "start": round(st, 3),
                    "end": round(en, 3),
                })
                matched_cnt += 1
                cursor = found_j + 1
                continue
        # Grounded-only rule: unmatched stays null (falls back to sentence highlight)
        mapped.append({
            "scene": scene_id,
            "sentence": sentence_id,
            "word": w_idx,
            "text": tok,
            "start": None,
            "end": None,
        })
    cov = matched_cnt / max(1, len(expected_tokens))
    return mapped, cov

def process_zip(zip_path: Path, prefix: str, ch_num: int):
    ed = EDITIONS_META[prefix]
    ed_key = ed["key"]
    ed_dir = AUDIO_ROOT / ed_key
    ch_dir = ed_dir / f"ch{ch_num:02d}"
    clips_dir = ch_dir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"ZIP CRC failed on {bad}")
        idx_names = [n for n in zf.namelist() if n.endswith("_MP3_INDEX.json")]
        if not idx_names:
            raise RuntimeError("Missing _MP3_INDEX.json in ZIP")
        idx_data = json.loads(zf.read(idx_names[0]).decode("utf-8"))
        if not idx_data.get("complete") or idx_data.get("missing"):
            raise RuntimeError(f"Incomplete ZIP: missing={idx_data.get('missing')}")
        segments = sorted(idx_data["segments"], key=lambda s: s["order"])

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            # Extract MP3s safely & measure RMS + bounds
            measured = []
            for seg in segments:
                bn = Path(seg["filename"]).name
                raw_mp3 = tmp_dir / bn
                raw_mp3.write_bytes(zf.read(seg["filename"]))
                samples = decode_mono_float(raw_mp3, 24000)
                rms_db, start_s, end_s, dur = measure_speech_rms_and_bounds(samples, 24000)
                if rms_db < -80.0:
                    raise RuntimeError(f"Near-silent clip detected: {bn} ({rms_db:.1f} dBFS)")
                measured.append({
                    "seg": seg,
                    "raw_mp3": raw_mp3,
                    "rms_db": rms_db,
                    "start_s": start_s,
                    "end_s": end_s,
                    "dur": dur,
                })

            # Speaker median baseline & constant gain (preserve existing edition baseline!)
            base_path = ed_dir / "speaker_baseline.json"
            if base_path.exists():
                bdata = json.loads(base_path.read_text(encoding="utf-8"))
                gain_db = float(bdata["gain_db"])
                target_db = float(bdata["target_db"])
            else:
                eligible = [m["rms_db"] for m in measured if m["dur"] >= 0.8] or [m["rms_db"] for m in measured]
                median_db = float(np.median(eligible))
                target_db = min(-20.0, median_db - 0.1)
                gain_db = min(0.0, target_db - median_db)
                base_path.write_text(json.dumps({
                    "edition": ed_key,
                    "voice": ed["voice"],
                    "baseline_rms_db": round(median_db, 3),
                    "target_db": round(target_db, 3),
                    "gain_db": round(gain_db, 3),
                }, indent=2), encoding="utf-8")

            # Clean old clips for this chapter before writing new content-hashed clips
            for old_f in clips_dir.glob("*.mp3"):
                old_f.unlink()

            # Compute paragraph-boundary trims + level MP3 + Whisper align
            timing_segments = []
            offset = 0.0
            total_words = 0
            matched_words = 0

            for i, m in enumerate(measured):
                seg = m["seg"]
                prev_pid = measured[i - 1]["seg"].get("paragraph_id") if i > 0 else None
                next_pid = measured[i + 1]["seg"].get("paragraph_id") if i + 1 < len(measured) else None
                cur_pid = seg.get("paragraph_id")

                trim_start = (m["start_s"] / 24000.0) if (prev_pid and prev_pid == cur_pid) else 0.0
                trim_end = (m["end_s"] / 24000.0) if (next_pid and next_pid == cur_pid) else m["dur"]
                if trim_end <= trim_start + 0.05:
                    trim_start, trim_end = 0.0, m["dur"]

                # Level clip to temp, hash content, move to content-hashed filename
                leveled_tmp = tmp_dir / f"lvl_{i:04d}.mp3"
                apply_gain_to_mp3(m["raw_mp3"], leveled_tmp, gain_db)
                mp3_bytes = leveled_tmp.read_bytes()
                sha12 = hashlib.sha256(mp3_bytes).hexdigest()[:12]
                stem = Path(seg["filename"]).stem
                pub_name = f"{stem}_{sha12}.mp3"
                pub_path = clips_dir / pub_name
                pub_path.write_bytes(mp3_bytes)

                # Extract reader scene id (e.g. C01_S001 or filename ..._C01_S001_... -> s001)
                sc_raw = seg.get("scene_id", "") or seg.get("filename", "")
                sc_m = re.search(r"(?:^|_)(s\d{3})(?:_|$)", sc_raw, re.IGNORECASE)
                reader_scene = sc_m.group(1).lower() if sc_m else ""

                # Whisper forced alignment on leveled clip
                words, cov = align_clip_words(pub_path, seg["text"], reader_scene, seg.get("sentence_id", ""))
                total_words += len(words)
                matched_words += sum(1 for w in words if w["start"] is not None)

                seg_dur = max(0.05, trim_end - trim_start)
                timing_segments.append({
                    "src": f"audio/{ed_key}/ch{ch_num:02d}/clips/{pub_name}",
                    "order": seg["order"],
                    "speaker": seg.get("speaker", ed["label"]),
                    "voice": seg.get("voice", ed["voice"]),
                    "scene_id": reader_scene,
                    "paragraph_id": cur_pid,
                    "sentence_id": seg.get("sentence_id", ""),
                    "text": seg["text"],
                    "original_duration": round(m["dur"], 3),
                    "trim_start": round(trim_start, 3),
                    "trim_end": round(trim_end, 3),
                    "duration": round(seg_dur, 3),
                    "offset": round(offset, 3),
                    "words": words,
                })
                offset += seg_dur

            cov_total = round(matched_words / max(1, total_words), 4)
            timing_obj = {
                "edition": ed_key,
                "voice": ed["voice"],
                "chapter": ch_num,
                "duration": round(offset, 3),
                "timing_coverage": cov_total,
                "gain_db": round(gain_db, 3),
                "engine": "faster-whisper/base/int8",
                "method": "Whisper word alignment; independent leveled 192k MP3; browser-only paragraph cuts",
                "segments": timing_segments,
            }
            (ch_dir / "timing.json").write_text(json.dumps(timing_obj, ensure_ascii=False, indent=2), encoding="utf-8")
            return {
                "edition": ed_key,
                "chapter": ch_num,
                "clips": len(timing_segments),
                "duration": round(offset, 2),
                "coverage": cov_total,
                "gain_db": round(gain_db, 2),
            }

def rebuild_catalogs_and_manifest():
    editions_summary = []
    for prefix, ed in EDITIONS_META.items():
        ed_key = ed["key"]
        ed_dir = AUDIO_ROOT / ed_key
        chapters_meta = {}
        missing_chs = []
        for ch_n in range(1, 12):
            tp = ed_dir / f"ch{ch_n:02d}" / "timing.json"
            if tp.exists():
                t = json.loads(tp.read_text(encoding="utf-8"))
                chapters_meta[str(ch_n)] = {
                    "chapter": ch_n,
                    "timing_url": f"audio/{ed_key}/ch{ch_n:02d}/timing.json",
                    "clips": len(t["segments"]),
                    "duration": t["duration"],
                    "word_timing_coverage": t["timing_coverage"],
                }
            else:
                missing_chs.append(ch_n)
        if chapters_meta:
            ed_dir.mkdir(parents=True, exist_ok=True)
            cat = {
                "edition": ed_key,
                "label": ed["label"],
                "short": ed["short"],
                "voice": ed["voice"],
                "chapters": chapters_meta,
                "missing_chapters": missing_chs,
            }
            (ed_dir / "catalog.json").write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")
            editions_summary.append({
                "key": ed_key,
                "label": ed["label"],
                "short": ed["short"],
                "voice": ed["voice"],
                "catalog_url": f"audio/{ed_key}/catalog.json",
                "ready_chapters": sorted(int(k) for k in chapters_meta.keys()),
            })

    (AUDIO_ROOT / "editions.json").write_text(
        json.dumps({"editions": editions_summary}, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Build offline-manifest.json for reader core + audio assets (relative paths, no self-hash)
    files_list = []
    def add_file(rel_path: str):
        fp = ROOT / rel_path
        if fp.is_file():
            b = fp.read_bytes()
            files_list.append({
                "path": rel_path.replace("\\", "/"),
                "bytes": len(b),
                "sha256": hashlib.sha256(b).hexdigest(),
            })

    for core in [
        "index.html", "styles.css", "app.js", "audio-player.css", "audio-player.js",
        "data/book_data.js", "data/scenes_data.js", "data/illustrations_manifest.js", "data/vocab_data.js",
        "audio/editions.json",
    ]:
        add_file(core)
    for fp in sorted(AUDIO_ROOT.rglob("*")):
        if fp.is_file() and fp.name not in (".ingest_state.json", "speaker_baseline.json", "editions.json"):
            add_file(str(fp.relative_to(ROOT)))

    total_bytes = sum(f["bytes"] for f in files_list)
    (ROOT / "offline-manifest.json").write_text(
        json.dumps({"version": "bellerophon-audio-v1", "total_bytes": total_bytes, "file_count": len(files_list), "files": files_list}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return editions_summary

def main():
    state = json.loads(STATE_PATH.read_text(encoding="utf-8")) if STATE_PATH.exists() else {}
    newly_processed = []

    for zp in sorted(DOWNLOADS.glob("BEL_*_MP3.zip")):
        m = ZIP_RE.match(zp.name)
        if not m:
            continue
        prefix, ch_str, _ = m.group(1).upper(), m.group(2), m.group(3)
        ch_num = int(ch_str)
        sha = hashlib.sha256(zp.read_bytes()).hexdigest()
        key = f"{prefix}_C{ch_str}"
        if state.get(key) == sha:
            continue
        print(f"INGESTING {zp.name} (SHA={sha[:12]})...", flush=True)
        res = process_zip(zp, prefix, ch_num)
        state[key] = sha
        newly_processed.append(res)
        print(f"  DONE {res['edition']} Ch.{res['chapter']:02d}: {res['clips']} clips, {res['duration']}s, Whisper cov={res['coverage']*100:.1f}%, gain={res['gain_db']}dB", flush=True)

    STATE_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")
    editions_summary = rebuild_catalogs_and_manifest()
    print(f"SUMMARY: newly_processed={len(newly_processed)} | editions={json.dumps(editions_summary, ensure_ascii=False)}")

if __name__ == "__main__":
    main()
