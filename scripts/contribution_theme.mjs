const palettes = {
  github: {
    "#ffffff": "#F3F6FF", "#ebedf0": "#DCE5FA", "#9be9a8": "#A5E9F9",
    "#40c463": "#60A5FA", "#30a14e": "#7458E5", "#216e39": "#4D28A9",
    "#000000": "#0B1428", "#57606a": "#43537B", "#80808064": "#2563EB38",
  },
  "github-dark": {
    "#0d1117": "#050810", "#161b22": "#14223C", "#0e4429": "#16477C",
    "#006d32": "#2563EB", "#26a641": "#6751DF", "#39d353": "#BB9DFF",
    "#ffffff": "#E5EDFF", "#8b949e": "#A4B5DE", "#80808064": "#8B5CF665",
  },
};

export function styleContributionGraph(svg, theme) {
  const palette = palettes[theme];
  if (!palette) {
    throw new Error(`Unknown contribution graph theme: ${theme}`);
  }
  const sized = svg.replace(/<svg width="(\d+)" height="(\d+)"(?=\s+xmlns=)/, (match, width, height) =>
    `${match} viewBox="0 0 ${width} ${height}"`);
  return sized.trim()
    .replace(/#(?:[\da-f]{8}|[\da-f]{6})(?![\da-f])/gi, (color) => palette[color.toLowerCase()] ?? color)
    .replace(/>\s+</g, "><")
    .replace(/[ \t]*\r?\n/g, "\n") + "\n";
}
