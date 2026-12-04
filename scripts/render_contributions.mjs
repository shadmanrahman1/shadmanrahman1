import { mkdir, writeFile } from "node:fs/promises";
import { ArcadeRenderer } from "pacman-contribution-graph";
import { styleContributionGraph } from "./contribution_theme.mjs";

const output = new URL("../assets/activity/", import.meta.url);
await mkdir(output, { recursive: true });

async function render(theme) {
  let svg;
  await new Promise((resolve, reject) => {
    const renderer = new ArcadeRenderer({
      game: "pacman",
      platform: "github",
      username: "shadmanrahman1",
      gameTheme: theme,
      githubSettings: { accessToken: process.env.GH_TOKEN },
      svgCallback: (image) => { svg = image; },
      gameOverCallback: resolve,
      pointsIncreasedCallback: () => {},
    });
    renderer.start().catch(reject);
  });
  if (!svg?.trimStart().startsWith("<svg")) {
    throw new Error(`No contribution SVG generated for ${theme}`);
  }
  return styleContributionGraph(svg, theme);
}

const light = await render("github");
const dark = await render("github-dark");
await writeFile(new URL("pacman-contribution-graph.svg", output), light);
await writeFile(new URL("pacman-contribution-graph-dark.svg", output), dark);
