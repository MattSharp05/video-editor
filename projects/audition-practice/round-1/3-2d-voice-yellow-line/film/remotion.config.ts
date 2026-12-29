import {Config} from '@remotion/cli/config';
import {existsSync} from 'node:fs';

// Software WebGL in the cloud container (no GPU); three.js scenes need it.
Config.setChromiumOpenGlRenderer('swangle');
Config.setConcurrency(4);
Config.setDelayRenderTimeoutInMilliseconds(120000);
Config.setVideoImageFormat('jpeg');
// A browser that is already on the machine: REMOTION_BROWSER, else the pre-installed headless shell. Without this
// line the variable does nothing (Explainer Playbook E2); with neither, Remotion downloads its own.
const pre = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const browser = process.env.REMOTION_BROWSER || (existsSync(pre) ? pre : '');
if (browser) Config.setBrowserExecutable(browser);
