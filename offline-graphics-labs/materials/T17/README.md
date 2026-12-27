# Matching coverage can still erase the stem

An alpha-tested surface keeps a sample if its alpha passes a threshold. The apparent area of a narrow cutout can change after downsampling. These tests use ten original synthetic leaf masks and four controls. No photos or vegetation assets were downloaded.

## Observations

Across the 60 leaf and resolution pairs, a single scale chosen per level reduced mean absolute coverage error from 2.056 to 0.309 percentage points. It improved 50 comparisons and tied ten. This is expected because we allow the original scale and select the closest attainable count. A useful second question is whether the same detail survives. Five levels retained more occupied rows in the lower stem band after fitting, but two retained fewer. In the 64 × 64 notched leaf the count fell from seven to six. In the forked leaf it went from eight to seven. Thirty-eight corrected levels had no occupied row within that band.

The checkerboard is an important control. All lower-resolution values become equal. With a global scale and a fixed cutoff, all samples pass together or none do. Both choices leave a 50-point coverage difference from an alternating full-resolution mask.

## Reproduce

Use Python, NumPy and Pillow in a writable copy. Run `python3 coverage.py` and `python3 verify.py`. The first command creates 182 grayscale alpha PNGs. Each of 14 shapes has the source and six levels, both plain and scaled. The second calculates source-block sums, checks their classification and compares the selected pixel count with every attainable threshold count. The input masks and filtered results were generated twice and their final file digests matched. See protocol.md for the predeclared criterion.

The comparison uses discrete texel centres, a threshold of 128 on 8-bit values and 2 × 2 box averages from the unscaled chain. The bottom band tracks rows with any accepted sample, which is only a proxy for preserving stem detail. It does not measure full connectivity, appearance under anisotropic filtering or temporal stability in motion.

The [DirectXTex coverage documentation](https://github.com/microsoft/DirectXTex/wiki/ScaleMipMapsAlphaForCoverage) describes a scaling approach with a reference alpha. This fixture is independent and has its own quantized objective. It does not benchmark DirectXTex. Check the target engine’s texture pipeline before adopting it.
