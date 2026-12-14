# motion_check readout without a bar film (cloud: bar renders are git-ignored). usage: python mc_readout.py RENDER.mp4 [raw]
# Default camera-compensated (pushpan, 2026-12-14): accepted bars s3-jet-engine median 54 movers/s (p25 39.5),
# s3-taipei-damper 19 (p25 14). `raw` = the old readout behind the recorded medians Grand Canyon 01 11,
# Lightsaber 01 20, Octopus 01 24.5 (free-camera films; a pan alone read 16-39 movers/s raw).
import sys, numpy as np
cam = 'raw' if len(sys.argv) > 2 and sys.argv[2] == 'raw' else 'pushpan'
sys.argv = sys.argv[:2]
import motion_check as mc
R = np.array(mc.readout(sys.argv[1], camera=cam))
print('camera', cam, 'seconds', len(R), 'movers median', np.median(R[:, 1]), 'p25', np.percentile(R[:, 1], 25), '<=2 movers', round(float(np.mean(R[:, 1] <= 2)) * 100), '%')
low = [i for i, r in enumerate(R) if r[1] < 6]
print('seconds with < 6 movers:', low)
print(' '.join(f'{i}:{int(r[1])}' for i, r in enumerate(R)))
