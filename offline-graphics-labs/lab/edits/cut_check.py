"""Reproducible frame-window study. Requires FFmpeg with libx264 and FFV1."""
import csv
import json
import subprocess as sp
import sys
import tempfile
from pathlib import Path


def lines(*args):
    return sp.check_output(args, text=True)


def hashes(source):
    text = lines('ffmpeg', '-v', 'error', '-threads', '1', '-i', str(source), '-map',
                 '0:v:0', '-fps_mode', 'passthrough', '-f', 'framehash', '-hash',
                 'sha256', '-')
    return [row.split(',')[-1].strip() for row in text.splitlines() if not row.startswith('#')]


def packets(source):
    return json.loads(lines('ffprobe', '-v', 'error', '-show_packets', '-select_streams',
                            'v:0', '-show_entries', 'packet=pts_time,dts_time,flags',
                            '-of', 'json', str(source)))['packets']


def synthetic(source, rate, gop, b_frames):
    sp.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi',
            '-i', f'testsrc2=size=320x180:rate={rate}', '-frames:v', str(3 * gop),
            '-an', '-threads', '1', '-c:v', 'libx264', '-preset', 'veryfast',
            '-pix_fmt', 'yuv420p', '-crf', '19', '-g', str(gop),
            '-keyint_min', str(gop), '-sc_threshold', '0', '-bf', str(b_frames),
            '-x264-params', 'open-gop=0:b-adapt=0', str(source)], check=True)


def extract(source, target, mode, start, length, rate):
    if mode == 'decoded':
        args = ['-i', str(source), '-vf',
                f'trim=start_frame={start}:end_frame={start + length},setpts=PTS-STARTPTS',
                '-an', '-c:v', 'ffv1', '-threads', '1']
    else:
        args = ['-ss', f'{start/rate:.9f}', '-i', str(source), '-t', f'{length/rate:.9f}',
                '-map', '0:v:0', '-an', '-c:v', 'copy']
        if mode == 'shift':
            args += ['-avoid_negative_ts', 'make_zero']
    sp.run(['ffmpeg', '-y', '-v', 'error', '-threads', '1', *args, str(target)], check=True)


def run():
    table = csv.writer(sys.stdout, lineterminator='\n')
    table.writerow(['fps', 'B_max', 'gop', 'start_frame', 'key_start', 'method',
                    'visible_count', 'packet_count', 'negative_pts', 'discard_flags',
                    'first_source', 'last_source', 'exact_visible', 'bytes'])
    for num, den, gop in [(24, 1, 48), (30, 1, 60), (24000, 1001, 48)]:
        rate = f'{num}/{den}'
        for b_count in (0, 2):
            with tempfile.TemporaryDirectory() as tmp:
                source = Path(tmp) / 'pattern.mp4'
                synthetic(source, rate, gop, b_count)
                full = hashes(source)
                timing = packets(source)
                keys = [round(float(t['pts_time']) * num/den) for t in timing
                        if 'K' in t['flags']]
                assert keys == [0, gop, 2*gop], keys
                assert len(set(full)) == len(full) == 3*gop
                for start in [gop-11, gop]:
                    wanted = full[start:start+gop]
                    for mode in ('copy', 'shift', 'decoded'):
                        target = Path(tmp)/('cut.mkv' if mode == 'decoded' else 'cut.mp4')
                        extract(source, target, mode, start, gop, num/den)
                        output = hashes(target)
                        timing = packets(target)
                        matches = [j for j in range(len(full)) if full[j:j+len(output)] == output]
                        begin = matches[0] if len(matches) == 1 else None
                        last = begin+len(output)-1 if begin is not None else None
                        table.writerow([rate, b_count, gop, start, start in keys, mode,
                                        len(output), len(timing),
                                        sum(float(p['pts_time']) < 0 for p in timing),
                                        sum('D' in p['flags'] for p in timing),
                                        begin, last, output == wanted, target.stat().st_size])
                        if mode == 'decoded' and output != wanted:
                            raise AssertionError('Reference frame trim failed')
                        sys.stdout.flush()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions for this study.')
    run()
