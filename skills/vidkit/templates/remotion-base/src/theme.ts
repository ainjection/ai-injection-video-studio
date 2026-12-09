// vidkit brand tokens - THE SINGLE SWAP POINT.
// Every segment component reads colours/fonts/spacing from here. To rebrand a whole video,
// edit only this file. Stage 4 (style-spec) fills these from the reference; on brand-swap,
// replace with the user's own tokens.
export const theme = {
  // palette
  bg: "#05070D",
  fg: "#EAF6FF",
  accent: "#22E6FF",
  accent2: "#FF2D9B",
  warning: "#FFB020",
  panel: "rgba(10,10,12,0.7)",
  panelBorder: "1px solid rgba(255,255,255,0.06)",

  // type (use @remotion/google-fonts in components; names here for reference)
  fontHeading: "Inter, system-ui, sans-serif",
  fontBody: "Inter, system-ui, sans-serif",

  // rhythm
  radius: 20,
  gap: 24,

  // motion presets (feed into spring configs)
  springSmooth: {damping: 200},
  springSnappy: {damping: 14, stiffness: 120, mass: 0.4},
};

export type Theme = typeof theme;
