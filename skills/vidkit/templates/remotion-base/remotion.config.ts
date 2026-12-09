import {Config} from "@remotion/cli/config";

// CPU-safe defaults (GPU GL paths fail on some machines).
Config.setChromiumOpenGlRenderer("swangle");
Config.setConcurrency(4);
Config.setVideoImageFormat("jpeg");
Config.overrideWebpackConfig((c) => c);
