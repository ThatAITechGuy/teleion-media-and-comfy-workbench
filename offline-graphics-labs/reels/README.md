# The missing return · private film review

Open index.html to compare the silent MP4s. The six films all use the same five original panoramas as their source set. The edit visits the entrance, hall and sculpture room. The miniature plan also shows the reading room and gallery. English, Spanish and Filipino titles are written directly into the pictures. The companion SRTs give the title text as timed alternatives. Use them separately if the player would duplicate the visible text. The localized titles are editorial drafts.

## Frame check

Each 24-second film contains 576 frames at 24 fps, with H.264 video, 720 × 1280 samples, YUV 4:2:0 and no audio track. In all three language pairs every decoded picture in frames 0–71 differs between versions A and B. Every decoded picture in 72–575 matches within the pair. The words in the first title are the only intentional change. Both clips in a pair reuse the same encoded tail. Triggering two browser players can introduce visual drift. Use the frame buttons or the decoded hash tables to check exact alignment.

## Editorial question

A states a problem. B asks the viewer to make a prediction. There has been no live posting or audience test. The proposed primary outcome and constraints are in protocol.md. The first three seconds include the same relationship between the floor plan and the counts in both cuts. An answer about navigation measures comprehension. It cannot tell us how many people will buy a tour.

## Rebuild from the included source

The portable ZIP also contains source/film/ and source/house/. Use a writable copy. On the tested Mac, Rust 1.100.1, Python 3.12 with Pillow, FFmpeg 9.0.2 with libx264, and the locally installed Arial and Courier New fonts were used. Fonts and software binaries are not redistributed.

1. From source/film, set PYTHON to a Python executable with Pillow and run `sh build.sh`. It compiles the Rust projection code and runs four geometry tests. The five original generated JPEGs are already in source/house/frames/. To rebuild those stills, follow the gallery instructions in a separate clean directory.
2. Run `python3 validate.py` from source/film. The resulting verification file reports dimensions and digests for the six updated MP4s. Different encoders or typefaces can change file digests. Each pair should still share every frame after three seconds.
3. Keep personal analytics, posting calendars and any future participant data separate from these files. Nothing is sent to any platform.

The gallery and all production assets were created for this study. The optional browser can run from disk. The guide contains no outside video clips, soundtrack or voices.
